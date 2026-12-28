from academics.models import ClassCourse
from rest_framework.permissions import SAFE_METHODS, BasePermission

def is_admin(user):
    return (user.is_authenticated  and( user.role == 'admin' or user.is_superuser))
def is_instructor(user):
    return (user.is_authenticated and user.role == 'instructor')

def is_student(user):
    return (user.is_authenticated and user.role == 'student')
def teacher_classes(user,class_course):
    return class_course.instructor_id == user.id 
class IsAcademicAdmin(BasePermission):
    def has_permission(self, request, view):
        return is_admin(request.user)
class IsInstructorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return is_instructor(request.user) or is_admin(request.user)
    def has_object_permission(self, request, view, obj):
        if  is_instructor(request.user):
            return obj.instructor_id == request.user.id
        if is_admin(request.user):
            return True
        if hasattr(obj, 'instructor_id'):
            return obj.instructor_id == request.user.id
        if hasattr(obj, 'classroom'):
            return obj.classroom.instructor.id == request.user.id
        if hasattr(obj, 'course'):
            return obj.course.classes.filter(instructor_id=request.user.id).exists()
        return False
class IsAdminOrReadonly(BasePermission):
    def has_permission(self,request,view):
        if request.method in SAFE_METHODS:
            return request.user.is_authenticated
        return is_admin(request.user)