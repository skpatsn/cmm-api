from django.shortcuts import render

# Create your views here.
# accounts/views.py
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from .serializers import LoginSerializer

# class LoginView(APIView):
#     def post(self, request):
#         serializer = LoginSerializer(data=request.data)
#         if serializer.is_valid():
#             return Response(serializer.validated_data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import LoginSerializer
from rest_framework.permissions import AllowAny

class LoginView(APIView):
    permission_classes = [AllowAny]  # <-- this allows anyone to call login
    """
    Professional login API for CMM app.
    Accepts username, password, role.
    Returns token if credentials are valid.
    """

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(
                {
                    "success": True,
                    "user": {
                        "id": serializer.validated_data["user_id"],
                        "username": serializer.validated_data["username"],
                        "role": serializer.validated_data["role"],
                    },
                    "token": serializer.validated_data["token"],
                },
                status=status.HTTP_200_OK,
            )
        return Response(
            {
                "success": False,
                "errors": serializer.errors
            },
            status=status.HTTP_401_UNAUTHORIZED,
        )
