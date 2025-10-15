# accounts/serializers.py
from rest_framework import serializers
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User

# class LoginSerializer(serializers.Serializer):
#     username = serializers.CharField()
#     password = serializers.CharField()
#     role = serializers.ChoiceField(choices=User.ROLE_CHOICES)

#     def validate(self, data):
#         user = authenticate(username=data['username'], password=data['password'])
#         if user and user.role == data['role']:
#             refresh = RefreshToken.for_user(user)
#             return {
#                 'username': user.username,
#                 'role': user.role,
#                 'token': str(refresh.access_token),
#             }
#         raise serializers.ValidationError("Invalid credentials or role")


from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=["USER", "HO", "MGMT"])

    def validate(self, data):
        username = data.get("username")
        password = data.get("password")
        role = data.get("role")

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError("Invalid username or password")

            # Optional: check user role if you have a profile model
            # Example: user.profile.role == role
            if hasattr(user, "profile") and getattr(user.profile, "role", None) != role:
                raise serializers.ValidationError("Role mismatch")

            # Add user & token to validated data
            token, _ = Token.objects.get_or_create(user=user)
            data["user_id"] = user.id
            data["username"] = user.username
            data["role"] = role
            data["token"] = token.key
            return data
        else:
            raise serializers.ValidationError("Must provide username and password")
