"""
知识库服务 - 支持多知识库联合检索
"""

import time
from typing import List, Dict, Any, Optional
from collections import defaultdict
import logging

from .models import KnowledgeBase, KBRetrievalLog
from .adapters.dify import DifyKnowledgeAdapter

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """知识库服务 - 支持多知识库联合检索"""
    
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
        start_time = time.time()
        
        all_results = []
        
        # 串行检索多个知识库（Django ORM同步环境）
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
