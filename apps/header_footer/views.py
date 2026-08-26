from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, extend_schema_view

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Header, Footer, FooterText
from .serializers import HeaderSerializer, FooterTextSerializer, FooterSerializer


@extend_schema_view(
    get=extend_schema(
        tags=['header-footer'],
        summary='Список header',
        operation_id='header_list',
    ),
    post=extend_schema(
        tags=['header-footer'],
        summary='Создать header',
        operation_id='header_create',
    ),
)
class HeaderView(APIView):
    serializer_class = HeaderSerializer

    def get(self, request):
        headers = Header.objects.all()
        serializer = HeaderSerializer(headers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = HeaderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(
        tags=['header-footer'],
        summary='Детали header',
        operation_id='header_retrieve',
    ),
    post=extend_schema(
        tags=['header-footer'],
        summary='Обновить header',
        operation_id='header_update',
    ),
    delete=extend_schema(
        tags=['header-footer'],
        summary='Удалить header',
        operation_id='header_destroy',
    ),
)
class HeaderDetailView(APIView):
    serializer_class = HeaderSerializer

    def get(self, request, pk):
        header = get_object_or_404(Header, pk=pk)
        serializer = HeaderSerializer(header)
        return Response(serializer.data)

    def post(self, request, pk):
        header = get_object_or_404(Header, pk=pk)
        serializer = HeaderSerializer(header, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        header = get_object_or_404(Header, pk=pk)
        header.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    get=extend_schema(tags=['header-footer'], summary='Список footer'),
    post=extend_schema(tags=['header-footer'], summary='Создать footer'),
)
class FooterView(APIView):
    serializer_class = FooterSerializer

    def get(self, request):
        footers = Footer.objects.all()
        serializer = FooterSerializer(footers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = FooterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(tags=['header-footer'], summary='Список footer-text'),
    post=extend_schema(tags=['header-footer'], summary='Создать footer-text'),
)
class FooterTextView(APIView):
    serializer_class = FooterTextSerializer

    def get(self, request):
        texts = FooterText.objects.all()
        serializer = FooterTextSerializer(texts, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = FooterTextSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
