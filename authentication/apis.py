from django.contrib.auth import authenticate
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from authentication.serializers import (
    LoginInputSerializer,
    RefreshInputSerializer,
    RegisterInputSerializer,
    TokenOutputSerializer,
)
from users.models import User


class RegisterAPIView(APIView):
    permission_classes = (AllowAny,)

    @extend_schema(
        request=RegisterInputSerializer,
        responses={
            "201": TokenOutputSerializer,
            "400": RegisterInputSerializer,
        },
        summary="Register a new user",
        description="""
        Creates a new user account and returns authentication tokens.

        Main behavior:
        - Validates incoming registration data.
        - Creates a new user using create_user method.
        - Generates JWT access and refresh tokens for the user.
        - Returns the tokens in the response.

        Rules:
        - All required fields must pass validation.
        - Username/email uniqueness is enforced by the User model.

        Request Body:
        - Fields defined in RegisterInputSerializer (e.g., username, password, etc.).

        Response:
        - 201 Created: Returns access and refresh tokens.
        - 400 Bad Request: If validation fails.

        Notes:
        - This endpoint is publicly accessible (AllowAny permission).
        - Password handling is managed by create_user for hashing.
        """,
    )
    def post(self, request: Request) -> Response:
        serializer = RegisterInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.create_user(**serializer.validated_data)
        refresh_token = RefreshToken.for_user(user=user)

        output_data = {
            "access_token": refresh_token.access_token,
            "refresh_token": refresh_token,
        }

        return Response(
            data=TokenOutputSerializer(instance=output_data).data,
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(APIView):
    permission_classes = (AllowAny,)

    @extend_schema(
        request=LoginInputSerializer,
        responses={
            "200": TokenOutputSerializer,
            "400": LoginInputSerializer,
            "401": "Unauthorized",
        },
        summary="Login user",
        description="""
        Authenticates a user and returns JWT tokens.

        Main behavior:
        - Validates incoming login credentials.
        - Authenticates the user using provided credentials.
        - If authentication succeeds, generates access and refresh tokens.
        - Returns tokens in the response.

        Rules:
        - Invalid credentials result in an authentication error.
        - Only active users can authenticate successfully.

        Request Body:
        - Fields defined in LoginInputSerializer (e.g., username/email and password).

        Response:
        - 200 OK: Returns access and refresh tokens.
        - 400 Bad Request: If validation fails.
        - 401 Unauthorized: If authentication fails.

        Notes:
        - This endpoint is publicly accessible (AllowAny permission).
        - Uses Django authenticate() for credential verification.
        """,
    )
    def post(self, request: Request) -> Response:
        serializer = LoginInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = authenticate(request=request, **serializer.validated_data)
        if not user:
            raise AuthenticationFailed()

        refresh_token = RefreshToken.for_user(user=user)

        output_data = {
            "access_token": refresh_token.access_token,
            "refresh_token": refresh_token,
        }

        return Response(
            data=TokenOutputSerializer(instance=output_data).data,
            status=status.HTTP_200_OK,
        )


class RefreshAPIView(APIView):
    permission_classes = (AllowAny,)

    @extend_schema(
        request=RefreshInputSerializer,
        responses={
            "200": TokenOutputSerializer,
            "400": RefreshInputSerializer,
            "401": "Unauthorized",
        },
        summary="Refresh access token",
        description="""
        Generates a new access token using a valid refresh token.

        Main behavior:
        - Validates incoming refresh token data.
        - Attempts to decode and verify the provided refresh token.
        - If valid, generates a new access token.
        - Returns both access and refresh tokens.

        Rules:
        - Invalid, expired, or malformed refresh tokens are rejected.
        - AuthenticationFailed is raised for any token errors.

        Request Body:
        - refresh_token (string): Valid JWT refresh token.

        Response:
        - 200 OK: Returns new access and refresh tokens.
        - 400 Bad Request: If request validation fails.
        - 401 Unauthorized: If token is invalid or expired.

        Notes:
        - This endpoint is publicly accessible (AllowAny permission).
        - Uses SimpleJWT RefreshToken for token handling.
        """,
    )
    def post(self, request: Request) -> Response:
        serializer = RefreshInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            refresh_token = RefreshToken(
                token=serializer.validated_data.get("refresh_token"),
            )
        except (TokenError, InvalidToken, KeyError) as e:
            raise AuthenticationFailed(e)

        output_data = {
            "access_token": refresh_token.access_token,
            "refresh_token": refresh_token,
        }

        return Response(
            data=TokenOutputSerializer(instance=output_data).data,
            status=status.HTTP_200_OK,
        )
