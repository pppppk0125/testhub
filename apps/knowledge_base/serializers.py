"""
知识库序列化器
"""

from rest_framework import serializers
from .models import KnowledgeBase, KBRetrievalLog


class KnowledgeBaseSerializer(serializers.ModelSerializer):
    """知识库序列化器"""
    
    knowledge_type_display = serializers.CharField(source='get_knowledge_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = KnowledgeBase
        fields = [
            'id', 'name', 'knowledge_type', 'knowledge_type_display',
            'description', 'api_url', 'api_key', 'knowledge_id',
            'default_top_k', 'default_score_threshold', 'default_weight',
            'is_active', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']
        
    def to_representation(self, instance):
        """返回时对api_key进行掩码处理"""
        ret = super().to_representation(instance)
        if instance.api_key:
            # 掩码处理：保留前4位和后4位，中间用*代替
            key = instance.api_key
            if len(key) > 8:
                ret['api_key'] = f"{key[:4]}****{key[-4:]}"
            else:
                ret['api_key'] = "****"
        return ret


class KnowledgeBaseCreateUpdateSerializer(serializers.ModelSerializer):
    """知识库创建/更新序列化器"""
    
    # 使用 CharField 替换 URLField，允许 Docker 内部地址
    api_url = serializers.CharField(
        max_length=500,
        help_text='API URL，支持 http/https 以及 Docker 内部网络地址'
    )
    
    class Meta:
        model = KnowledgeBase
        fields = [
            'id', 'name', 'knowledge_type', 'description',
            'api_url', 'api_key', 'knowledge_id',
            'default_top_k', 'default_score_threshold', 'default_weight',
            'is_active'
        ]
    
    def validate_api_url(self, value):
        """自定义 URL 验证，允许 Docker 内部地址"""
        value = value.strip()
        
        # 检查是否以 http:// 或 https:// 开头
        if not (value.startswith('http://') or value.startswith('https://')):
            raise serializers.ValidationError('URL 必须以 http:// 或 https:// 开头')
        
        # 基本格式检查：必须有 host 部分
        if '://' not in value:
            raise serializers.ValidationError('URL 格式不正确')
        
        return value


class KnowledgeBaseTestSerializer(serializers.Serializer):
    """知识库连接测试序列化器"""
    query = serializers.CharField(default='test', help_text='测试查询文本')


class KnowledgeBaseRetrieveSerializer(serializers.Serializer):
    """知识库检索序列化器"""
    knowledge_base_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text='知识库ID列表'
    )
    query = serializers.CharField(help_text='检索查询文本')
    top_k = serializers.IntegerField(default=5, min_value=1, max_value=20, help_text='返回结果数量')
    score_threshold = serializers.FloatField(default=0.5, min_value=0.0, max_value=1.0, help_text='相似度阈值')


class KBRetrievalLogSerializer(serializers.ModelSerializer):
    """知识库检索日志序列化器"""
    
    knowledge_base_name = serializers.CharField(source='knowledge_base.name', read_only=True)
    
    class Meta:
        model = KBRetrievalLog
        fields = [
            'id', 'task', 'knowledge_base', 'knowledge_base_name',
            'query', 'result_count', 'latency_ms', 'created_at'
        ]
        read_only_fields = ['created_at']
