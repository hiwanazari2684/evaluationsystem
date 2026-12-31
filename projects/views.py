from django.utils import timezone

from django.db.models import Q
from rest_framework.decorators import action
from django.db import transaction
from django.shortcuts import get_object_or_404, render
from rest_framework import status, viewsets
from rest_framework.exceptions import PermissionDenied
from projects.models import Project, ProjectMembership
from projects.permission import is_admin
from projects.serializers import ProjectMembershipSerializer, ProjectSerializer
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
# Create your views here.
class ProjectViewSet(viewsets.ModelViewSet):
    
    serializer_class = ProjectSerializer
    def get_queryset(self):
        user = self.request.user
        queryset = Project.objects.select_related('owner',"classroom",
                                                  "classroom__course",
                                                  "classroom__instructor").prefetch_related("memberships__student__profile","documents").filter(owner=user)
        if is_admin(user):
            return queryset
        if user.role==user.Role.STUDENT:
            return queryset.filter(Q(memberships__student=user) |Q( owner=user))
        if user.role==user.Role.INSTRUCTOR:
            return queryset.filter(classroom__instructor=user)
        return queryset.none()
    def perform_create(self, serializer):
        user = self.request.user
        if user.role==user.Role.STUDENT:
            project=Project.objects.filter(owner=user)
            if  project is None:
                serializer.save(owner=user,status=Project.Status.PENDING_ACTIVATION,
                                submit_at=timezone.now())
        if user.role==user.Role.INSTRUCTOR:
            raise PermissionError("شما به عنوان استاد اجازه ایجاد پروژه را ندارید.")
        if is_admin(user):
            raise PermissionError("شما به عنوان ادمین اجازه ایجاد پروژه را ندارید.")
    def update(self, request, *args, **kwargs):
        raise PermissionDenied("شما اجازه ویرایش پروژه را ندارید.")
    def partial_update(self, request, *args, **kwargs):
        raise PermissionDenied("شما اجازه ویرایش پروژه را ندارید.")
    def destroy(self, request, *args, **kwargs):
        queryset = self.get_object()
        user = self.request.user
        if is_admin(user):
            queryset.delete()
            return Response({"message":"پروژه با موفقیت حذف شد."},status=status.HTTP_200_OK)
        elif (user.role==user.Role.STUDENT and queryset.owner==user and queryset.status==Project.Status.PENDING_ACTIVATION):
            queryset.delete()
            return Response({"message":"پروژه با موفقیت حذف شد."},status=status.HTTP_200_OK)
            
        else:
            raise PermissionDenied("شما اجازه حذف پروژه را ندارید.")
    @action(detail=True, methods=['get'], url_path='pending-activation')
    def pending_activation(self,request):
        user=self.request.user
        if user.role==user.ROLE.INSTRUCTOR:
            queryset=self.get_queryset().filter(status=Project.Status.PENDING_ACTIVATION, classroom__instructor=user)
            serializer=self.get_serializer(queryset,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        
        if is_admin(user):
            queryset=self.get_queryset().filter(status=Project.Status.PENDING_ACTIVATION)
            serializer=self.get_serializer(queryset,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        else:
            raise PermissionDenied("شما اجازه دسترسی به این بخش را ندارید.")
    @action(detail=True, methods=['post'], url_path='project-activation')
    def approve_project(self,request,pk=None):
        user=self.request.user
       
       
        if is_admin(user) or (user.role==user.ROLE.INSTRUCTOR and project.classroom.instructor==user):
            with transaction.atomic():
               project=get_object_or_404(Project.objects.select_for_update(),pk=pk)
               if project.status!=Project.Status.PENDING_ACTIVATION:
                   raise PermissionDenied("این پروژه در وضعیت تایید نشده قرار ندارد.")
               project.status=Project.Status.ACTIVE
               project.save(update_fields=["status",'updated_at '])
            return Response({"message":"پروژه با موفقیت تایید شد.",
                             'project_id': project.id,
                             'status': project.status},status=status.HTTP_200_OK)
        else:
            raise PermissionDenied("شما اجازه دسترسی به این بخش را ندارید.")
    @action(detail=True, methods=['post'], url_path='project-rejection')
    def reject_project(self,request,pk=None):
        user=self.request.user
        if is_admin(user) or (user.role==user.ROLE.INSTRUCTOR and project.classroom.instructor==user):
            with transaction.atomic():
               project=get_object_or_404(Project.objects.select_for_update(),pk=pk)
               if project.status!=Project.Status.PENDING_ACTIVATION:
                   raise PermissionDenied("این پروژه در وضعیت تایید نشده قرار ندارد.")
               project.status=Project.Status.REJECTED
               reason=request.data.get('reason')
               if reason:
                   project.rejection_reason=reason
               project.save(update_fields=["status",'updated_at ',"rejection_reason"])
            return Response({"message":"پروژه  رد شد.",
                             'project_id': project.id,
                             'status': project.status},status=status.HTTP_200_OK)
        else:
            raise PermissionDenied("شما اجازه دسترسی به این بخش را ندارید.")
class ProjectMembershipViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectMembershipSerializer
    def get_queryset(self):
       user=self.request.user
       queryset=ProjectMembership.objects.select_related('project',
                                                         'student__profile',
                                                         'project__owner__profile',
                                                         'project__classroom',
                                                         'project__classroom__instructor')
       if is_admin(user):
           return queryset
       if user.role==user.Role.STUDENT:
            return queryset.filter(Q(student=user)|Q(project__owner=user)).distinct()
       if user.role==user.Role.INSTRUCTOR:
            return queryset.filter(project__classroom__instructor=user)
       return queryset.none()
    def get_permissions(self):
        return[IsAuthenticated()]
    @action(detail=False, methods=['get'], url_path='my-memberships')
    def my_memberships(self,request):
        user=self.request.user
        queryset=self.get_queryset().filter(student=user)
        serializer=self.get_serializer(queryset,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    @action(detail=True, methods=['delete'], url_path='remove')
    def remove(self,request,pk=None):
        user=self.request.user
        membership=get_object_or_404(self.get_queryset(),pk=pk)
        project=membership.project
        if project.owner!=user  or not is_admin(user):
           raise PermissionDenied("شما اجازه حذف عضویت را ندارید.")
        if project.status!=Project.Status.PENDING_ACTIVATION:
            raise PermissionDenied("شما اجازه حذف عضویت را ندارید.")
        with transaction.atomic():
            membership=get_object_or_404(ProjectMembership.objects.select_for_update(),pk=membership.id)
            membership.delete()
        return Response({"message":"عضویت با موفقیت حذف شد."},status=status.HTTP_200_OK)

    @action(detail=True,methods=['post'],url_path='leave')
    def leave(self,request,pk=None):
        membership=self.get_object()
        if membership.student_id!=request.user.id:
            raise PermissionDenied(
                "شما اجازه خروج عضویت دیگران رو ندارید"
            )
        project=membership.project
        if project.status!=Project.Status.PENDING_ACTIVATION:
            raise ValidationError(
                "در این وضعیت اجازه خروج ندارید"
            )
        membership.delete()
        return Response({
            "message":"شما از پروژه خارج شدید"
        })