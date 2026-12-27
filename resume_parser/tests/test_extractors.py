from django.test import TestCase

from resume_parser.services.extractor import (
    extract_resume_details
)

from resume_parser.services.name_extractor import (
    extract_name
)

from resume_parser.services.education_extractor import (
    extract_education
)

from resume_parser.services.experience_extractor import (
    extract_experience
)

from resume_parser.services.cleaner import clean_text

from resume_parser.services.skill_extractor import extract_skills



class ExtractorTest(TestCase):


    def test_extract_email(self):

        text = """
        JOHN SMITH
        john@gmail.com
        """

        result = extract_resume_details(
            text
        )


        self.assertEqual(
            result["email"],
            "john@gmail.com"
        )


    def test_extract_phone(self):

        text = """
        Phone:
        9876543210
        """


        result = extract_resume_details(
            text
        )


        self.assertTrue(
            result["phone"]
        )


    def test_extract_skills(self):

        text = """
        Python Django React SQL
        """


        result = extract_resume_details(
            text
        )


        self.assertIn(
            "Python",
            result["skills"]
        )


        self.assertIn(
            "Django",
            result["skills"]
        )


    def test_extract_name(self):

        text = """
        JOHN SMITH
        Python Developer
        """


        name = extract_name(
            text
        )


        self.assertEqual(
            name,
            "JOHN SMITH"
        )


    def test_extract_education(self):

        text = """
        Completed BCA and MCA
        """


        education = extract_education(
            text
        )


        self.assertIn(
            "BCA",
            education
        )


        self.assertIn(
            "MCA",
            education
        )


    def test_extract_experience(self):

        text = """
        Internship at ABC Company
        Python Developer
        """


        experience = extract_experience(
            text
        )


        self.assertEqual(
            len(experience),
            1
        )


    def test_clean_text(self):

        text = """
        Hello     World!!!
        """


        result = clean_text(
            text
        )


        self.assertEqual(
            result,
            "Hello World"
        )


    def test_skill_library_extractor(self):

        text = """
        Python Django AWS Docker
        """


        skills = extract_skills(
            text
        )


        self.assertIn(
            "Python",
            skills
        )


        self.assertIn(
            "AWS",
            skills
        )