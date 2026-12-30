from rest_framework import serializers

from accounts.models import User, UserProfile
class RequstOTPSerializer(serializers.Serializer):
    phone=serializers.CharField(max_length=15)
class VerifyOTPSerializer(serializers.Serializer):
    phone=serializers.CharField(max_length=15)
    code=serializers.CharField(max_length=6)
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['id','username','email','phone','is_verified']
        read_only_fields=fields
class UserProfileSerializer(serializers.ModelSerializer):
    phone=serializers.CharField(
        source="user.phone",
        read_only=True
    )
    class Meta:
        model=UserProfile
        fields=["id","phone","first_name","last_name","avatar","gender","bio"]
        read_only_fields=["id","phone"]
    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"