---
stage: 编写文档
description: ✅探索上下文 → ✅澄清问题 → ✅方案设计 → ✅呈现方案 → **编写文档** → 审查循环 → 用户确认 → 实施计划
version: v1.0
date: 2026-03-23
---

# AI用例生成集成Dify知识库 - 规格设计文档

## 1. 项目背景与目标

### 1.1 现状分析
当前TestHub平台的AI用例生成功能支持两种输入方式：
- 上传需求文档（PDF/DOCX/TXT/MD）
- 手动填写需求描述

生成过程依赖配置的AI模型和提示词，**缺少知识库的配合**，导致：
- 生成的用例缺乏业务背景知识支撑
- 无法复用历史测试经验和规范
- 对复杂业务场景理解不够深入

### 1.2 项目目标
集成Dify知识库能力，实现：
1. **知识库管理**：支持配置多个Dify知识库
2. **智能检索**：生成用例时自动检索相关知识
3. **上下文增强**：将检索结果注入提示词，提升生成质量
4. **引用溯源**：可选展示知识库引用来源

---

## 2. 技术架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    AI用例生成页面 (现有功能 + 新增)                           │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │  需求输入                                                            │    │
│  │  ├── 文本描述输入框                                                  │    │
│  │  └── 文件上传（PDF/DOCX/TXT/MD）                                     │    │
│  │                                                                     │    │
│  │  AI配置（已有）                                                      │    │
│  │  ├── 用例编写模型配置                                                │    │
│  │  ├── 用例评审模型配置                                                │    │
│  │  ├── 编写提示词配置                                                  │    │
│  │  └── 评审提示词配置                                                  │    │
│  │                                                                     │    │
│  │  📚 知识库关联（新增）                                                │    │
│  │  ├── 知识库选择器（多选：产品需求库/测试规范库/历史用例库）              │    │
│  │  ├── 检索策略配置（TopK/相似度阈值）                                   │    │
│  │  └── ☐ 在结果中显示引用来源                                          │    │
│  │                                                                     │    │
│  │  [ 🚀 生成测试用例 ]                                                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API层 (Django DRF)                             │
│  ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐  │
│  │ KnowledgeBaseViewSet│  │ RetrievalViewSet    │  │ 增强的用例生成接口   │  │
│  │ (知识库CRUD)         │  │ (检索API)            │  │ (集成RAG Pipeline)  │  │
│  └─────────────────────┘  └─────────────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           服务层 (apps/knowledge_base)                       │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      KnowledgeBaseService                            │    │
│  │   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │    │
│  │   │ Multi-KB     │  │ RRF Reranker │  │ Context      │              │    │
│  │   │ Retriever    │──▶│ (重排序)      │──▶│ Compressor   │              │    │
│  │   └──────────────┘  └──────────────┘  └──────────────┘              │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      EnhancedPromptService                           │    │
│  │   assemble_prompt(writer_prompt, requirement, knowledge_context)     │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              数据层                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │  KnowledgeBase  │  │  KBRetrievalLog │  │TestCaseGeneration│              │
│  │  (知识库定义)    │  │  (检索日志)      │  │    Task (扩展)   │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 核心组件说明

| 组件 | 职责 | 位置 |
|------|------|------|
| KnowledgeBaseViewSet | 知识库的CRUD管理 | apps/knowledge_base/views.py |
| RetrievalViewSet | 提供知识库检索API | apps/knowledge_base/views.py |
| KnowledgeBaseService | 多知识库联合检索、RRF重排序、上下文压缩 | apps/knowledge_base/services.py |
| EnhancedPromptService | 组装增强后的提示词 | apps/knowledge_base/services.py |
| DifyKnowledgeAdapter | Dify知识库API适配器 | apps/knowledge_base/adapters/dify.py |

---

## 3. 数据模型设计

### 3.1 知识库模型 (KnowledgeBase)

```python
class KnowledgeBase(models.Model):
    """知识库定义模型"""
    
    KNOWLEDGE_TYPE_CHOICES = [
        ('dify', 'Dify Knowledge'),
        # 预留扩展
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
```

### 3.2 检索日志模型 (KBRetrievalLog)

```python
class KBRetrievalLog(models.Model):
    """知识库检索日志"""
    
    task = models.ForeignKey(
        'requirement_analysis.TestCaseGenerationTask',
        on_delete=models.CASCADE,
        related_name='retrieval_logs',
        verbose_name='关联任务'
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
```

