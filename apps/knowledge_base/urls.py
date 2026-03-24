"""
知识库URL路由
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import KnowledgeBaseViewSet, KBRetrievalLogViewSet

router = DefaultRouter()
router.register(r'knowledge-base', KnowledgeBaseViewSet, basename='knowledge-base')
router.register(r'kb-retrieval-logs', KBRetrievalLogViewSet, basename='kb-retrieval-logs')

urlpatterns = [
    path('', include(router.urls)),
]
