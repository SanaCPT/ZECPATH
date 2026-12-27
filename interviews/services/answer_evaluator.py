class AnswerEvaluationService:

    @staticmethod
    def evaluate(
        answer,
        expected_keywords=None,
        minimum_length=50
    ):
        text = (
            answer.answer_text
            or answer.transcript
            or ""
        ).strip()

        if expected_keywords is None:
            expected_keywords = []

        normalized_text = text.lower()

        # 1. Keyword matching
        matched_keywords = [
            keyword
            for keyword in expected_keywords
            if keyword.lower() in normalized_text
        ]

        if expected_keywords:
            keyword_score = (
                len(matched_keywords)
                / len(expected_keywords)
            ) * 100
        else:
            keyword_score = 0

        # 2. Completeness
        if len(text) >= minimum_length:
            completeness_score = 100
        elif text:
            completeness_score = (
                len(text) / minimum_length
            ) * 100
        else:
            completeness_score = 0

        # 3. Relevance
        relevance_score = (
            keyword_score * 0.7
            + completeness_score * 0.3
        )

        # 4. Overall score
        overall_score = (
            relevance_score * 0.4
            + completeness_score * 0.3
            + keyword_score * 0.3
        )

        # 5. Confidence indicator
        confidence_score = min(
            100,
            completeness_score
        )

        answer.relevance_score = round(
            relevance_score,
            2
        )

        answer.completeness_score = round(
            completeness_score,
            2
        )

        answer.keyword_score = round(
            keyword_score,
            2
        )

        answer.overall_score = round(
            overall_score,
            2
        )

        answer.confidence_score = round(
            confidence_score,
            2
        )

        answer.ai_annotations = {
            "matched_keywords": matched_keywords,
            "expected_keywords": expected_keywords,
            "text_length": len(text),
        }

        answer.save()

        return answer
