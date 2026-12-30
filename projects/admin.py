from django.contrib import admin

from projects.models import *

# Register your models here.
class ProjectMembershipInline(admin.TabularInline):
    model = ProjectMembership
    extra = 1
    verbose_name = "عضو پروژه"
    verbose_name_plural = "اعضای پروژه"
class ProjectInvitationInline(admin.TabularInline):
    model = ProjectInvitation
    extra = 1
    verbose_name = "دعوت به پروژه"
    verbose_name_plural = "دعوت ها به پروژه"
class ProjectDocumentInline(admin.TabularInline):
    model = ProjectDocument
    extra = 1
    verbose_name = "مستند پروژه"
    verbose_name_plural = "مستندات پروژه"
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'project_type', 'classroom', 'owner', 'submit_at')
    list_filter = ('status', 'project_type', 'classroom')
    search_fields = ('title', 'description', 'github_link')
    inlines = [ProjectMembershipInline, ProjectInvitationInline, ProjectDocumentInline]
