from accounts.models import User
from rest_framework.permissions import BasePermission

from projects.models import Project

def is_project_owner(user, project):
    return user == project.owner

def is_project_member(user, project):
    return project.members.filter(student=user).exists()   
def is_project_invited(user, project):
    return project.invitations.filter(invited_student=user).exists()
def is_admin(user):

    return( user.is_authenticated and(user.role==User.Role.ADMIN or user.is_superuser))
      
class IsProjectOwnerOrAdmin(BasePermission):
   def has_object_permission(self, request, view, obj):
       if is_admin(request.user):
           return True
       if isinstance(obj,Project):
           return obj.owner_id==request.user.id
       if hasattr(obj,"project"):
           return obj.project.owner_id==request.User.id
       return False
class IsInvitaionParticipant(BasePermission):
    def has_object_permission(self, request, view, obj):
        user=request.user
        return (is_admin(user)or(obj.invited_student_id==user.id)or (obj.invited_by_id==user.id))
        return False