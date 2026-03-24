"""
Dify知识库适配器

Dify Knowledge API文档参考:
https://docs.dify.ai/guides/knowledge-base/retrieval-api
"""

import requests
from typing import List, Dict, Any
import logging
import json

logger = logging.getLogger(__name__)


def decode_unicode(text):
    """解码 Unicode 转义字符串"""
    if isinstance(text, str):
        # 处理双重编码的情况
        try:
            # 如果是 \uXXXX 格式，需要解码
            if '\\u' in text:
                return text.encode('utf-8').decode('unicode_escape')
        except Exception:
            pass
    return text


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
        
        Args:
            query: 检索查询文本
            top_k: 返回结果数量
            score_threshold: 相似度阈值
            
        Returns:
            检索结果列表
        """
        url = f"{self.api_url}/datasets/{self.knowledge_id}/retrieve"
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'query': query,
            'retrieval_mode': 'semantic',
            'search_method': 'semantic_search',
            'top_k': top_k,
            'score_threshold': score_threshold
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            # 确保正确编码
            response.encoding = 'utf-8'
            data = response.json()
            records = data.get('records', [])
            
            # 统一返回格式
            results = []
            for record in records:
                segment = record.get('segment', {})
                document = segment.get('document', {})
                
                # 解码可能存在的 Unicode 转义
                content = segment.get('content', '')
                document_name = document.get('name', 'Unknown')
                
                results.append({
                    'document_name': decode_unicode(document_name),
                    'content': decode_unicode(content),
                    'score': record.get('score', 0),
                    'metadata': segment.get('metadata', {})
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
