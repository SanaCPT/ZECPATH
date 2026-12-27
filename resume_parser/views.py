from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Resume

from .services.parser import extract_resume_text
from .services.cleaner import clean_text


from rest_framework.parsers import MultiPartParser, FormParser

from .services.resume_analyzer import analyze_resume

class ResumeUploadAPIView(APIView):

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        file = request.FILES.get("resume")

        if not file:
            return Response(
                {"message": "Resume file required"},
                status=400
            )
        resume = Resume.objects.create(
            candidate=request.user,
            file=file
        )


        file_path = resume.file.path


        extracted = extract_resume_text(
            file_path
        )


        cleaned = clean_text(
            extracted
        )

        parsed_data = analyze_resume(cleaned)

        details = analyze_resume(
            cleaned
        )

        resume.extracted_text = extracted
        resume.cleaned_text = cleaned
        resume.extracted_data = details
        resume.extracted_data = parsed_data
        resume.save()

        return Response(
            {
                "message": "Resume parsed successfully",
                "resume_id": resume.id,
                "details": details,
                "cleaned_text": cleaned
            }
        )