"""
知识库视图集
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import KnowledgeBase, KBRetrievalLog
from .serializers import (
    KnowledgeBaseSerializer,
    KnowledgeBaseCreateUpdateSerializer,
    KnowledgeBaseTestSerializer,
    KnowledgeBaseRetrieveSerializer,
    KBRetrievalLogSerializer
)
from .services import KnowledgeBaseService
from .adapters.dify import DifyKnowledgeAdapter


class KnowledgeBaseViewSet(viewsets.ModelViewSet):
    """知识库视图集"""
    queryset = KnowledgeBase.objects.all()
    serializer_class = KnowledgeBaseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['knowledge_type', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'updated_at', 'name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return KnowledgeBaseCreateUpdateSerializer
        return KnowledgeBaseSerializer
    
    def perform_create(self, serializer):
        """创建时自动设置创建者"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """测试知识库连接"""
        kb = self.get_object()
        
        serializer = KnowledgeBaseTestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            adapter = DifyKnowledgeAdapter(
                api_url=kb.api_url,
                api_key=kb.api_key,
                knowledge_id=kb.knowledge_id
            )
            
            result = adapter.test_connection()
            
            if result['success']:
                return Response({
                    'success': True,
                    'message': result['message'],
                    'sample_results': result.get('sample_results', 0)
                })
            else:
                return Response({
                    'success': False,
                    'message': result['message']
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({
                'success': False,
                'message': f'测试失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def retrieve_knowledge(self, request):
        """手动检索知识库"""
        serializer = KnowledgeBaseRetrieveSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        kb_ids = data['knowledge_base_ids']
        query = data['query']
        top_k = data.get('top_k', 5)
        score_threshold = data.get('score_threshold', 0.5)
        
        # 构建知识库配置
        kb_configs = []
        for kb_id in kb_ids:
            try:
                kb = KnowledgeBase.objects.get(id=kb_id, is_active=True)
                kb_configs.append({
                    'kb_id': kb_id,
                    'top_k': top_k,
                    'weight': kb.default_weight
                })
            except KnowledgeBase.DoesNotExist:
                return Response({
                    'error': f'知识库不存在或未启用: {kb_id}'
                }, status=status.HTTP_404_NOT_FOUND)
        
        # 执行检索
        service = KnowledgeBaseService()
        result = service.retrieve_multi_knowledge_bases(
            query=query,
            kb_configs=kb_configs
        )
        
        return Response({
            'query': query,
            'results': result['results'],
            'citations': result['citations'],
            'total': result['total'],
            'latency_ms': result['latency_ms']
        })


class KBRetrievalLogViewSet(viewsets.ReadOnlyModelViewSet):
    """知识库检索日志视图集（只读）"""
    queryset = KBRetrievalLog.objects.all()
    serializer_class = KBRetrievalLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['knowledge_base', 'task']
    ordering_fields = ['created_at', 'latency_ms']
    ordering = ['-created_at']
