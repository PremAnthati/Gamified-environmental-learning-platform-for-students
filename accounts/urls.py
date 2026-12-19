from django.urls import path

from . import views

urlpatterns = [
    path("csrf/", views.CsrfView.as_view(), name="csrf"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("verify/", views.VerifyView.as_view(), name="verify"),
    path(
        "verify/resend/",
        views.AccountEmailView.as_view(purpose="verify"),
        name="resend-verification",
    ),
    path(
        "reset/request/",
        views.AccountEmailView.as_view(purpose="reset"),
        name="request-reset",
    ),
    path("reset/", views.ResetView.as_view(), name="reset"),
    path("me/", views.ProfileView.as_view(), name="profile"),
]
