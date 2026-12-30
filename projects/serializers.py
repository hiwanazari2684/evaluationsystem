from rest_framework import serializers

from accounts.serializers import UserProfileSerializer
from projects.models import Project, ProjectDocument, ProjectInvitation, ProjectMembership

class ProjectSerializer(serializers.ModelSerializer):
    owner_profile = UserProfileSerializer(source='owner.profile', read_only=True)
    class Meta:
        model = Project
        fields = ['id', 'title', 'description', 'project_type', 'status', 'submit_at', 'reject_reason', 'classroom', 'owner', 'owner_profile', 'github_link']
        read_only_fields = ['id', 'owner_profile']
        ordering = ['-created_at']
class ProjectMembershipSerializer(serializers.ModelSerializer):
    student_profile=UserProfileSerializer(source='student.profile', read_only=True)
    project = ProjectSerializer(read_only=True)
   
    class Meta:
        model = ProjectMembership
        fields = ['id', 'project', 'student',  'student_profile', 'joined_at']
        

    def get_student_name(self, obj):
        return f"{obj.student.profile.first_name} {obj.student.profile.last_name}"

class ProjectInvitationSerializer(serializers.ModelSerializer):
    invited_student_profile = UserProfileSerializer(source='invited_student.profile', read_only=True)
   

    class Meta:
        model = ProjectInvitation
        fields = ['id', 'project',  'invited_student_profile', 'invited_by', 'status', 'responded_at']

    def get_invited_student_name(self, obj):
        return f"{obj.invited_student.profile.first_name} {obj.invited_student.profile.last_name}"
class ProjectDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectDocument
        fields = "__all__"
        depth = 1