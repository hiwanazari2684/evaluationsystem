from rest_framework.decorators import action
from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from academics.models import AcademicTerm, ClassCourse, Course, CourseEnrollment, CourseEnrollment
from academics.permissions import IsAdminOrReadonly
from academics.serializers import AcademicTermSerializer, ClassCourseSerializer, CourseEnrollmentSerializer, CourseSerializer
from rest_framework.exceptions import ValidationError, PermissionDenied
from django.db import transaction
from accounts.models import User
# Create your views here.
class AcademicTerViewSet(viewsets.ModelViewSet):
    serializer_class=AcademicTermSerializer
    permission_classes=[IsAdminOrReadonly]
    def get_queryset(self):
        return AcademicTerm.objects.filter(is_active=True)
class CourseViewSet(viewsets.ModelViewSet):
    serializer_class=CourseSerializer
    permission_classes=[IsAdminOrReadonly]
    def get_queryset(self):
        queryset = Course.objects.all().order_by('title')
        queryset = queryset # TODO
        return queryset
class ClassCourseViewSet(viewsets.ModelViewSet):
    serializer_class=ClassCourseSerializer
    def get_queryset(self):
        user=self.request.user
        queryset=ClassCourse.objects.select_related('course','term','instructor')
        # if user.role=='admin' or user.is_superuser:
        #     return queryset

        # if user.role=='instructor':

        #     return queryset.filter(instructor=user)
        # # if user.role=='student':
        # #     return queryset.filter(
        # #         enrollments__students=user,
        # #         enrollments__status='active'

        # #     ).distinct()
        return queryset
    @action(detail=True, methods=['get'], url_path='students', url_name='students')
    def students(self,request,pk=None):
        classroom=self.get_object()
        students=classroom.enrollments.filter(status='active').values_list('students', flat=True)
        serializer=CourseEnrollmentSerializer(
            students,
            many=True
        )
        return Response(serializer.data)

class CourseEnrollmentViewSet(viewsets.ModelViewSet):
    serializer_class=CourseEnrollmentSerializer
    def get_queryset(self):
        user=self.request.user
        queryset=CourseEnrollment.objects.select_related('student','class_course',
                                                         'class_course__course','class_course__instructor','class_course__term').order_by('course')
        if user.role=='admin' or user.is_superuser:
            return queryset
        if user.role=='instructor':
            return queryset.filter(class_course__instructor=user)
        if user.role=='student':
            return queryset.filter(student=user)
        return queryset.none()
    def create(self, request, *args, **kwargs):
        serializer=self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        classroom=serializer.validated_data['class_course_id']
        # print(classroom)
        # student=serializer.validated_data['student']
        user=request.user
        print(user.id)
        # if not (user.is_superuser or user.role=='admin' or( user.role==User.Role.INSTRUCTOR and classroom.instructor_id==user.id)):
        #     return Response({'detail':'شما اجازه ثبت نام برای این دانشجو را ندارید.'},status=403)
        try:
            with transaction.atomic():
                enrollment,create=CourseEnrollment.objects.get_or_create(
                    student=user,
                    class_course=classroom.id,
                    status='active'
                )
                if not create:
                    if enrollment.status=='active':
                       raise ValidationError({'detail':'دانشجو قبلا در این کلاس ثبت نام شده است.'})
                    enrollment.status='active'
                    enrollment.save()
        except ValidationError as e:
            raise  ValidationError({'detail':str(e)})
        output_serializer=self.get_serializer(enrollment)
        return Response(output_serializer.data,status=201)
    def update(self, request, *args, **kwargs):
        raise PermissionDenied("به‌روزرسانی ثبت نام‌ها مجاز نیست. لطفاً از حذف و ایجاد مجدد استفاده کنید.")
    def partial_update(self, request, *args, **kwargs):
        raise PermissionDenied("به‌روزرسانی ثبت نام‌ها مجاز نیست. لطفاً از حذف و ایجاد مجدد استفاده کنید.")
    def destroy(self, request, *args, **kwargs):
        enrollment=self.get_object()
        user=request.user
        if not (user.is_superuser or user.role=='admin' or (user.role==User.Role.INSTRUCTOR and enrollment.class_course.instructor_id==user.id)):
            return Response({'detail':'شما اجازه حذف این ثبت نام را ندارید.'},status=403)
        enrollment.delete()
        return Response(status=204)
    @action(detail=False, methods=['get'], url_path='my-enrollments', url_name='my-enrollments')
    def my_enrollments(self, request):
        user=request.user
        if user.role!='student':
            return Response({'detail':'فقط دانشجویان می توانند ثبت نام های خود را مشاهده کنند.'},status=403)
        enrollments=CourseEnrollment.objects.filter(student=user).select_related('class_course','class_course__course','class_course__instructor','class_course__term')
        serializer=self.get_serializer(enrollments,many=True)
        return Response(serializer.data)