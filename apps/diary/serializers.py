from rest_framework import serializers

from apps.diary.models import Attendance, Grade, Homework
from apps.users.models import UserProfile


class HomeworkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Homework
        fields = "__all__"


class GradeSerializer(serializers.ModelSerializer):
    teacher = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Grade
        fields = "__all__"

    def validate_value(self, value):
        if value < 2 or value > 5:
            raise serializers.ValidationError("Оценка должна быть от 2 до 5.")
        return value

    def validate_student(self, student):
        profile = getattr(student, "profile", None)
        if not profile or profile.role != UserProfile.Role.STUDENT:
            raise serializers.ValidationError("Оценку можно выставлять только ученику.")
        return student


class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = "__all__"

    def validate_student(self, student):
        profile = getattr(student, "profile", None)
        if not profile or profile.role != UserProfile.Role.STUDENT:
            raise serializers.ValidationError("Посещаемость отмечается только для ученика.")
        return student
