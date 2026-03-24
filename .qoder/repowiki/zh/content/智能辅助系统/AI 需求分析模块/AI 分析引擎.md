# AI 分析引擎

<cite>
**本文引用的文件**
- [apps/requirement_analysis/models.py](file://apps/requirement_analysis/models.py)
- [apps/requirement_analysis/services.py](file://apps/requirement_analysis/services.py)
- [apps/requirement_analysis/views.py](file://apps/requirement_analysis/views.py)
- [apps/requirement_analysis/ai_models.py](file://apps/requirement_analysis/ai_models.py)
- [apps/requirement_analysis/advanced_analyzer.py](file://apps/requirement_analysis/advanced_analyzer.py)
- [apps/requirement_analysis/urls.py](file://apps/requirement_analysis/urls.py)
- [apps/requirement_analysis/serializers.py](file://apps/requirement_analysis/serializers.py)
- [apps/requirement_analysis/tests.py](file://apps/requirement_analysis/tests.py)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue)
- [frontend/src/views/requirement-analysis/TaskDetail.vue](file://frontend/src/views/requirement-analysis/TaskDetail.vue)
- [frontend/src/api/requirement-analysis.js](file://frontend/src/api/requirement-analysis.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本技术文档围绕“AI 分析引擎”展开，聚焦于需求分析与多模态 AI 工作流的实现，涵盖自然语言处理、实体识别、关系抽取、业务需求提取、关键词识别、语义分析、需求分类等核心能力；同时详细说明多 AI 提供商集成方案、模型切换机制、性能优化策略，以及 AI 分析任务的管理机制（任务调度、进度跟踪、错误处理）。文档还提供 AnalysisTask 模型的详细说明与使用示例、最佳实践，帮助开发者理解并优化 AI 分析功能。

## 项目结构
AI 分析引擎位于 Django 应用 apps/requirement_analysis 下，前后端协同完成从需求文档/文本输入到测试用例生成与评审的全流程。前端通过 Vue 单页应用提供可视化界面与交互，后端通过 DRF 提供 REST 接口，核心逻辑由模型、服务、视图与 AI 模型服务共同实现。

```mermaid
graph TB
FE["前端 Vue 应用<br/>RequirementAnalysisView.vue / TaskDetail.vue"] --> API["后端 DRF 接口<br/>urls.py / views.py"]
API --> SVC["服务层<br/>services.py"]
SVC --> MODELS["模型层<br/>models.py / ai_models.py"]
SVC --> ADV["高级分析器<br/>advanced_analyzer.py"]
API --> SER["序列化器<br/>serializers.py"]
FE --> FETEST["前端 API 封装<br/>requirement-analysis.js"]
```

**图表来源**
- [apps/requirement_analysis/urls.py:1-40](file://apps/requirement_analysis/urls.py#L1-L40)
- [apps/requirement_analysis/views.py:1-120](file://apps/requirement_analysis/views.py#L1-L120)
- [apps/requirement_analysis/services.py:1-120](file://apps/requirement_analysis/services.py#L1-L120)
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)
- [apps/requirement_analysis/ai_models.py:18-136](file://apps/requirement_analysis/ai_models.py#L18-L136)
- [apps/requirement_analysis/advanced_analyzer.py:17-74](file://apps/requirement_analysis/advanced_analyzer.py#L17-L74)
- [apps/requirement_analysis/serializers.py:1-120](file://apps/requirement_analysis/serializers.py#L1-L120)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:1-120](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L1-L120)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:1-120](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L1-L120)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

**章节来源**
- [apps/requirement_analysis/urls.py:1-40](file://apps/requirement_analysis/urls.py#L1-L40)
- [apps/requirement_analysis/views.py:1-120](file://apps/requirement_analysis/views.py#L1-L120)
- [apps/requirement_analysis/services.py:1-120](file://apps/requirement_analysis/services.py#L1-L120)
- [apps/requirement_analysis/models.py:1-120](file://apps/requirement_analysis/models.py#L1-L120)
- [apps/requirement_analysis/ai_models.py:1-120](file://apps/requirement_analysis/ai_models.py#L1-L120)
- [apps/requirement_analysis/advanced_analyzer.py:1-120](file://apps/requirement_analysis/advanced_analyzer.py#L1-L120)
- [apps/requirement_analysis/serializers.py:1-120](file://apps/requirement_analysis/serializers.py#L1-L120)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:1-120](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L1-L120)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:1-120](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L1-L120)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

## 核心组件
- 需求文档与分析模型：RequirementDocument、RequirementAnalysis、BusinessRequirement、GeneratedTestCase
- 任务与配置模型：AnalysisTask、AIModelConfig、PromptConfig、GenerationConfig、TestCaseGenerationTask
- AI 模型服务：AIModelService（统一 OpenAI 兼容 API 调用、流式输出、续写控制）
- 高级分析器：AdvancedTestRequirementAnalyzer（章节识别、关键词提取、测试类型与场景识别、质量与风险评估）
- 服务层：DocumentProcessor（多格式文档文本提取）、AIService（AI 分析与用例生成/评审）、RequirementAnalysisService（任务编排）
- 视图层：REST 视图集与特殊端点（上传分析、文本分析）
- 前端：需求分析页面、任务详情页、API 封装

**章节来源**
- [apps/requirement_analysis/models.py:14-197](file://apps/requirement_analysis/models.py#L14-L197)
- [apps/requirement_analysis/ai_models.py:18-136](file://apps/requirement_analysis/ai_models.py#L18-L136)
- [apps/requirement_analysis/advanced_analyzer.py:17-74](file://apps/requirement_analysis/advanced_analyzer.py#L17-L74)
- [apps/requirement_analysis/services.py:27-140](file://apps/requirement_analysis/services.py#L27-L140)
- [apps/requirement_analysis/views.py:52-186](file://apps/requirement_analysis/views.py#L52-L186)

## 架构总览
AI 分析引擎采用“前端交互 + 后端服务 + AI 模型服务”的三层架构。前端负责配置检查、任务创建、流式进度展示与结果呈现；后端负责任务编排、文档处理、AI 调用与结果持久化；AI 模型服务抽象不同提供商的 API 差异，统一参数与错误处理。

```mermaid
graph TB
subgraph "前端"
RA["需求分析视图<br/>RequirementAnalysisView.vue"]
TD["任务详情视图<br/>TaskDetail.vue"]
APIF["前端 API 封装<br/>requirement-analysis.js"]
end
subgraph "后端"
URL["路由<br/>urls.py"]
V["视图集/端点<br/>views.py"]
S["服务层<br/>services.py"]
M["模型层<br/>models.py / ai_models.py"]
SE["序列化器<br/>serializers.py"]
end
subgraph "AI 服务"
AMS["AI 模型服务<br/>AIModelService"]
AAA["高级分析器<br/>AdvancedTestRequirementAnalyzer"]
end
RA --> APIF
TD --> APIF
APIF --> URL
URL --> V
V --> S
S --> M
S --> AMS
S --> AAA
```

**图表来源**
- [apps/requirement_analysis/urls.py:1-40](file://apps/requirement_analysis/urls.py#L1-L40)
- [apps/requirement_analysis/views.py:1-120](file://apps/requirement_analysis/views.py#L1-L120)
- [apps/requirement_analysis/services.py:1-120](file://apps/requirement_analysis/services.py#L1-L120)
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/advanced_analyzer.py:29-74](file://apps/requirement_analysis/advanced_analyzer.py#L29-L74)
- [apps/requirement_analysis/serializers.py:1-120](file://apps/requirement_analysis/serializers.py#L1-L120)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:1-120](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L1-L120)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:1-120](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L1-L120)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

## 详细组件分析

### AnalysisTask 模型与任务管理
AnalysisTask 是分析任务的核心模型，用于跟踪任务生命周期、状态、进度与结果。其关键字段包括任务 ID、任务类型、关联文档、状态、进度、结果 JSON、错误信息、开始/完成时间等。服务层通过 RequirementAnalysisService 创建任务并推进状态机，视图层提供进度查询端点。

```mermaid
classDiagram
class AnalysisTask {
+task_id
+task_type
+document
+status
+progress
+result
+error_message
+started_at
+completed_at
}
class RequirementAnalysisService {
+create_analysis_task(document, task_type)
+process_document_analysis(document)
+generate_test_cases_for_requirements(ids, level, priority, count)
+review_test_cases(ids, criteria)
}
class RequirementDocument
class RequirementAnalysis
class BusinessRequirement
class GeneratedTestCase
AnalysisTask --> RequirementDocument : "关联"
RequirementAnalysisService --> AnalysisTask : "创建/更新"
RequirementAnalysisService --> RequirementDocument : "读取/更新"
RequirementAnalysisService --> RequirementAnalysis : "创建"
RequirementAnalysisService --> BusinessRequirement : "创建"
RequirementAnalysisService --> GeneratedTestCase : "创建"
```

**图表来源**
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)
- [apps/requirement_analysis/services.py:339-430](file://apps/requirement_analysis/services.py#L339-L430)

**章节来源**
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)
- [apps/requirement_analysis/services.py:339-430](file://apps/requirement_analysis/services.py#L339-L430)
- [apps/requirement_analysis/views.py:550-572](file://apps/requirement_analysis/views.py#L550-L572)

### 多模态 AI 分析与模型集成
AI 模型服务统一调用不同提供商的 OpenAI 兼容 API，支持流式输出与自动续写，增强长文本生成稳定性。支持的模型类型包括 DeepSeek、通义千问、硅基流动等，通过 AIModelConfig 管理 API Key、Base URL、模型名、参数等。PromptConfig 提供不同角色（编写/评审）的提示词模板，GenerationConfig 控制默认输出模式与自动评审开关。

```mermaid
classDiagram
class AIModelService {
+call_openai_compatible_api(config, messages)
+call_deepseek_api(config, messages)
+call_qwen_api(config, messages)
+call_openai_compatible_api_stream(config, messages, callback)
+generate_test_cases(task)
+review_test_cases(task, test_cases)
}
class AIModelConfig {
+model_type
+role
+api_key
+base_url
+model_name
+max_tokens
+temperature
+top_p
+is_active
}
class PromptConfig {
+prompt_type
+content
+is_active
}
class GenerationConfig {
+default_output_mode
+enable_auto_review
+review_timeout
+is_active
}
class TestCaseGenerationTask {
+status
+output_mode
+writer_model_config
+reviewer_model_config
+writer_prompt_config
+reviewer_prompt_config
+generated_test_cases
+review_feedback
+final_test_cases
}
AIModelService --> AIModelConfig : "使用"
AIModelService --> PromptConfig : "使用"
TestCaseGenerationTask --> AIModelConfig : "引用"
TestCaseGenerationTask --> PromptConfig : "引用"
TestCaseGenerationTask --> GenerationConfig : "受控"
```

**图表来源**
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/models.py:199-324](file://apps/requirement_analysis/models.py#L199-L324)

**章节来源**
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/models.py:199-324](file://apps/requirement_analysis/models.py#L199-L324)

### 高级需求分析与自然语言处理
高级分析器 AdvancedTestRequirementAnalyzer 实现多阶段分析流程：文档预处理、需求提取与结构化、质量评估、风险分析与最终报告生成。其核心能力包括：
- 文档章节识别：基于正则识别功能需求、非功能需求、业务流程、用户角色、系统架构、接口定义等段落
- 关键词提取：识别业务关键词（用户、订单、支付、报表、权限等）
- 测试类型与场景识别：功能测试、界面测试、性能测试、安全测试、数据测试、兼容性测试
- 质量与风险评估：功能复杂度、数据复杂度、集成复杂度、高风险测试点识别
- 结构化需求生成：将分析结果转化为结构化需求列表，便于后续测试用例生成

```mermaid
flowchart TD
Start(["开始分析"]) --> Pre["文档预处理<br/>清理与规范化"]
Pre --> Sections["章节识别<br/>功能/非功能/流程/角色/架构/接口"]
Sections --> Keywords["关键词提取<br/>业务术语识别"]
Keywords --> Types["测试类型识别<br/>功能/界面/性能/安全/数据/兼容"]
Types --> Scenarios["测试场景识别<br/>登录/注册/订单/支付/数据/报表"]
Scenarios --> Quality["质量评估<br/>功能/数据/集成复杂度"]
Quality --> Risk["风险分析<br/>高风险测试点"]
Risk --> Struct["结构化需求生成<br/>需求列表"]
Struct --> Report["生成分析报告<br/>汇总输出"]
Report --> End(["结束"])
```

**图表来源**
- [apps/requirement_analysis/advanced_analyzer.py:29-74](file://apps/requirement_analysis/advanced_analyzer.py#L29-L74)
- [apps/requirement_analysis/advanced_analyzer.py:86-109](file://apps/requirement_analysis/advanced_analyzer.py#L86-L109)
- [apps/requirement_analysis/advanced_analyzer.py:154-171](file://apps/requirement_analysis/advanced_analyzer.py#L154-L171)
- [apps/requirement_analysis/advanced_analyzer.py:251-327](file://apps/requirement_analysis/advanced_analyzer.py#L251-L327)
- [apps/requirement_analysis/advanced_analyzer.py:328-347](file://apps/requirement_analysis/advanced_analyzer.py#L328-L347)
- [apps/requirement_analysis/advanced_analyzer.py:482-500](file://apps/requirement_analysis/advanced_analyzer.py#L482-L500)
- [apps/requirement_analysis/advanced_analyzer.py:674-743](file://apps/requirement_analysis/advanced_analyzer.py#L674-L743)

**章节来源**
- [apps/requirement_analysis/advanced_analyzer.py:29-74](file://apps/requirement_analysis/advanced_analyzer.py#L29-L74)
- [apps/requirement_analysis/advanced_analyzer.py:154-171](file://apps/requirement_analysis/advanced_analyzer.py#L154-L171)
- [apps/requirement_analysis/advanced_analyzer.py:251-327](file://apps/requirement_analysis/advanced_analyzer.py#L251-L327)
- [apps/requirement_analysis/advanced_analyzer.py:328-347](file://apps/requirement_analysis/advanced_analyzer.py#L328-L347)
- [apps/requirement_analysis/advanced_analyzer.py:482-500](file://apps/requirement_analysis/advanced_analyzer.py#L482-L500)
- [apps/requirement_analysis/advanced_analyzer.py:674-743](file://apps/requirement_analysis/advanced_analyzer.py#L674-L743)

### 文档处理与多模态输入
服务层提供 DocumentProcessor，支持 PDF、DOCX、TXT、MD 多格式文档的文本提取；同时提供 AIService 作为 AI 分析与用例生成/评审的入口，内部可降级至备用分析逻辑。视图层提供文档上传、文本分析、进度查询等端点。

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "后端接口"
participant SVC as "服务层"
participant DP as "文档处理器"
participant AMS as "AI 模型服务"
FE->>API : "上传/分析请求"
API->>SVC : "process_document_analysis()"
SVC->>DP : "extract_text(document)"
DP-->>SVC : "返回文本内容"
SVC->>AMS : "调用AI分析/生成/评审"
AMS-->>SVC : "返回结果"
SVC-->>API : "保存分析记录/用例"
API-->>FE : "返回任务/结果"
```

**图表来源**
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)
- [apps/requirement_analysis/services.py:356-430](file://apps/requirement_analysis/services.py#L356-L430)
- [apps/requirement_analysis/views.py:52-186](file://apps/requirement_analysis/views.py#L52-L186)
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)

**章节来源**
- [apps/requirement_analysis/services.py:27-89](file://apps/requirement_analysis/services.py#L27-L89)
- [apps/requirement_analysis/services.py:356-430](file://apps/requirement_analysis/services.py#L356-L430)
- [apps/requirement_analysis/views.py:52-186](file://apps/requirement_analysis/views.py#L52-L186)

### 前端工作流与交互
前端 RequirementAnalysisView.vue 负责配置检查、手动输入/文档上传、任务创建、流式进度监听（SSE）、实时内容展示与最终版用例展示；TaskDetail.vue 展示任务详情、批量操作、用例表格与导出。前端 API 封装提供配置、模型、提示词、生成配置的 CRUD 操作。

```mermaid
sequenceDiagram
participant U as "用户"
participant FE as "前端视图"
participant API as "后端 API"
participant S as "服务层"
participant M as "模型层"
U->>FE : "填写需求/上传文档"
FE->>API : "POST /testcase-generation/generate/"
API->>S : "创建任务/启动生成"
S->>M : "持久化任务/配置"
S-->>FE : "返回任务ID"
FE->>API : "SSE /stream_progress/"
API-->>FE : "流式进度/内容"
FE-->>U : "实时展示/最终版用例"
```

**图表来源**
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:722-800](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L722-L800)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:344-360](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L344-L360)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)

**章节来源**
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:722-800](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L722-L800)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:344-360](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L344-L360)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)

## 依赖分析
- 模块内聚：模型层、服务层、视图层职责清晰，AI 模型服务与高级分析器解耦
- 外部依赖：httpx（异步 HTTP 客户端）、PyPDF2/docx（文档解析）、Django REST Framework（接口）
- 耦合点：视图层依赖服务层；服务层依赖模型层与 AI 模型服务；前端依赖后端接口与序列化器

```mermaid
graph LR
VIEWS["views.py"] --> SERVICES["services.py"]
SERVICES --> MODELS["models.py / ai_models.py"]
SERVICES --> ADV["advanced_analyzer.py"]
VIEWS --> SERIALIZERS["serializers.py"]
FRONT["RequirementAnalysisView.vue / TaskDetail.vue"] --> APIJS["requirement-analysis.js"]
APIJS --> VIEWS
```

**图表来源**
- [apps/requirement_analysis/views.py:1-120](file://apps/requirement_analysis/views.py#L1-L120)
- [apps/requirement_analysis/services.py:1-120](file://apps/requirement_analysis/services.py#L1-L120)
- [apps/requirement_analysis/models.py:1-120](file://apps/requirement_analysis/models.py#L1-L120)
- [apps/requirement_analysis/ai_models.py:1-120](file://apps/requirement_analysis/ai_models.py#L1-L120)
- [apps/requirement_analysis/advanced_analyzer.py:1-120](file://apps/requirement_analysis/advanced_analyzer.py#L1-L120)
- [apps/requirement_analysis/serializers.py:1-120](file://apps/requirement_analysis/serializers.py#L1-L120)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:1-120](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L1-L120)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:1-120](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L1-L120)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

**章节来源**
- [apps/requirement_analysis/views.py:1-120](file://apps/requirement_analysis/views.py#L1-L120)
- [apps/requirement_analysis/services.py:1-120](file://apps/requirement_analysis/services.py#L1-L120)
- [apps/requirement_analysis/models.py:1-120](file://apps/requirement_analysis/models.py#L1-L120)
- [apps/requirement_analysis/ai_models.py:1-120](file://apps/requirement_analysis/ai_models.py#L1-L120)
- [apps/requirement_analysis/advanced_analyzer.py:1-120](file://apps/requirement_analysis/advanced_analyzer.py#L1-L120)
- [apps/requirement_analysis/serializers.py:1-120](file://apps/requirement_analysis/serializers.py#L1-L120)
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:1-120](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L1-L120)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:1-120](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L1-L120)
- [frontend/src/api/requirement-analysis.js:1-150](file://frontend/src/api/requirement-analysis.js#L1-L150)

## 性能考虑
- 异步与流式：使用 httpx.AsyncClient 与 SSE 流式输出，降低长文本生成的等待时间与内存占用
- 超时与续写：为不同阶段设置合理的超时参数，遇到长度截断自动续写，提升生成稳定性
- 文档解析：对 PDF/DOCX/TXT/MD 采用高效解析策略，避免大文件解析阻塞
- 任务状态机：通过 AnalysisTask 精细化推进状态与进度，减少重复计算
- 前端渲染：仅在必要时更新 DOM，避免频繁重绘

[本节为通用指导，无需特定文件引用]

## 故障排查指南
- AI 调用失败：检查 AIModelConfig 的 API Key、Base URL、模型名与参数；查看日志中的错误码与响应体
- 流式输出中断：确认 SSE 连接 URL 与跨域配置；检查网络与超时设置
- 任务状态异常：核对 AnalysisTask 的状态推进逻辑与错误信息字段
- 文档解析失败：确认文件格式与编码；检查 PyPDF2/docx 依赖安装
- 前端配置检查：通过 /config/check/ 端点确认模型/提示词/生成配置状态

**章节来源**
- [apps/requirement_analysis/ai_models.py:138-250](file://apps/requirement_analysis/ai_models.py#L138-L250)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)
- [apps/requirement_analysis/services.py:356-430](file://apps/requirement_analysis/services.py#L356-L430)
- [apps/requirement_analysis/tests.py:1-105](file://apps/requirement_analysis/tests.py#L1-L105)

## 结论
本 AI 分析引擎通过“高级分析器 + 多模态模型服务 + 任务管理 + 前后端协同”的架构，实现了从需求文档/文本输入到测试用例生成与评审的完整闭环。其优势在于：
- 结构化的任务状态管理与结果持久化
- 统一的 AI 模型服务与流式输出能力
- 高级 NLP 能力支撑高质量需求提取与测试覆盖分析
- 前端友好的可视化与交互体验

建议持续优化的方向包括：引入缓存与批处理、增强错误恢复与重试策略、扩展更多 AI 提供商与提示词模板、完善测试用例的结构化存储与检索。

[本节为总结，无需特定文件引用]

## 附录

### 使用示例与最佳实践
- 配置检查：首次使用前调用 /config/check/ 确认模型/提示词/生成配置齐全
- 任务创建：POST /testcase-generation/generate/ 创建任务，携带标题、需求文本、输出模式
- 流式进度：SSE 订阅 /testcase-generation/{task_id}/stream_progress/ 实时获取生成内容
- 最终用例：任务完成后在 TaskDetail 页面查看/导出/采纳用例
- 错误处理：关注 AnalysisTask 的 error_message 字段，结合日志定位问题

**章节来源**
- [frontend/src/views/requirement-analysis/RequirementAnalysisView.vue:722-800](file://frontend/src/views/requirement-analysis/RequirementAnalysisView.vue#L722-L800)
- [frontend/src/views/requirement-analysis/TaskDetail.vue:344-360](file://frontend/src/views/requirement-analysis/TaskDetail.vue#L344-L360)
- [apps/requirement_analysis/views.py:580-765](file://apps/requirement_analysis/views.py#L580-L765)
- [apps/requirement_analysis/models.py:162-197](file://apps/requirement_analysis/models.py#L162-L197)