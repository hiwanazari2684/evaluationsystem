from django.db import models
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
# from phonenumber_field.modelfields import PhoneNumberField
# Create your models here.
from django.conf import settings
class UserManger(BaseUserManager):
    def create_user(self,phone,password=None, **extra_fields):
       if not phone:
           raise ValueError("Phone Number is reuired")
       extra_fields.setdefault('is_staff',False)
       extra_fields.setdefault('is_superuser',False)
       user=self.model(phone=phone,**extra_fields)
       user.set_unusable_password()
       user.save(using=self._db)
       return user
    def create_superuser(self,username,email=None,password=None, **extra_fields):
        extra_fields.setdefault('is_staff',True)
        extra_fields.setdefault('is_superuser',True)
        extra_fields.setdefault('is_active',True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        if not username:
            raise ValueError("Username is required")
        if not email:
            raise ValueError("Email is required")
        if not password:
            raise ValueError("Password is required")
        user=self.model(username=username,email=self.normalize_email(email) ,**extra_fields)
        user.set_password(password) 
        user.save(using=self._db)
        return user

class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT="student","دانشجو"
        INSTRUCTOR="instructor","مدرس"
        ADMIN="admin","ادمین"
    role=models.CharField(max_length=20,choices=Role.choices,default=Role.STUDENT)

    phone=models.CharField(max_length=15,unique=True,null=True,blank=True)
    is_verified=models.BooleanField(default=False)
    USERNAME_FIELD='username' 
    REQUIRED_FIELDS=['email']
    objects=UserManger()
    def __str__(self):
        if self.phone:
            return str(self.phone)
        return self.username or str(self.pk)
class OTP(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='otp')
    code=models.CharField(max_length=6)
    created_at=models.DateTimeField(auto_now=True)
    is_used=models.BooleanField(default=False)
    def is_expired(self):
        from django.utils import timezone
        expiration_time = self.created_at + timezone.timedelta(minutes=5)
        
        return(not self.is_used) and timezone.now() > expiration_time

    @staticmethod
    def generate_otp():
        import random
        return str(random.randint(100000, 999999))
    def __str__(self):
        return f"OTP for {self.user.phone} - {self.code}"
class UserProfile(models.Model):
    class Gender(models.TextChoices):
        MALE='male','Male'
        FEMALE='female','Female',
        OTHER='other','Other'
        NOTE_SPECIFIED='تعیین نشده'
    user=models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,related_name='profile')
        
    first_name=models.CharField(verbose_name="نام",max_length=60,blank=False)
    last_name=models.CharField(verbose_name="نام خانوادگی",max_length=100,blank=False)
    avatar=models.ImageField(verbose_name="تصویر",
        upload_to="user/avatar/",
        blank=True,
        null=True
    )
    gender=models.CharField(verbose_name="جنسیت",
        max_length=20,
        choices=Gender.choices,
        default=Gender.NOTE_SPECIFIED
    )
    bio=models.TextField(verbose_name="بیوگرافی",max_length=500,blank=True)
    student_id=models.CharField(verbose_name="شماره دانشجویی",max_length=20,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.first_name} {self.last_name} "
    class Meta:
        verbose_name="پروفایل کاربری"
        verbose_name_plural="پروفایل کاربران"