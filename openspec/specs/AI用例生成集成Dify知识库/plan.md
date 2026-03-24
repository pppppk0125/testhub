# AI用例生成集成Dify知识库 - 实施计划

## 执行策略

**策略类型**: 分阶段执行（5个Phase，每个Phase独立可交付）

---

## Phase 1: 基础设施 (1.5天)

### 任务清单

| 序号 | 任务 | 文件路径 | 预估工时 |
|------|------|----------|----------|
| 1.1 | 创建knowledge_base应用 | `apps/knowledge_base/` | 2h |
| 1.2 | 实现KnowledgeBase模型 | `apps/knowledge_base/models.py` | 1.5h |
| 1.3 | 实现KBRetrievalLog模型 | `apps/knowledge_base/models.py` | 1h |
| 1.4 | 实现DifyKnowledgeAdapter | `apps/knowledge_base/adapters/dify.py` | 3h |
| 1.5 | 数据库迁移 | `apps/knowledge_base/migrations/` | 1h |
| 1.6 | 单元测试 | `apps/knowledge_base/tests/` | 3h |

### 验收标准
- [x] knowledge_base应用可正常启动
- [x] 数据库表创建成功
- [ ] Dify适配器单元测试通过

---

## Phase 2: 核心服务 (1.5天)

### 任务清单

| 序号 | 任务 | 文件路径 | 预估工时 |
|------|------|----------|----------|
| 2.1 | 实现KnowledgeBaseService | `apps/knowledge_base/services.py` | 4h |
| 2.2 | 实现RRF重排序算法 | `apps/knowledge_base/services.py` | 2h |
| 2.3 | 实现上下文压缩 | `apps/knowledge_base/services.py` | 2h |
| 2.4 | 实现EnhancedPromptService | `apps/knowledge_base/services.py` | 2h |
| 2.5 | 扩展TestCaseGenerationTask模型 | `apps/requirement_analysis/models.py` | 1h |
| 2.6 | 单元测试 | `apps/knowledge_base/tests/` | 2h |

### 验收标准
- [x] 多知识库联合检索功能正常
- [x] RRF重排序结果符合预期
- [x] 提示词组装正确

---

## Phase 3: API层 (1天)

### 任务清单

| 序号 | 任务 | 文件路径 | 预估工时 |
|------|------|----------|----------|
| 3.1 | 实现KnowledgeBaseViewSet | `apps/knowledge_base/views.py` | 3h |
| 3.2 | 实现RetrievalViewSet | `apps/knowledge_base/views.py` | 2h |
| 3.3 | 扩展用例生成接口 | `apps/requirement_analysis/views.py` | 2h |
| 3.4 | 配置URL路由 | `apps/knowledge_base/urls.py` | 1h |
| 3.5 | API测试 | Postman/HTTP文件 | 3h |

### 验收标准
- [x] 知识库CRUD接口正常
- [x] 检索接口返回正确格式
- [x] 用例生成接口支持知识库参数

---

## Phase 4: 前端 (1.5天)

### 任务清单

| 序号 | 任务 | 文件路径 | 预估工时 |
|------|------|----------|----------|
| 4.1 | 创建知识库API模块 | `frontend/src/api/knowledge-base.js` | 1h |
| 4.2 | 创建知识库管理页面 | `frontend/src/views/knowledge-base/` | 4h |
| 4.3 | 创建知识库选择组件 | `frontend/src/components/KnowledgeBaseSelector.vue` | 3h |
| 4.4 | 创建引用展示组件 | `frontend/src/components/CitationPanel.vue` | 2h |
| 4.5 | 集成到用例生成页面 | `frontend/src/views/requirement-analysis/` | 3h |
| 4.6 | 国际化配置 | `frontend/src/locales/` | 1h |

### 验收标准
- [x] 知识库管理页面功能完整
- [x] 用例生成页面可选择知识库
- [x] 引用展示正常

---

## Phase 5: 集成测试 (0.5天)

### 任务清单

| 序号 | 任务 | 说明 | 预估工时 |
|------|------|------|----------|
| 5.1 | 端到端测试 | 完整流程测试 | 2h |
| 5.2 | Bug修复 | 问题修复 | 2h |

### 验收标准
- [ ] 完整流程通过
- [ ] 所有已知Bug修复

---

## 依赖关系图

```
Phase 1: 基础设施
    │
    ├── 数据模型 ──┐
    │              │
    ├── Dify适配器 ├─▶ Phase 2: 核心服务
    │              │         │
    └── 迁移 ──────┘         ├── KnowledgeBaseService
                             ├── RRF/压缩算法
                             └── EnhancedPromptService
                                       │
                                       ▼
                            Phase 3: API层
                                       │
                                       ├── KnowledgeBaseViewSet
                                       ├── RetrievalViewSet
                                       └── 扩展用例生成接口
                                                   │
                                                   ▼
                                        Phase 4: 前端
                                                   │
                                                   ├── 知识库管理页面
                                                   ├── 选择组件
                                                   └── 引用展示组件
                                                               │
                                                               ▼
                                                    Phase 5: 集成测试
```

---

## 当前进度

✅ Phase 1: 基础设施 - 已完成
✅ Phase 2: 核心服务 - 已完成
✅ Phase 3: API层 - 已完成
✅ Phase 4: 前端 - 已完成（核心组件）
⬜ Phase 5: 集成测试 - 待进行

---

## 下一步

开始 **Phase 1.1: 创建knowledge_base应用**
