from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User
from shop.models import Cart
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    LogoutSerializer,
    ChangePasswordSerializer,
    RequestPasswordResetSerializer,
    SetNewPasswordSerializer,
)



class AuthViewSet(viewsets.GenericViewSet):
    """
    Authentication endpoints:
      POST /auth/register/   -> create account
      POST /auth/login/      -> obtain access + refresh tokens
      POST /auth/logout/     -> blacklist refresh token
      POST /auth/refresh/    -> rotate refresh token
      GET  /auth/me/         -> current user profile
    """

    permission_classes = [AllowAny]
    serializer_class = UserSerializer  # default, overridden per action

    def get_serializer_class(self):
        if self.action == "register":
            return UserRegistrationSerializer
        if self.action == "login":
            return UserLoginSerializer
        if self.action == "logout":
            return LogoutSerializer
        if self.action == "change_password":
            return ChangePasswordSerializer
        if self.action == "password_reset":
            return RequestPasswordResetSerializer
        if self.action == "password_reset_confirm":
            return SetNewPasswordSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ("register", "login", "refresh"):
            return [AllowAny()]
        return [IsAuthenticated()]

    # ---------- Endpoints ----------

    @action(detail=False, methods=["post"], url_path="register")
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Return tokens immediately after registration (optional)
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"], url_path="login")
    def login(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["post"], url_path="logout")
    def logout(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data["refresh"])
            token.blacklist()
        except TokenError:
            return Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {"detail": "Successfully logged out."}, status=status.HTTP_205_RESET_CONTENT
        )

    @action(detail=False, methods=["post"], url_path="refresh")
    def refresh(self, request):
        from rest_framework_simplejwt.serializers import TokenRefreshSerializer

        serializer = TokenRefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get", "patch"], url_path="me")
    def me(self, request):
        if request.method == "GET":
            return Response(UserSerializer(request.user).data)

        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    @action(detail=False, methods=["post"], url_path="change-password")
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        old_password = request.data.get("old_password")

        # optional check for old password since serializer commented it out
        if old_password and not user.check_password(old_password):
            return Response(
                {"old_password": "Old password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response(
            {"message": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"], url_path="password-reset")
    def password_reset(self, request):
        serializer = RequestPasswordResetSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        # The serializer already generates the link and sends the email.
        # We return a generic message to avoid leaking whether the email exists.
        return Response(
            {"message": "If the email exists, a password reset link has been sent."},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"], url_path="password-reset/confirm")
    def password_reset_confirm(self, request):
        serializer = SetNewPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            {"message": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )
    

class UserApiSet(viewsets.ModelViewSet):
    # queryset = Product.objects.all()
    serializer_class = UserSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    lookup_field = "slug"
    filterset_fields = ["first_name", "last_name", "email", "role"]
    search_fields = ["first_name", "last_name", "email"]
    ordering_fields = ["first_name", "date_of_birth"]
    def get_queryset(self):
        user = self.request.user
        # Check if the user is authenticated and is staff (or a superuser)
        if user and user.is_authenticated and user.is_staff:
            return User.objects.all()
        
        # Otherwise, only return active products for regular users or guests
        return User.objects.filter(is_active=True)
    
    def get_permissions(self):
        if self.action in ["list", "retrieve",]:
            return [AllowAny()]
        return [IsAuthenticated(),IsAdminUser()]
    
