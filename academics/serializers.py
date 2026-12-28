from rest_framework import serializers
from academics.models import AcademicTerm, Course, ClassCourse, CourseEnrollment, EvaluationCriteria
from accounts.models import User

class AcademicTermSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicTerm
        fields = '__all__'
    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError("تاریخ شروع باید قبل از تاریخ پایان باشد.")
        return data

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'

class ClassCourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassCourse
        fields = '__all__'

class CourseEnrollmentSerializer(serializers.ModelSerializer):
    student_name=serializers.CharField(source='student.get_full_name', read_only=True)
    student_username=serializers.CharField(source='student.username', read_only=True)
    class Meta:
        model = CourseEnrollment
        fields = [
            'id',
            'student',
            'student_name',
            'student_username',
            'status',
            'enrolled_at'
        ]
    def validate_student(self,student):
        if student.role != User.Role.STUDENT:
            raise serializers.ValidationError("فقط دانشجویان می توانند ثبت نام کنند.")
        return student
class EvaluationCriteriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvaluationCriteria
        fields = '__all__'