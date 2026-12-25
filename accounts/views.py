from django.shortcuts import render
from django.contrib.auth import get_user_model
from rest_framework.views import APIView

from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.response import Response

from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import OTP, UserProfile
from accounts.serializers import RequstOTPSerializer, UserProfileSerializer, VerifyOTPSerializer
# Create your views here.
from drf_spectacular.utils import extend_schema
User = get_user_model()
class RequestOTPView(APIView):
    permission_classes = [AllowAny]
    authentication_classes=[]
    @extend_schema(request=RequstOTPSerializer)
    def post(self, request):
       serializer = RequstOTPSerializer(data=request.data)
       serializer.is_valid(raise_exception=True) 
       phone = serializer.validated_data['phone']

       code=OTP.generate_otp()
       user, created = User.objects.get_or_create(phone=phone, defaults={'username': phone})
       if created:
           user.set_unusable_password()
           user.save()
           OTP.objects.update_or_create(user=user, defaults={'code': code, 'is_used': False,})
           print(code)
           return Response({'message': 'OTP sent successfully', 'otp': code})
       if user is not None:
            OTP.objects.update_or_create(user=user, defaults={'code': code, 'is_used': False},)
            return Response({'message': 'OTP sent successfully', 'otp': code})
       return Response({'message': 'Otp or create user fail',},status=500)
class VerifyOTPView(APIView):
    # permission_classes = [AllowAny]
    authentication_classes=[]
    permission_classes=[AllowAny]
    @extend_schema(request=VerifyOTPSerializer)
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data['phone']
        code = serializer.validated_data['code']
        try:
            user = User.objects.get(phone=phone)
            if user is not None:
                otp = OTP.objects.get(user=user)
                if otp is None:
                    return Response({'error': 'OTP not found for this phone number'}, status=404)
                print(f"OTP code: {otp.code}, is_used: {otp.is_used}, is_expired: {otp.is_expired()},create_at:{otp.created_at}")
                if not otp.is_expired() and otp.code == code:
                    otp.is_used = True
                    otp.save()
                    user = otp.user
                    user.is_verified = True
                    user.save()
                    # return Response({'message': 'OTP verified successfully'})
                
            
                    refresh = RefreshToken.for_user(user)
                    return Response({ 
                        'message': 'OTP verified successfully',
                            'access': str(refresh.access_token),
                            'refresh': str(refresh),
                    })  
                else:
                            return Response({'error': 'Invalid or expired OTP'}, status=400)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
class UserProfileView(RetrieveUpdateAPIView):
    permission_classes=[
        IsAuthenticated
    ]
    serializer_class=UserProfileSerializer
    def get_object(self):
        profile,created=UserProfile.objects.get_or_create(user=self.request.user)
        return profile