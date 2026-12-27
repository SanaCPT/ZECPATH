from django.test import TestCase

from resume_parser.services.resume_analyzer import (
    analyze_resume
)


class ResumeAnalyzerTest(TestCase):


    def test_analyze_resume(self):

        text = """
        JOHN SMITH

        john@gmail.com

        Python Django SQL

        BCA

        Internship Python Developer
        """


        result = analyze_resume(
            text
        )


        self.assertEqual(
            result["name"],
            "JOHN SMITH"
        )


        self.assertIn(
            "Python",
            result["skills"]
        )


        self.assertIn(
            "BCA",
            result["education"]
        )


        self.assertEqual(
            len(result["experience"]),
            1
        )