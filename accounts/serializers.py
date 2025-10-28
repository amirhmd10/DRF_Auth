from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from .models import User , Profile
from django.contrib.auth.password_validation import validate_password
from .authentication.redis_helper import get_otp


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

    def validate(self, data):
        return validate_password(data['password'])


class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()
    password = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    def validate(self, attrs):
        identifier = attrs.get('identifier')
        password = attrs.get('password')
        user =(User.objects.filter(email=identifier).first() or
               User.objects.filter(username=identifier).first())

        if not user or not user.check_password(password):
            raise AuthenticationFailed('Invalid username or password')
        attrs['user'] = user
        return attrs

class VerifyOTPSerializer(serializers.Serializer):
    otp = serializers.CharField()
    email = serializers.EmailField()

    #we creat this in redis_helper to check the otp code

    def validate(self, attrs):
        real = get_otp(attrs['email'])

        if not real or real != attrs['otp']:
            raise AuthenticationFailed('Invalid OTP')
        return attrs

class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField()
    new_password = serializers.CharField(style={'input_type': 'password'}, write_only=True)


    def validate(self, attrs):
        real = get_otp(attrs['email'])
        if not real or real != attrs['otp']:
            raise AuthenticationFailed('Invalid OTP')
        validate_password(attrs['new_password'])  #This method is in Python
        return attrs

    def save(self, **kwargs):
        email = self.validated_data['email']
        user = User.objects.get(email=email)
        user.set_password(self.validated_data['new_password'])
        user.save()
        from authentication.redis_helper import clear_otp
        clear_otp(email)
        return user

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(style={'input_type': 'password'}, write_only=True)
    new_password = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    def validate(self, attrs):
        user = self.validated_data['user']
        if not user or not user.check_password(attrs['old_password']):
            raise AuthenticationFailed('Invalid OTP')
        return attrs

    def validate_new_password(self, new_password):
        validate_password(new_password)
        return new_password

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user



class ProfileSerializer(serializers.ModelSerializer):
    completion = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Profile
        fields = ['bio', 'phone_number', 'location', 'completion' , 'birth_date', 'avatar']
        read_only_fields = ['completion']

    def get_completion(self, obj):
        total = 5
        filled = 0
        for i in  ['bio', 'phone_number', 'location' , 'birth_date', 'avatar'] :
            val = getattr(obj, i)
            if val:
                filled += 1
        return int((filled/total)*100)




class TwoFactorSerializer(serializers.Serializer):
    enable = serializers.BooleanField(default=False)




