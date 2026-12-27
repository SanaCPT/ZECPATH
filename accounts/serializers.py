from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

from rest_framework import serializers
from .models import User


class SignupSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )


    class Meta:
        model = User

        fields = [
            "email",
            "phone",
            "password"
        ]


    def create(self, validated_data):

        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            role=User.CANDIDATE,
            **validated_data
        )

        return user


class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True
    )


    def validate(self, data):

        email = data.get("email")
        password = data.get("password")


        user = authenticate(
            email=email,
            password=password
        )


        if user is None:
            raise serializers.ValidationError(
                "Invalid email or password."
            )


        refresh = RefreshToken.for_user(user)


        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "email": user.email,
            "role": user.role,
        }



class ProfileSerializer(serializers.ModelSerializer):

    class Meta:

        model = User

        fields = [
            "id",
            "email",
            "phone",
            "role",
            "is_verified",
            "created_at",
        ]