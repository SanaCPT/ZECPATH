import time
import logging

from openai import OpenAI, RateLimitError, APIError
from django.conf import settings

from audit_logs.services import AuditLogService


logger = logging.getLogger("zecpath")


class AIRateLimitError(Exception):
    pass


class AIBridgeService:

    def __init__(self):
        self.api_key = getattr(
            settings,
            "OPENAI_API_KEY",
            None
        )

        self.client = None

        if self.api_key:
            self.client = OpenAI(
                api_key=self.api_key
            )

    # ---------------------------------
    # GENERATE AI RESPONSE
    # ---------------------------------

    def generate_response(
        self,
        prompt,
        max_retries=3,
        user=None,
        model_name=None,
        object_id=None,
    ):
        """
        Generate an AI response with:

        - OpenAI API
        - Application logging
        - AI audit logging
        - Retry handling
        - Rate-limit tracking
        - Error tracking
        - Fallback handling
        """

        # ---------------------------------
        # CHECK AI API CONFIGURATION
        # ---------------------------------

        if not self.api_key or not self.client:

            logger.error(
                "AI API key is not configured"
            )

            try:
                AuditLogService.log_error(
                    user=user,
                    description="AI API key is not configured",
                    model_name=model_name,
                    object_id=object_id,
                    metadata={
                        "ai_event": "configuration_error",
                    },
                )
            except Exception:
                logger.exception(
                    "Failed to create AI configuration error audit log"
                )

            raise ValueError(
                "AI API key is not configured"
            )

        # ---------------------------------
        # DEFAULT MODEL
        # ---------------------------------

        model = model_name or "gpt-4.1-mini"

        # ---------------------------------
        # AI REQUEST + RETRY LOOP
        # ---------------------------------

        for attempt in range(max_retries):

            try:

                logger.info(
                    "AI request started | attempt=%s | model=%s",
                    attempt + 1,
                    model,
                )

                # ---------------------------------
                # OPENAI API REQUEST
                # ---------------------------------

                response = self.client.responses.create(
                    model=model,
                    input=prompt,
                )

                # ---------------------------------
                # SUCCESS
                # ---------------------------------

                result = {
                    "success": True,
                    "response": response.output_text,
                    "model": model,
                }

                logger.info(
                    "AI response generated successfully | attempt=%s",
                    attempt + 1,
                )

                # ---------------------------------
                # AI AUDIT LOG
                # ---------------------------------

                try:

                    AuditLogService.log_ai(
                        user=user,
                        description=(
                            "AI response generated successfully"
                        ),
                        model_name=model,
                        object_id=object_id,
                        metadata={
                            "ai_event": "response_generated",
                            "attempt": attempt + 1,
                            "success": True,
                        },
                    )

                except Exception:

                    logger.exception(
                        "Failed to create AI success audit log"
                    )

                return result

            # ---------------------------------
            # RATE LIMIT
            # ---------------------------------

            except RateLimitError as exc:

                logger.warning(
                    "AI API rate limit exceeded | "
                    "attempt=%s | error=%s",
                    attempt + 1,
                    str(exc),
                )

                try:

                    AuditLogService.log_error(
                        user=user,
                        description=str(exc),
                        model_name=model,
                        object_id=object_id,
                        metadata={
                            "ai_event": "rate_limit",
                            "attempt": attempt + 1,
                        },
                    )

                except Exception:

                    logger.exception(
                        "Failed to create AI rate-limit audit log"
                    )

                # Retry if attempts remain

                if attempt < max_retries - 1:

                    logger.info(
                        "Retrying after rate limit | "
                        "next_attempt=%s",
                        attempt + 2,
                    )

                    time.sleep(2)

                    continue

                # No attempts remaining

                return self.fallback_response(
                    prompt,
                    exc
                )

            # ---------------------------------
            # OPENAI API ERROR
            # ---------------------------------

            except APIError as exc:

                logger.warning(
                    "OpenAI API error | "
                    "attempt=%s | error=%s",
                    attempt + 1,
                    str(exc),
                )

                # ---------------------------------
                # FINAL ATTEMPT
                # ---------------------------------

                if attempt == max_retries - 1:

                    logger.error(
                        "OpenAI request failed after all retries"
                    )

                    fallback = self.fallback_response(
                        prompt,
                        exc
                    )

                    try:

                        AuditLogService.log_error(
                            user=user,
                            description=(
                                "OpenAI request failed after "
                                "all retries"
                            ),
                            model_name=model,
                            object_id=object_id,
                            metadata={
                                "ai_event": "fallback",
                                "attempts": max_retries,
                                "success": False,
                                "fallback": True,
                            },
                        )

                    except Exception:

                        logger.exception(
                            "Failed to create AI fallback audit log"
                        )

                    return fallback

                # ---------------------------------
                # RETRY
                # ---------------------------------

                logger.info(
                    "Retrying OpenAI request | "
                    "next_attempt=%s",
                    attempt + 2,
                )

                time.sleep(2)

            # ---------------------------------
            # GENERAL ERROR
            # ---------------------------------

            except Exception as exc:

                logger.exception(
                    "Unexpected AI error | "
                    "attempt=%s | error=%s",
                    attempt + 1,
                    str(exc),
                )

                # ---------------------------------
                # FINAL ATTEMPT
                # ---------------------------------

                if attempt == max_retries - 1:

                    try:

                        AuditLogService.log_error(
                            user=user,
                            description=str(exc),
                            model_name=model,
                            object_id=object_id,
                            metadata={
                                "ai_event": "unexpected_error",
                                "attempts": max_retries,
                                "success": False,
                                "fallback": True,
                            },
                        )

                    except Exception:

                        logger.exception(
                            "Failed to create AI error audit log"
                        )

                    return self.fallback_response(
                        prompt,
                        exc
                    )

                time.sleep(2)

        # ---------------------------------
        # SAFETY FALLBACK
        # ---------------------------------

        return self.fallback_response(
            prompt,
            Exception("AI request failed")
        )

    # ---------------------------------
    # FALLBACK RESPONSE
    # ---------------------------------

    @staticmethod
    def fallback_response(
        prompt,
        error
    ):

        logger.warning(
            "Returning fallback AI response"
        )

        return {
            "success": False,
            "fallback": True,
            "message": (
                "AI service is temporarily unavailable."
            ),
            "prompt": prompt,
            "error": str(error),
        }

    # ---------------------------------
    # SPEECH TO TEXT
    # ---------------------------------

    def speech_to_text(
        self,
        audio_file
    ):

        if not self.api_key or not self.client:

            logger.error(
                "AI API key is not configured "
                "for speech-to-text"
            )

            raise ValueError(
                "AI API key is not configured"
            )

        raise NotImplementedError(
            "Speech-to-Text provider not configured"
        )

    # ---------------------------------
    # TEXT TO SPEECH
    # ---------------------------------

    def text_to_speech(
        self,
        text,
        voice="default"
    ):

        if not self.api_key or not self.client:

            logger.error(
                "AI API key is not configured "
                "for text-to-speech"
            )

            raise ValueError(
                "AI API key is not configured"
            )

        raise NotImplementedError(
            "Text-to-Speech provider not configured"
        )

    # ---------------------------------
    # SELECT VOICE
    # ---------------------------------

    @staticmethod
    def select_voice(
        language
    ):

        voices = {
            "en": "english_default",
            "ml": "malayalam_default",
            "hi": "hindi_default",
        }

        return voices.get(
            language,
            "english_default"
        )

    # ---------------------------------
    # NORMALIZE LANGUAGE
    # ---------------------------------

    @staticmethod
    def normalize_language(
        language
    ):

        supported_languages = {
            "en": "en",
            "ml": "ml",
            "hi": "hi",
        }

        if not language:
            return "en"

        return supported_languages.get(
            language.lower(),
            "en"
        )