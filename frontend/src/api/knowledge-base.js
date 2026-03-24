/**
 * 知识库管理 API
 */
import request from '@/utils/api'

// ==================== 知识库管理 ====================

// 获取知识库列表
export function getKnowledgeBases(params) {
  return request({
    url: '/knowledge-base/',
    method: 'get',
    params
  })
}

// 获取知识库详情
export function getKnowledgeBaseDetail(id) {
  return request({
    url: `/knowledge-base/${id}/`,
    method: 'get'
  })
}

// 创建知识库
export function createKnowledgeBase(data) {
  return request({
    url: '/knowledge-base/',
    method: 'post',
    data
  })
}

// 更新知识库
export function updateKnowledgeBase(id, data) {
  return request({
    url: `/knowledge-base/${id}/`,
    method: 'put',
    data
  })
}

// 删除知识库
export function deleteKnowledgeBase(id) {
  return request({
    url: `/knowledge-base/${id}/`,
    method: 'delete'
  })
}

// 测试知识库连接
export function testKnowledgeBaseConnection(id, data = {}) {
  return request({
    url: `/knowledge-base/${id}/test/`,
    method: 'post',
    data
  })
}

// ==================== 知识库检索 ====================

// 手动检索知识库
export function retrieveKnowledge(data) {
  return request({
    url: '/knowledge-base/retrieve_knowledge/',
    method: 'post',
    data
  })
}

// ==================== 检索日志 ====================

// 获取检索日志列表
export function getKBRetrievalLogs(params) {
  return request({
    url: '/kb-retrieval-logs/',
    method: 'get',
    params
  })
}
