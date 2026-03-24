from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class KnowledgeBase(models.Model):
    """知识库定义模型"""
    
    KNOWLEDGE_TYPE_CHOICES = [
        ('dify', 'Dify Knowledge'),
        ('es', 'Elasticsearch'),
        ('weaviate', 'Weaviate'),
    ]
    
    name = models.CharField(max_length=100, verbose_name='知识库名称')
    knowledge_type = models.CharField(
        max_length=20, 
        choices=KNOWLEDGE_TYPE_CHOICES, 
        default='dify',
        verbose_name='知识库类型'
    )
    description = models.TextField(blank=True, verbose_name='描述')
    
    # Dify 特有配置
    api_url = models.URLField(verbose_name='API URL')
    api_key = models.CharField(max_length=500, verbose_name='API Key')
    knowledge_id = models.CharField(max_length=100, verbose_name='Dify知识库ID')
    
    # 检索默认配置
    default_top_k = models.IntegerField(default=5, verbose_name='默认TopK')
    default_score_threshold = models.FloatField(
        default=0.5, 
        verbose_name='默认相似度阈值',
        help_text='0-1之间的浮点数，低于此值的检索结果将被过滤'
    )
    
    # 权重配置（用于多知识库联合检索时的RRF计算）
    default_weight = models.FloatField(
        default=1.0, 
        verbose_name='默认权重',
        help_text='多知识库联合检索时的权重系数'
    )
    
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='创建者')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'knowledge_bases'
        verbose_name = '知识库'
        verbose_name_plural = '知识库'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_knowledge_type_display()})"


class KBRetrievalLog(models.Model):
    """知识库检索日志"""
    
    task = models.ForeignKey(
        'requirement_analysis.TestCaseGenerationTask',
        on_delete=models.CASCADE,
        related_name='retrieval_logs',
        verbose_name='关联任务',
        null=True,
        blank=True
    )
    knowledge_base = models.ForeignKey(
        KnowledgeBase,
        on_delete=models.CASCADE,
        verbose_name='知识库'
    )
    query = models.TextField(verbose_name='检索查询')
    results = models.JSONField(default=list, verbose_name='检索结果')
    result_count = models.IntegerField(default=0, verbose_name='结果数量')
    latency_ms = models.IntegerField(verbose_name='检索耗时(ms)')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'kb_retrieval_logs'
        verbose_name = '知识库检索日志'
        verbose_name_plural = '知识库检索日志'
        ordering = ['-created_at']
