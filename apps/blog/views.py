from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from .models import Blog, BlogCategory
from .serializers import BlogCategorySerializer, BlogSerializer
from .pagination import BlogPagination


@extend_schema_view(
    list=extend_schema(tags=['blog'], summary='Список категорий блога'),
    retrieve=extend_schema(tags=['blog'], summary='Категория блога'),
    create=extend_schema(tags=['blog'], summary='Создать категорию'),
    update=extend_schema(tags=['blog'], summary='Обновить категорию'),
    partial_update=extend_schema(tags=['blog'], summary='Частично обновить категорию'),
    destroy=extend_schema(tags=['blog'], summary='Удалить категорию'),
)
class CategoryBlogViewSet(viewsets.ModelViewSet):
    queryset = BlogCategory.objects.all()
    serializer_class = BlogCategorySerializer


@extend_schema_view(
    list=extend_schema(tags=['blog'], summary='Список постов'),
    retrieve=extend_schema(tags=['blog'], summary='Пост'),
    create=extend_schema(tags=['blog'], summary='Создать пост'),
    update=extend_schema(tags=['blog'], summary='Обновить пост'),
    partial_update=extend_schema(tags=['blog'], summary='Частично обновить пост'),
    destroy=extend_schema(tags=['blog'], summary='Удалить пост'),
)
class BlogViewSet(viewsets.ModelViewSet):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    pagination_class = BlogPagination

    filterset_fields = ('category',)
    search_fields = ('title', 'content')
    ordering_fields = ('title',)