### 3.3 扩展测试用例生成任务模型

```python
# 在 apps/requirement_analysis/models.py 的 TestCaseGenerationTask 中添加

class TestCaseGenerationTask(models.Model):
    # ... 原有字段保持不变 ...
    
    # ========== 新增知识库关联字段 ==========
    
    # 选择的知识库列表（支持多选，每个知识库可单独配置TopK和权重）
    selected_knowledge_bases = models.JSONField(
        default=list,
        verbose_name='选择的知识库',
        help_text='格式: [{"kb_id": 1, "top_k": 5, "weight": 1.0}, ...]'
    )
    
    # 检索策略配置
    retrieval_config = models.JSONField(
        default=dict,
        verbose_name='检索策略配置',
        help_text='{"strategy": "similarity", "rerank": true, "compress": true, "max_context_tokens": 2000}'
    )
    
    # 是否显示引用来源
    show_citations = models.BooleanField(
        default=False, 
        verbose_name='显示引用来源'
    )
    
    # 检索到的知识上下文（用于调试和追溯）
    knowledge_context = models.TextField(
        blank=True, 
        verbose_name='知识上下文'
    )
    
    # 引用列表（结构化存储，用于前端展示）
    citations = models.JSONField(
        default=list,
        verbose_name='引用列表',
        help_text='格式: [{"kb_name": "xxx", "document_name": "xxx", "score": 0.95, "content": "xxx"}, ...]'
    )
```

---

## 4. 接口设计

### 4.1 知识库管理接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/knowledge-base/` | GET | 获取知识库列表（支持分页、搜索） |
| `/api/knowledge-base/` | POST | 创建知识库 |
| `/api/knowledge-base/{id}/` | GET | 获取知识库详情 |
| `/api/knowledge-base/{id}/` | PUT | 更新知识库 |
| `/api/knowledge-base/{id}/` | DELETE | 删除知识库 |
| `/api/knowledge-base/{id}/test/` | POST | 测试知识库连接 |

**创建知识库请求体示例：**
```json
{
  "name": "产品需求知识库",
  "knowledge_type": "dify",
  "description": "存放产品需求文档和PRD",
  "api_url": "https://dify.example.com/v1",
  "api_key": "your-api-key",
  "knowledge_id": "knowledge-uuid",
  "default_top_k": 5,
  "default_score_threshold": 0.5,
  "default_weight": 1.0
}
```

### 4.2 知识库检索接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/knowledge-base/retrieve/` | POST | 手动检索知识库（用于测试） |

**请求体：**
```json
{
  "knowledge_base_ids": [1, 2],
  "query": "用户登录功能测试要点",
  "top_k": 5,
  "score_threshold": 0.5
}
```

**响应体：**
```json
{
  "results": [
    {
      "kb_id": 1,
      "kb_name": "产品需求知识库",
      "document_name": "登录模块PRD",
      "score": 0.95,
      "content": "登录功能需要支持手机号、邮箱、第三方账号..."
    }
  ],
  "total": 10,
  "latency_ms": 120
}
```

### 4.3 增强的用例生成接口

**现有接口扩展：** `POST /api/requirement-analysis/generate/`

**新增请求体字段：**
```json
{
  "title": "用户登录功能测试用例",
  "requirement_text": "用户可以通过手机号登录系统...",
  "document_id": null,
  
  "writer_model_config_id": 1,
  "reviewer_model_config_id": 2,
  "writer_prompt_config_id": 1,
  "reviewer_prompt_config_id": 2,
  
  "output_mode": "stream",
  
  // ========== 新增字段 ==========
  "knowledge_base_configs": [
    {
      "kb_id": 1,
      "top_k": 5,
      "weight": 1.0
    },
    {
      "kb_id": 2,
      "top_k": 3,
      "weight": 0.8
    }
  ],
  "retrieval_config": {
    "strategy": "similarity",
    "rerank": true,
    "compress": true,
    "max_context_tokens": 2000
  },
  "show_citations": true
}
```

