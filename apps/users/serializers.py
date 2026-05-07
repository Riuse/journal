from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.users.models import UserProfile

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "email")


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ("id", "user", "role", "student", "class_group", "subjects")

    def validate(self, attrs):
        role = attrs.get("role", getattr(self.instance, "role", None))
        student = attrs.get("student", getattr(self.instance, "student", None))
        if role == UserProfile.Role.PARENT and not student:
            raise serializers.ValidationError("Родитель должен быть связан с учеником.")
        return attrs
