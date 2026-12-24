# urls.py
from django.urls import path, include
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    ProfileView,
    ChangePasswordView,
    RequestPasswordResetView,
    SetNewPasswordView,
)
from .new_views import (AuthViewSet, UserApiSet)
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

router = DefaultRouter(trailing_slash=False)
router.register(r'auth', AuthViewSet, basename='authentication')
router.register(r'users', UserApiSet, basename='users')

urlpatterns = [
    path("", include(router.urls)),
    # path("signup/", RegisterView.as_view(), name="register"),
    # path("signin/", LoginView.as_view(), name="login"),
    # path("signout/", LogoutView.as_view(), name="logout"),
    # path("profile/", ProfileView.as_view(), name="profile"),
    # path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    # path("password-reset/", RequestPasswordResetView.as_view(), name="password-reset"),
    # path("password-reset/confirm/", SetNewPasswordView.as_view(), name="password-reset-confirm"),
    # path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    # path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]