**响应体扩展（show_citations=true时）：**
```json
{
  "task_id": "task-uuid",
  "status": "completed",
  "generated_test_cases": "...",
  
  // ========== 新增字段 ==========
  "citations": [
    {
      "kb_name": "产品需求知识库",
      "document_name": "登录模块PRD",
      "score": 0.95,
      "content": "登录功能需要支持..."
    },
    {
      "kb_name": "测试规范知识库",
      "document_name": "安全测试规范",
      "score": 0.88,
      "content": "登录功能需要测试SQL注入..."
    }
  ],
  "knowledge_context_summary": "从2个知识库检索到8条相关知识"
}
```

---

## 5. 核心服务实现

### 5.1 Dify知识库适配器

```python
# apps/knowledge_base/adapters/dify.py

import requests
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class DifyKnowledgeAdapter:
    """Dify知识库适配器"""
    
    def __init__(self, api_url: str, api_key: str, knowledge_id: str):
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        self.knowledge_id = knowledge_id
    
    def retrieve(
        self, 
        query: str, 
        top_k: int = 5,
        score_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        检索知识库
        
        Dify Knowledge API文档参考:
        https://docs.dify.ai/guides/knowledge-base/retrieval-api
        """
        url = f"{self.api_url}/datasets/{self.knowledge_id}/retrieve"
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'query': query,
            'retrieval_mode': 'semantic',  # 语义检索
            'search_method': 'semantic_search',
            'top_k': top_k,
            'score_threshold': score_threshold
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            records = data.get('records', [])
            
            # 统一返回格式
            results = []
            for record in records:
                results.append({
                    'document_name': record.get('segment', {}).get('document', {}).get('name', 'Unknown'),
                    'content': record.get('segment', {}).get('content', ''),
                    'score': record.get('score', 0),
                    'metadata': record.get('segment', {}).get('metadata', {})
                })
            
            return results
            
        except requests.exceptions.Timeout:
            logger.error(f"Dify知识库检索超时: {self.knowledge_id}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Dify知识库检索失败: {e}")
            raise
    
    def test_connection(self) -> Dict[str, Any]:
        """测试知识库连接"""
        try:
            # 使用一个简单的查询测试连接
            results = self.retrieve(query="test", top_k=1)
            return {
                'success': True,
                'message': '连接成功',
                'sample_results': len(results)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'连接失败: {str(e)}'
            }
```

### 5.2 知识库服务

