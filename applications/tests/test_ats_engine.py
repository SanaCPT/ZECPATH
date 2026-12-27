from django.test import TestCase

from applications.services.ats_engine import (
    calculate_ats_score
)

from jobs.models import Job
from accounts.models import User
from employers.models import Employer


class ATSEngineTestCase(TestCase):


    def setUp(self):

        user = User.objects.create_user(
            email="emp@test.com",
            password="password",
            role="EMPLOYER"
        )


        employer = Employer.objects.create(
            user=user,
            company_name="Google",
            location="Bangalore",
            is_verified=True
        )


        self.job = Job.objects.create(

            employer=employer,

            title="Python Developer",

            description="Backend",

            skills="Python,Django",

            minimum_ats_score=70,

            location="Remote",

            salary=50000,

            experience_required=2,

            vacancies=1,

            job_type="Full Time",

            deadline="2026-12-31"
        )



    def test_ats_score_calculation(self):


        resume_data = {

            "skills":[
                "Python",
                "Django"
            ],

            "experience_years":2,

            "education":"BCA"

        }


        result = calculate_ats_score(
            resume_data,
            self.job
        )


        self.assertEqual(
            result["skill_score"],
            100
        )


        self.assertEqual(
            result["experience_score"],
            100
        )


        self.assertEqual(
            result["score"],
            100
        )