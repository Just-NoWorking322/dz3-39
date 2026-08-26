from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenRefreshView

from .models import UserProfile
from .permissions import IsManager
from .serializers import (
    LoginSerializer,
    RegisterSerializer,
    UserProfileSerializer,
)
from .tokens import jwt_payload, profile_data, token_payload


def _check_password(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
        username=serializer.validated_data['username'],
        password=serializer.validated_data['password'],
    )
    if user is None:
        return None, Response(
            {'detail': 'Неверный логин или пароль.'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return user, None


class RegisterView(APIView):
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

    @extend_schema(
        tags=['users'],
        summary='Регистрация',
        request=RegisterSerializer,
        responses={201: OpenApiResponse(description='Профиль создан')},
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {'profile': profile_data(user)},
            status=status.HTTP_201_CREATED,
        )


class TokenLoginView(APIView):
    permission_classes = (AllowAny,)
    serializer_class = LoginSerializer

    @extend_schema(
        tags=['users'],
        summary='Логин (DRF Token)',
        request=LoginSerializer,
        responses={200: OpenApiResponse(description='token + profile')},
    )
    def post(self, request):
        user, error = _check_password(request)
        if error:
            return error
        return Response(token_payload(user))


class TokenLogoutView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=['users'],
        summary='Выход (удаление Token)',
        request=None,
        responses={204: OpenApiResponse(description='Токен удалён')},
    )
    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class JWTLoginView(APIView):
    permission_classes = (AllowAny,)
    serializer_class = LoginSerializer

    @extend_schema(
        tags=['users'],
        summary='Логин (JWT)',
        request=LoginSerializer,
        responses={200: OpenApiResponse(description='access + refresh + profile')},
    )
    def post(self, request):
        user, error = _check_password(request)
        if error:
            return error
        return Response(jwt_payload(user))


@extend_schema_view(
    post=extend_schema(
        tags=['users'],
        summary='Обновить JWT access',
        request=TokenRefreshSerializer,
        responses={200: OpenApiResponse(description='новый access')},
    ),
)
class JWTRefreshView(TokenRefreshView):
    permission_classes = (AllowAny,)


class MeView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        tags=['users'],
        summary='Текущий пользователь',
        responses={200: OpenApiResponse(description='profile')},
    )
    def get(self, request):
        return Response(profile_data(request.user))


@extend_schema_view(
    get=extend_schema(tags=['users'], summary='Список профилей (manager)'),
)
class UserListView(generics.ListAPIView):
    queryset = UserProfile.objects.select_related('user').all()
    serializer_class = UserProfileSerializer
    permission_classes = (IsManager,)


class VerifyUserView(APIView):
    permission_classes = (IsManager,)

    @extend_schema(
        tags=['users'],
        summary='Верифицировать пользователя (manager)',
        request=None,
        responses={200: UserProfileSerializer},
    )
    def post(self, request, pk):
        profile = get_object_or_404(UserProfile, pk=pk)
        profile.is_verified = True
        profile.save(update_fields=['is_verified'])
        return Response(UserProfileSerializer(profile).data)