```python
# apps/knowledge_base/services.py

import asyncio
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor
import logging

from .models import KnowledgeBase, KBRetrievalLog
from .adapters.dify import DifyKnowledgeAdapter

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """知识库服务 - 支持多知识库联合检索"""
    
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=5)
    
    def retrieve_multi_knowledge_bases(
        self,
        query: str,
        kb_configs: List[Dict[str, Any]],
        task_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        多知识库联合检索
        
        Args:
            query: 检索查询
            kb_configs: 知识库配置列表 [{"kb_id": 1, "top_k": 5, "weight": 1.0}, ...]
            task_id: 关联的生成任务ID（用于日志记录）
        
        Returns:
            {
                'results': [...],  # 合并后的检索结果
                'citations': [...], # 引用信息
                'total': 10,
                'latency_ms': 150
            }
        """
        import time
        start_time = time.time()
        
        all_results = []
        
        # 并行检索多个知识库
        for kb_config in kb_configs:
            kb_id = kb_config.get('kb_id')
            top_k = kb_config.get('top_k', 5)
            weight = kb_config.get('weight', 1.0)
            
            try:
                kb = KnowledgeBase.objects.get(id=kb_id, is_active=True)
                results = self._retrieve_single_kb(
                    kb, query, top_k, weight, task_id
                )
                all_results.extend(results)
            except KnowledgeBase.DoesNotExist:
                logger.warning(f"知识库不存在或未启用: {kb_id}")
                continue
            except Exception as e:
                logger.error(f"检索知识库失败 {kb_id}: {e}")
                continue
        
        # RRF重排序
        reranked_results = self._rrf_rerank(all_results)
        
        # 上下文压缩
        compressed_results = self._compress_context(reranked_results)
        
        latency_ms = int((time.time() - start_time) * 1000)
        
        return {
            'results': compressed_results,
            'citations': self._format_citations(compressed_results),
            'total': len(compressed_results),
            'latency_ms': latency_ms
        }
    
    def _retrieve_single_kb(
        self,
        kb: KnowledgeBase,
        query: str,
        top_k: int,
        weight: float,
        task_id: Optional[int]
    ) -> List[Dict[str, Any]]:
        """检索单个知识库"""
        
        adapter = DifyKnowledgeAdapter(
            api_url=kb.api_url,
            api_key=kb.api_key,
            knowledge_id=kb.knowledge_id
        )
        
        results = adapter.retrieve(
            query=query,
            top_k=top_k,
            score_threshold=kb.default_score_threshold
        )
        
        # 添加知识库元信息
        for result in results:
            result['kb_id'] = kb.id
            result['kb_name'] = kb.name
            result['weight'] = weight
        
        # 记录检索日志
        if task_id:
            KBRetrievalLog.objects.create(
                task_id=task_id,
                knowledge_base=kb,
                query=query,
                results=results,
                result_count=len(results),
                latency_ms=0  # 实际值在外层计算
            )
        
        return results
    
    def _rrf_rerank(
        self,
        results: List[Dict[str, Any]],
        k: int = 60
    ) -> List[Dict[str, Any]]:
        """
        RRF (Reciprocal Rank Fusion) 重排序
        
        公式: score = Σ (weight / (k + rank))
        """
        from collections import defaultdict
        
        # 按文档名称分组，计算融合分数
        doc_scores = defaultdict(float)
        doc_info = {}
        
        for result in results:
            doc_name = result.get('document_name', '')
            content = result.get('content', '')
            score = result.get('score', 0)
            weight = result.get('weight', 1.0)
            kb_name = result.get('kb_name', '')
            
            # 使用文档名+内容前50字符作为唯一键
            doc_key = f"{doc_name}:{content[:50]}"
            
            # 计算RRF分数
            rrf_score = weight / (k + score * 10)  # 简化版RRF
            doc_scores[doc_key] += rrf_score
            
            # 保存文档信息
            if doc_key not in doc_info:
                doc_info[doc_key] = {
                    'document_name': doc_name,
                    'content': content,
                    'kb_name': kb_name,
                    'sources': []
                }
            doc_info[doc_key]['sources'].append({
                'kb_name': kb_name,
                'score': score
            })
        
        # 按融合分数排序
        sorted_docs = sorted(
            doc_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # 组装最终结果
        reranked = []
        for doc_key, fused_score in sorted_docs:
            info = doc_info[doc_key]
            reranked.append({
                'document_name': info['document_name'],
                'content': info['content'],
                'kb_name': info['kb_name'],
                'fused_score': fused_score,
                'sources': info['sources']
            })
        
        return reranked
    
    def _compress_context(
        self,
        results: List[Dict[str, Any]],
        max_tokens: int = 2000
    ) -> List[Dict[str, Any]]:
        """
        上下文压缩 - 按token限制裁剪
        
        简单实现：按结果顺序累加，超过限制时停止
        后续可优化为基于重要性的智能压缩
        """
        compressed = []
        current_tokens = 0
        
        # 估算：1个汉字 ≈ 1.5 tokens，1个英文单词 ≈ 1 token
        for result in results:
            content = result.get('content', '')
            estimated_tokens = len(content) * 1.5
            
            if current_tokens + estimated_tokens > max_tokens:
                break
            
            compressed.append(result)
            current_tokens += estimated_tokens
        
        return compressed
    
    def _format_citations(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """格式化引用信息"""
        citations = []
        for result in results:
            citations.append({
                'kb_name': result.get('kb_name', ''),
                'document_name': result.get('document_name', ''),
                'score': round(result.get('fused_score', 0), 4),
                'content': result.get('content', '')[:200] + '...'  # 截断展示
            })
        return citations


class EnhancedPromptService:
    """增强提示词服务"""
    
    @staticmethod
    def assemble_prompt(
        writer_prompt: str,
        requirement_text: str,
        knowledge_context: str,
        citations: List[Dict[str, Any]],
        show_citations: bool = False
    ) -> str:
        """
        组装增强后的提示词
        
        Args:
            writer_prompt: 原有的writer提示词
            requirement_text: 需求文本
            knowledge_context: 知识上下文
            citations: 引用列表
            show_citations: 是否在结果中显示引用
        
        Returns:
            增强后的完整提示词
        """
        
        knowledge_section = f"""
【知识库参考信息】
以下是与当前需求相关的知识库内容，请结合这些信息生成测试用例：

{knowledge_context}

注意：
1. 请充分利用上述知识库中的信息来理解业务背景和测试要点
2. 知识库内容仅供参考，如与需求描述冲突，以需求描述为准
3. 生成的测试用例应覆盖知识库中提到的关键业务规则和约束
"""
        
        if show_citations:
            citation_section = "\n【引用来源】\n"
            for i, citation in enumerate(citations, 1):
                citation_section += f"[{i}] {citation['kb_name']} - {citation['document_name']}\n"
            knowledge_section += citation_section
        
        return f"""{writer_prompt}

{knowledge_section}

【需求描述】
{requirement_text}
"""
```

