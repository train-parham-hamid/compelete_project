from django.http import HttpRequest
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAdminUser
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User
from users.serializers import (
    UserDetailInputSerializer,
    UserInputSerializer,
    UserOutputSerializer,
)


class UserListCreateAPIView(APIView):
    permission_classes = (IsAdminUser,)

    @extend_schema(
        request=None,
        responses={
            "200": UserOutputSerializer,
            "403": "Forbidden",
        },
        summary="List all users",
        description="""
        Retrieves a list of all registered users.

        Main behavior:
        - Fetches all users from the database.
        - Serializes the user list and returns it in the response.

        Rules:
        - Only admin users can access this endpoint.

        Request Body:
        - None.

        Response:
        - 200 OK: Returns a list of all users.
        - 403 Forbidden: If the user does not have admin permissions.

        Notes:
        - This endpoint is restricted to admin users only (IsAdminUser permission).
        - Returns all user records without pagination (if not implemented elsewhere).
        """,
    )
    def get(self, request: Request) -> Response:
        users = User.objects.all()

        return Response(
            data=UserOutputSerializer(instance=users, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=UserInputSerializer,
        responses={
            "201": UserOutputSerializer,
            "400": UserInputSerializer,
            "403": "Forbidden",
        },
        summary="Create a new user",
        description="""
        Creates a new user in the system.

        Main behavior:
        - Validates incoming user data.
        - Creates a new user using create_user method (ensures password hashing).
        - Returns the created user details in the response.

        Rules:
        - Only admin users are allowed to access this endpoint.
        - Input data must pass serializer validation.

        Request Body:
        - Fields defined in UserInputSerializer (e.g., username, password, email, etc.).

        Response:
        - 201 Created: Returns the newly created user.
        - 400 Bad Request: If validation fails.
        - 403 Forbidden: If the user is not an admin.

        Notes:
        - Password is securely hashed via create_user.
        - This endpoint is restricted to admin users only (IsAdminUser permission).
        """,
    )
    def post(self, request: Request) -> Response:
        serializer = UserInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.create_user(**serializer.validated_data)

        return Response(
            data=UserOutputSerializer(instance=user).data,
            status=status.HTTP_201_CREATED,
        )


class UserRetrieveUpdateDestroyAPIView(APIView):
    permission_classes = (IsAdminUser,)

    @extend_schema(
        request=None,
        responses={
            "200": UserOutputSerializer,
            "404": "Not Found",
            "403": "Forbidden",
        },
        summary="Retrieve a user by ID",
        description="""
        Retrieves a single user by their unique ID.

        Main behavior:
        - Fetches a user using the provided user_id.
        - If the user exists, returns user details.
        - If the user does not exist, raises a 404 error.

        Rules:
        - Only admin users can access this endpoint.

        Parameters:
        - user_id (int): Unique identifier of the user.

        Response:
        - 200 OK: Returns user details.
        - 404 Not Found: If no user exists with the given ID.
        - 403 Forbidden: If the requester is not an admin.

        Notes:
        - This is a read-only endpoint.
        - Uses a safe lookup with .filter().first() to avoid exceptions.
        """,
    )
    def get(self, request: HttpRequest, user_id: int) -> Response:
        user = User.objects.filter(id=user_id).first()
        if not user:
            raise NotFound("User with this id was not found !")

        return Response(
            data=UserOutputSerializer(instance=user).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=UserDetailInputSerializer,
        responses={
            "200": UserOutputSerializer,
        },
        summary="Fully update a user",
        description="""
        Fully updates an existing user by their unique ID.

        This endpoint replaces the user's details with the provided data.
        All fields included in the request body will be validated and then
        updated in the database.

        The system retrieves the user by ID, applies the validated fields,
        and saves the updated record.

        Error Handling:
        - 404 Not Found: If no user exists with the given ID.
        - 400 Bad Request: If the request data fails validation.

        Parameters:
        - user_id (int): Unique identifier of the user to be updated.

        Request Body:
        - UserDetailInputSerializer: Contains all required and optional
        fields for updating the user.

        Response:
        - 200 OK: Returns the updated user data using UserOutputSerializer.
        """,
    )
    def put(self, request: Request, user_id: int) -> Response:
        serializer = UserDetailInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.filter(id=user_id).first()
        if not user:
            raise NotFound("User with this id was not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(user, key, value)

        user.save(update_fields=validated_data.keys())

        return Response(
            data=UserOutputSerializer(instance=user).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=UserDetailInputSerializer,
        responses={
            "200": UserOutputSerializer,
        },
        summary="Partially update a user",
        description="""
        Partially updates an existing user by their unique ID.

        This endpoint allows updating only specific fields of a user
        without affecting other existing data.

        The provided fields in the request body are validated and then
        applied to the existing user record.

        Error Handling:
        - 404 Not Found: If no user exists with the given ID.
        - 400 Bad Request: If the request data fails validation.

        Parameters:
        - user_id (int): Unique identifier of the user to be updated.

        Request Body:
        - UserDetailInputSerializer (partial): Contains one or more
        fields to update. All fields are optional in this mode.

        Response:
        - 200 OK: Returns the updated user data using UserOutputSerializer.
        """,
    )
    def patch(self, request: Request, user_id: int) -> Response:
        serializer = UserDetailInputSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        user = User.objects.filter(id=user_id).first()
        if not user:
            raise NotFound("User with this id was not found !")

        validated_data = serializer.validated_data

        for key, value in validated_data.items():
            setattr(user, key, value)

        user.save(update_fields=validated_data.keys())

        return Response(
            data=UserOutputSerializer(instance=user).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=None,
        responses={
            "204": None,
        },
        summary="Delete a user",
        description="""
        Deletes an existing user by their unique ID.

        This endpoint permanently removes the user record from the system.
        Once deleted, the user data cannot be recovered.

        The system first checks whether the user exists.
        If the user is found, it is deleted; otherwise, a 404 error is returned.

        Error Handling:
        - 404 Not Found: If no user exists with the given ID.

        Parameters:
        - user_id (int): Unique identifier of the user to be deleted.

        Response:
        - 204 No Content: Indicates successful deletion with no response body.
        """,
    )
    def delete(self, request: Request, user_id: int) -> Response:
        user = User.objects.filter(id=user_id).first()
        if not user:
            raise NotFound("User with this id was not found !")

        user.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)
