from django.contrib import admin

# Register your models here.
from .models import *
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display=("user","first_name","last_name","gender")
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display=("phone","role")