### 5.3 集成到用例生成流程

```python
# apps/requirement_analysis/services.py 中的修改

class AIModelService:
    """AI模型服务类 - 增强版"""
    
    @staticmethod
    async def generate_test_cases_enhanced(
        task: TestCaseGenerationTask,
        callback=None
    ) -> str:
        """
        增强版测试用例生成 - 集成知识库RAG
        """
        from apps.knowledge_base.services import KnowledgeBaseService, EnhancedPromptService
        
        writer_prompt = task.writer_prompt_config.content
        requirement_text = task.requirement_text
        
        # ========== 新增：知识库检索 ==========
        knowledge_context = ""
        citations = []
        
        if task.selected_knowledge_bases:
            kb_service = KnowledgeBaseService()
            retrieval_result = kb_service.retrieve_multi_knowledge_bases(
                query=requirement_text,
                kb_configs=task.selected_knowledge_bases,
                task_id=task.id
            )
            
            # 格式化知识上下文
            knowledge_parts = []
            for result in retrieval_result['results']:
                knowledge_parts.append(
                    f"【{result['kb_name']} - {result['document_name']}】\n{result['content']}"
                )
            knowledge_context = "\n\n".join(knowledge_parts)
            citations = retrieval_result['citations']
            
            # 保存到任务
            task.knowledge_context = knowledge_context
            task.citations = citations
            task.save(update_fields=['knowledge_context', 'citations'])
        
        # ========== 新增：组装增强提示词 ==========
        enhanced_prompt = EnhancedPromptService.assemble_prompt(
            writer_prompt=writer_prompt,
            requirement_text=requirement_text,
            knowledge_context=knowledge_context,
            citations=citations,
            show_citations=task.show_citations
        )
        
        # 构建消息
        messages = [
            {"role": "system", "content": enhanced_prompt},
            {"role": "user", "content": f"请根据以上信息生成测试用例。需求：{requirement_text[:500]}..."}
        ]
        
        # 调用AI模型（保持原有逻辑）
        if callback:
            # 流式输出
            generator = AIModelService.call_openai_compatible_api_stream(
                task.writer_model_config,
                messages,
                callback=callback
            )
            # ... 处理流式响应
        else:
            # 完整输出
            response = await AIModelService.call_openai_compatible_api(
                task.writer_model_config,
                messages
            )
            return response['choices'][0]['message']['content']
```

---

## 6. 前端设计

### 6.1 知识库选择组件

```vue
<!-- frontend/src/components/KnowledgeBaseSelector.vue -->
<template>
  <div class="knowledge-base-selector">
    <h4>📚 知识库关联（可选）</h4>
    
    <!-- 知识库选择 -->
    <el-checkbox-group v-model="selectedKBs">
      <el-checkbox 
        v-for="kb in knowledgeBases" 
        :key="kb.id" 
        :label="kb.id"
      >
        {{ kb.name }}
        <el-tooltip :content="kb.description">
          <i class="el-icon-question"></i>
        </el-tooltip>
      </el-checkbox>
    </el-checkbox-group>
    
    <!-- 选中知识库的配置 -->
    <div v-for="kbConfig in selectedKBConfigs" :key="kbConfig.kb_id" class="kb-config-item">
      <span>{{ getKBName(kbConfig.kb_id) }}</span>
      <el-input-number v-model="kbConfig.top_k" :min="1" :max="10" size="small" />
      <el-slider v-model="kbConfig.weight" :min="0.1" :max="2" :step="0.1" show-stops />
    </div>
    
    <!-- 检索策略配置 -->
    <el-form :model="retrievalConfig" label-width="120px">
      <el-form-item label="重排序">
        <el-switch v-model="retrievalConfig.rerank" />
      </el-form-item>
      <el-form-item label="上下文压缩">
        <el-switch v-model="retrievalConfig.compress" />
      </el-form-item>
      <el-form-item label="最大Token数">
        <el-input-number v-model="retrievalConfig.max_context_tokens" :min="500" :max="4000" :step="100" />
      </el-form-item>
    </el-form>
    
    <!-- 引用展示开关 -->
    <el-checkbox v-model="showCitations">
      在生成结果中显示引用来源
    </el-checkbox>
  </div>
</template>
```

