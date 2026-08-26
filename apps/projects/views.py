from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, extend_schema_view

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Project
from .serializers import ProjectSerializer


@extend_schema_view(
    get=extend_schema(
        tags=['projects'],
        summary='Список проектов',
        operation_id='projects_list',
    ),
    post=extend_schema(
        tags=['projects'],
        summary='Создать проект',
        operation_id='projects_create',
    ),
)
class ProjectListApi(APIView):
    serializer_class = ProjectSerializer

    def get(self, request):
        projects = Project.objects.all()
        serializer = ProjectSerializer(projects, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(
        tags=['projects'],
        summary='Детали проекта',
        operation_id='projects_retrieve',
    ),
    put=extend_schema(
        tags=['projects'],
        summary='Обновить проект',
        operation_id='projects_update',
    ),
    delete=extend_schema(
        tags=['projects'],
        summary='Удалить проект',
        operation_id='projects_destroy',
    ),
)
class ProjectDetailApi(APIView):
    serializer_class = ProjectSerializer

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        serializer = ProjectSerializer(project)
        return Response(serializer.data)

    def put(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        serializer = ProjectSerializer(project, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        project.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
