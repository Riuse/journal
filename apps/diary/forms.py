from django import forms

from apps.diary.models import Attendance, Grade, Homework
from apps.users.models import UserProfile


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ("value", "student", "subject", "date", "comment")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["value"].min_value = 2
        self.fields["value"].max_value = 5
        self.fields["student"].queryset = self.fields["student"].queryset.filter(
            profile__role=UserProfile.Role.STUDENT
        )


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ("student", "lesson_date", "subject", "status")
        widgets = {"lesson_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["student"].queryset = self.fields["student"].queryset.filter(
            profile__role=UserProfile.Role.STUDENT
        )


class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        fields = ("title", "description", "due_date", "subject", "class_group", "attachment")
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}