### 6.2 引用展示组件

```vue
<!-- frontend/src/components/CitationPanel.vue -->
<template>
  <div v-if="citations && citations.length > 0" class="citation-panel">
    <h5>📖 知识库引用</h5>
    <el-collapse>
      <el-collapse-item 
        v-for="(citation, index) in citations" 
        :key="index"
        :title="`[${index + 1}] ${citation.kb_name} - ${citation.document_name}`"
      >
        <p class="citation-score">相关度: {{ (citation.score * 100).toFixed(1) }}%</p>
        <p class="citation-content">{{ citation.content }}</p>
      </el-collapse-item>
    </el-collapse>
  </div>
</template>
```

---

## 7. 实施计划

### 7.1 任务拆分

| 阶段 | 任务 | 预估工时 | 依赖 |
|------|------|----------|------|
| **Phase 1: 基础设施** | | **1.5天** | |
| | 创建knowledge_base应用 | 2h | - |
| | 实现数据模型(KnowledgeBase, KBRetrievalLog) | 3h | - |
| | 实现Dify适配器 | 3h | - |
| | 数据库迁移 | 1h | 模型完成 |
| | 单元测试 | 3h | - |
| **Phase 2: 核心服务** | | **1.5天** | |
| | 实现KnowledgeBaseService | 4h | 适配器完成 |
| | 实现RRF重排序 | 2h | - |
| | 实现上下文压缩 | 2h | - |
| | 实现EnhancedPromptService | 2h | - |
| | 集成到AIModelService | 2h | 服务完成 |
| | 单元测试 | 2h | - |
| **Phase 3: API层** | | **1天** | |
| | 实现KnowledgeBaseViewSet | 3h | - |
| | 实现RetrievalViewSet | 2h | - |
| | 扩展用例生成接口 | 2h | 核心服务完成 |
| | API测试 | 3h | - |
| **Phase 4: 前端** | | **1.5天** | |
| | 知识库管理页面 | 4h | - |
| | 知识库选择组件 | 3h | - |
| | 引用展示组件 | 2h | - |
| | 集成到用例生成页面 | 3h | - |
| **Phase 5: 集成测试** | | **0.5天** | |
| | 端到端测试 | 2h | 全部完成 |
| | Bug修复 | 2h | - |

**总计：约6天**

### 7.2 关键路径

```
数据模型 → Dify适配器 → KnowledgeBaseService → 集成到用例生成 → 前端集成
```

### 7.3 风险与应对

| 风险 | 影响 | 应对策略 |
|------|------|----------|
| Dify API变更 | 高 | 封装适配器层，隔离变化 |
| 检索延迟高 | 中 | 实现异步检索 + 缓存机制 |
| 知识库内容过多 | 中 | 上下文压缩 + 智能截断 |
| 多知识库结果冲突 | 低 | RRF重排序 + 权重配置 |

---

## 8. 验收标准

### 8.1 功能验收

- [ ] 可以创建、编辑、删除知识库配置
- [ ] 可以测试知识库连接
- [ ] 用例生成页面可以选择多个知识库
- [ ] 可以为每个知识库配置TopK和权重
- [ ] 生成用例时自动检索知识库并注入上下文
- [ ] 可以选择是否在结果中显示引用
- [ ] 引用展示包含知识库名称、文档名、相关度

### 8.2 性能验收

- [ ] 单知识库检索 < 500ms
- [ ] 多知识库并行检索 < 800ms
- [ ] 整体用例生成延迟增加 < 1s

### 8.3 质量验收

- [ ] 单元测试覆盖率 > 80%
- [ ] 集成测试通过
- [ ] 代码审查通过

---

## 请确认

| 确认项 | 状态 |
|--------|------|
| 技术架构设计 | ☐ |
| 数据模型设计 | ☐ |
| 接口设计 | ☐ |
| 核心服务实现方案 | ☐ |
| 前端设计方案 | ☐ |
| 实施计划（6天） | ☐ |

如无异议，我将进入**实施计划**阶段，生成可执行的 `plan.md`。