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
    course=CourseSerializer()
    class Meta:
        model = ClassCourse
        fields = '__all__'
class CustomClassCourseSerializer(serializers.ModelSerializer):
    course=serializers.CharField(source='course.title',read_only=True)
    class Meta:
        model = ClassCourse
        fields = ['id','name','course']
        read_only_fields=['course']
class CourseEnrollmentSerializer(serializers.ModelSerializer):
    # student_name=serializers.CharField(source='student.get_full_name', read_only=True)
    # student_username=serializers.CharField(source='student.username', read_only=True)
    class_course_id=serializers.PrimaryKeyRelatedField(
        queryset=ClassCourse.objects.all(),
        write_only=True
    )
    class_course=CustomClassCourseSerializer()
    class Meta:
        model = CourseEnrollment
        fields = "__all__"
        
        read_only_fields=['student']
    def validate_student(self,student):
        if student.role != User.Role.STUDENT:
            raise serializers.ValidationError("فقط دانشجویان می توانند ثبت نام کنند.")
        return student
class EvaluationCriteriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvaluationCriteria
        fields = '__all__'