from applications.models import Application
from resume_parser.models import Resume


class ApplicationCreator:

    @staticmethod
    def create(candidate, job):

        resume = (
            Resume.objects
            .filter(
                candidate=candidate.user
            )
            .order_by(
                "-uploaded_at"
            )
            .first()
        )


        if not resume:
            raise Exception(
                "Upload resume first"
            )


        application = Application.objects.create(

            candidate=candidate,

            job=job,

            resume_snapshot=resume.file

        )


        return application