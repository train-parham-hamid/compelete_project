from django.urls import path

from authentication.apis import LoginAPIView, RefreshAPIView, RegisterAPIView

urlpatterns = [
    path(
        route="register/",
        view=RegisterAPIView.as_view(),
        name="register",
    ),
    path(
        route="login/",
        view=LoginAPIView.as_view(),
        name="login",
    ),
    path(
        route="refresh/",
        view=RefreshAPIView.as_view(),
        name="refresh",
    ),
]
