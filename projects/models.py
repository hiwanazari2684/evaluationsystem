from django.db import models
from django.core.validators import FileExtensionValidator
# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True,verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True,verbose_name="تاریخ به‌روزرسانی")

    class Meta:
        abstract = True
class Project(BaseModel):
    class ProjectType(models.TextChoices):
        INDIVIDUAL='individual','فردی'
        GROUP='group','گروهی'
    class Status(models.TextChoices):
        DRAFT='draft','پیش نویس'
        PENDING_ACTIVATION='pending_activation','در انتظار فعال سازی'
        EVALUATION_READY='evaluation_ready','آماده ارزیابی'
        EVALUATION_IN_PROGRESS='evaluation_in_progress','در حال ارزیابی'
        EVALUATION_COMPLETED='evaluation_completed','ارزیابی شده'
        RESAULT_PUBLISHED='result_published','نتیجه منتشر شده'
        REJECTED='rejected','رد شده'
        CANCELLED='cancelled','لغو شده'
    title = models.CharField(verbose_name="عنوان پروژه",max_length=100)
    description = models.TextField(verbose_name="توضیحات",blank=True)
    project_type = models.CharField(verbose_name="نوع پروژه",max_length=20,choices=ProjectType.choices,default=ProjectType.INDIVIDUAL)
    status = models.CharField(verbose_name="وضعیت",max_length=30,choices=Status.choices,default=Status.DRAFT)
    submit_at = models.DateTimeField(verbose_name="تاریخ ارسال",null=True,blank=True)
    reject_reason = models.TextField(verbose_name="دلیل رد شدن",blank=True)
    classroom = models.ForeignKey('academics.ClassCourse',verbose_name="کلاس درس",on_delete=models.PROTECT,related_name="projects")
    owner = models.ForeignKey('accounts.User',verbose_name="مالک پروژه",on_delete=models.PROTECT,related_name="owned_projects")
    github_link = models.URLField(verbose_name="لینک گیت هاب",blank=True)
    class Meta:
        verbose_name = "پروژه"
        verbose_name_plural = "پروژه ها"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status','created_at']),
            
        ]
    def __str__(self):
        return f"{self.title} - {self.status}"
class ProjectMembership(BaseModel):
    project=models.ForeignKey('Project',verbose_name="پروژه",on_delete=models.CASCADE,related_name="memberships")
    # member=models.ForeignKey('accounts.User',verbose_name="عضو",on_delete=models.CASCADE,related_name="project_memberships")
    student=models.ForeignKey('accounts.User',verbose_name="عضو",on_delete=models.CASCADE,related_name="project_memberships")
    joined_at=models.DateTimeField(verbose_name="تاریخ عضویت",auto_now_add=True)
    class Meta:
        verbose_name = "عضویت در پروژه"
        verbose_name_plural = "عضویت ها در پروژه"
        unique_together = ('project', 'student')
    def __str__(self):
        return f"{self.student.profile.first_name} {self.student.profile.last_name } - {self.project.title}"
class ProjectInvitation(BaseModel):
    class Status(models.TextChoices):
        PENDING='pending','در انتظار پاسخ'
        ACCEPTED='accepted','پذیرفته شده'
        REJECTED='rejected','رد شده'
    project=models.ForeignKey('Project',verbose_name="پروژه",on_delete=models.CASCADE,related_name="invitations")
    invited_student=models.ForeignKey('accounts.User',verbose_name="دانشجوی دعوت شده",on_delete=models.CASCADE,related_name="project_invitations")
    invited_by=models.ForeignKey('accounts.User',verbose_name="دعوت کننده",on_delete=models.CASCADE,related_name="sent_project_invitations")
    status=models.CharField(verbose_name="وضعیت",max_length=20,choices=Status.choices,default=Status.PENDING)
    responded_at=models.DateTimeField(verbose_name="تاریخ پاسخ",null=True,blank=True)
    class Meta:
        verbose_name = "دعوت به پروژه"
        verbose_name_plural = "دعوت ها به پروژه"
        unique_together = ('project', 'invited_student')
    def __str__(self):
        return f"{self.invited_student.profile.first_name} {self.invited_student.profile.last_name} - {self.project.title}"
class ProjectDocument(BaseModel):
    project=models.ForeignKey('Project',verbose_name="پروژه",on_delete=models.CASCADE,related_name="documents")
    title=models.CharField(verbose_name="عنوان سند",max_length=100)
    file=models.FileField(verbose_name="فایل سند",upload_to="project/documents/",
                          validators=[FileExtensionValidator(allowed_extensions=['pdf','doc','docx','txt','zip','rar','jpg','jpeg','png','mp4','avi','mkv'])])
    uploaded_by=models.ForeignKey('accounts.User',verbose_name="بارگذاری کننده",on_delete=models.CASCADE,related_name="uploaded_project_documents")
    uploaded_at=models.DateTimeField(verbose_name="تاریخ بارگذاری",auto_now_add=True)
    class Meta:
        verbose_name = "سند پروژه"
        verbose_name_plural = "اسناد پروژه"
    def __str__(self):
        return f"{self.title} - {self.project.title}"