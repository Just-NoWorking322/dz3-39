import logging

from django.core.cache import cache
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics, mixins
from rest_framework.response import Response

from .models import Course, Lesson
from .serializers import CourseSerializer, LessonsSerializers

logger = logging.getLogger('course')

CACHE_KEY = 'course'
CACHE_TTL = 60


@extend_schema_view(
    get=extend_schema(
        tags=['course'],
        summary='Список курсов',
        parameters=[
            OpenApiParameter(
                name='is_published',
                type=str,
                location=OpenApiParameter.QUERY,
                description='Фильтр: true — только опубликованные',
                required=False,
            ),
        ],
    ),
    post=extend_schema(tags=['course'], summary='Создать курс'),
)
class CourseListCreateView(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    generics.GenericAPIView,
):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    def get_queryset(self):
        queryset = Course.objects.all()
        if self.request.query_params.get('is_published') == 'true':
            queryset = queryset.filter(is_published=True)
        return queryset

    def list(self, request, *args, **kwargs):
        data = cache.get(CACHE_KEY)
        if data is not None:
            logger.debug('Cache Hit')
            return Response(data)

        logger.debug('Cache Miss')
        response = super().list(request, *args, **kwargs)
        cache.set(CACHE_KEY, response.data, CACHE_TTL)
        return response

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save()
        cache.delete(CACHE_KEY)
        logger.debug('CACHE CLEAR')


@extend_schema_view(
    get=extend_schema(tags=['course'], summary='Детали курса'),
    put=extend_schema(tags=['course'], summary='Обновить курс'),
    patch=extend_schema(tags=['course'], summary='Частично обновить курс'),
    delete=extend_schema(tags=['course'], summary='Удалить курс'),
)
class CourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    def perform_update(self, serializer):
        serializer.save()
        cache.delete(CACHE_KEY)

    def perform_destroy(self, instance):
        instance.delete()
        cache.delete(CACHE_KEY)


@extend_schema_view(
    get=extend_schema(tags=['course'], summary='Уроки курса'),
    post=extend_schema(tags=['course'], summary='Создать урок'),
)
class LessonListCreateView(generics.ListCreateAPIView):
    serializer_class = LessonsSerializers
    queryset = Lesson.objects.none()

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Lesson.objects.none()
        return Lesson.objects.filter(course_id=self.kwargs['course_pk'])

    def perform_create(self, serializer):
        course = get_object_or_404(Course, pk=self.kwargs['course_pk'])
        serializer.save(course=course)


@extend_schema_view(
    get=extend_schema(tags=['course'], summary='Детали урока'),
    put=extend_schema(tags=['course'], summary='Обновить урок'),
    patch=extend_schema(tags=['course'], summary='Частично обновить урок'),
    delete=extend_schema(tags=['course'], summary='Удалить урок'),
)
class LessonDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = LessonsSerializers
    queryset = Lesson.objects.none()

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Lesson.objects.none()
        return Lesson.objects.filter(course_id=self.kwargs['course_pk'])
