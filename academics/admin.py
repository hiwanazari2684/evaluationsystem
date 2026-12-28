from django.contrib import admin

from academics.models import AcademicTerm, ClassCourse, Course, CourseEnrollment, EvaluationCriteria

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'code', 'description','created_at', 'updated_at')
    search_fields = ('title', 'code')
    list_filter = ('title',)
@admin.register(AcademicTerm)
class AcademicTermAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'is_active')
    search_fields = ('title',)
    list_filter = ('is_active',)
# Register your models here.
@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'class_course', 'enrolled_at', 'status')
    search_fields = ('student__user__username', 'class_course__name')
    list_filter = ('status',)
@admin.register(EvaluationCriteria)
class EvaluationCriteriaAdmin(admin.ModelAdmin):
    list_display = ('course', 'title', 'description')
    search_fields = ('course__title', 'title')
    list_filter = ('course',)
@admin.register(ClassCourse)
class ClassCourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'term', 'instructor')
    search_fields = ('name', 'course__title', 'term__title', 'instructor__user__username')
    list_filter = ('course', 'term', 'instructor')