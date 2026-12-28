from django.db import models
from  django.core.validators import MinValueValidator, MaxValueValidator
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True,verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True,verbose_name="تاریخ به‌روزرسانی")

    class Meta:
        abstract = True
# Create your models here.
class AcademicTerm(BaseModel):
    title = models.CharField(verbose_name="عنوان دوره",max_length=100)
    start_date = models.DateField(verbose_name="تاریخ شروع")
    end_date = models.DateField(verbose_name="تاریخ پایان")
    is_active = models.BooleanField(verbose_name="فعال",default=False)
    class Meta:
        verbose_name = "دوره تحصیلی"
        verbose_name_plural = "دوره های تحصیلی"
    def __str__(self):
        return self.title
class Course(BaseModel):
    title = models.CharField(verbose_name="عنوان درس",max_length=100)
    code = models.CharField(verbose_name="کد درس",max_length=20,unique=True)
    description = models.TextField(verbose_name="توضیحات",blank=True)
    
    course_image = models.ImageField(verbose_name="تصویر درس",upload_to="course/images/",blank=True,null=True)
    class Meta:
        verbose_name = "درس"
        verbose_name_plural = "دروس"
    def __str__(self):
        return f"{self.title} ({self.code})"
class ClassCourse(BaseModel):
    name = models.CharField(verbose_name="نام کلاس",max_length=100)
    course = models.ForeignKey(Course,verbose_name="درس",on_delete=models.CASCADE,related_name="course")
    term = models.ForeignKey(AcademicTerm,verbose_name="دوره",on_delete=models.CASCADE,related_name="term")
    instructor = models.ForeignKey('accounts.User',verbose_name="مدرس",on_delete=models.SET_NULL,null=True,blank=True,related_name="instructor")
    # students = models.ManyToManyField('accounts.UserProfile',verbose_name="دانشجویان",blank=True,related_name="enrolled_classes")
    class Meta:
        verbose_name = "کلاس درس"
        verbose_name_plural = "کلاس های درس"
        unique_together = ('course', 'term', 'name')
    def __str__(self):
        return f"{self.course.title} - {self.term.title}"
class CourseEnrollment(BaseModel):
    class Satatus(models.TextChoices):
       Active='active','فعال'
       Inactive='inactive','غیرفعال'
    student = models.ForeignKey('accounts.User',verbose_name="دانشجو",on_delete=models.CASCADE,related_name="enrollments")
    class_course = models.ForeignKey(ClassCourse,verbose_name="کلاس درس",on_delete=models.CASCADE,related_name="class_course")
    enrolled_at = models.DateTimeField(verbose_name="تاریخ ثبت نام",auto_now_add=True)
    status = models.CharField(verbose_name="وضعیت",max_length=20,choices=Satatus.choices,default=Satatus.Active)

    class Meta:
        verbose_name = "ثبت نام در کلاس درس"
        verbose_name_plural = "ثبت نام ها در کلاس درس"
        unique_together = ('student', 'class_course')
class EvaluationCriteria(BaseModel):

    course = models.ForeignKey(Course,verbose_name="درس",on_delete=models.CASCADE,related_name="evaluation_criteria")
    title = models.CharField(verbose_name="عنوان معیار",max_length=100)
    description = models.TextField(verbose_name="توضیحات",blank=True)
    weight = models.DecimalField(verbose_name="وزن",max_digits=5,decimal_places=2,default=0.0,
                                 validators=[MinValueValidator(0),
                                              MaxValueValidator(100.0)])
    max_score = models.PositiveIntegerField(verbose_name="حداکثر امتیاز",default=100)
    is_active = models.BooleanField(verbose_name="فعال",default=True)
    order = models.PositiveIntegerField(verbose_name="ترتیب نمایش",default=0)
    class Meta:
        ordering = ['order']
        verbose_name = "معیار ارزیابی"

        constraints = [
            models.UniqueConstraint(fields=['course', 'title'], name='unique_criteria_per_course')
        ]

    def __str__(self):
        return self.title