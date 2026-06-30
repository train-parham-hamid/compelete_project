from django.urls import path

from users.apis import UserListCreateAPIView, UserRetrieveUpdateDestroyAPIView

urlpatterns = [
    path(
        route="",
        view=UserListCreateAPIView.as_view(),
        name="user-list-create",
    ),
    path(
        route="<int:user_id>/",
        view=UserRetrieveUpdateDestroyAPIView.as_view(),
        name="user-retrieve-update-destroy",
    ),
]
