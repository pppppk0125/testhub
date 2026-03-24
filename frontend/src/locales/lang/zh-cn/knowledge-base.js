export default {
  // 知识库管理
  knowledgeBase: {
    title: '知识库关联',
    description: '选择知识库以提升测试用例生成质量',
    name: '知识库名称',
    type: '知识库类型',
    descriptionLabel: '描述',
    apiUrl: 'API URL',
    apiKey: 'API Key',
    knowledgeId: '知识库ID',
    defaultTopK: '默认TopK',
    defaultScoreThreshold: '默认相似度阈值',
    defaultWeight: '默认权重',
    isActive: '是否启用',
    weight: '权重',
    
    // 检索配置
    retrievalConfig: '检索策略配置',
    rerank: '启用RRF重排序',
    compress: '启用上下文压缩',
    maxTokens: '最大上下文Token数',
    
    // 引用展示
    showCitations: '在结果中显示引用来源',
    citations: '知识库引用',
    
    // 操作
    add: '添加知识库',
    edit: '编辑知识库',
    delete: '删除知识库',
    test: '测试连接',
    
    // 消息
    addSuccess: '知识库添加成功',
    updateSuccess: '知识库更新成功',
    deleteSuccess: '知识库删除成功',
    testSuccess: '连接测试成功',
    testFailed: '连接测试失败',
    
    // 验证
    nameRequired: '请输入知识库名称',
    apiUrlRequired: '请输入API URL',
    apiKeyRequired: '请输入API Key',
    knowledgeIdRequired: '请输入知识库ID',
    
    // 选择器
    selectorTitle: '关联知识库（可选）',
    selectorPlaceholder: '请选择知识库',
    noKnowledgeBase: '暂无可用的知识库',
    topK: '检索数量',
    topKHelp: '从该知识库检索的文档数量',
    weightHelp: '该知识库在结果融合中的权重',
    retrievalStrategy: '检索策略'
  }
}
