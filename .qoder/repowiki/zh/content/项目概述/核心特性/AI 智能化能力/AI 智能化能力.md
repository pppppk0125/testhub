# AI 智能化能力

<cite>
**本文引用的文件**
- [apps/requirement_analysis/models.py](file://apps/requirement_analysis/models.py)
- [apps/requirement_analysis/services.py](file://apps/requirement_analysis/services.py)
- [apps/requirement_analysis/advanced_analyzer.py](file://apps/requirement_analysis/advanced_analyzer.py)
- [apps/requirement_analysis/views.py](file://apps/requirement_analysis/views.py)
- [apps/assistant/models.py](file://apps/assistant/models.py)
- [apps/assistant/views.py](file://apps/assistant/views.py)
- [apps/assistant/urls.py](file://apps/assistant/urls.py)
- [apps/assistant/serializers.py](file://apps/assistant/serializers.py)
- [apps/ui_automation/ai_agent.py](file://apps/ui_automation/ai_agent.py)
- [apps/ui_automation/ai_base.py](file://apps/ui_automation/ai_base.py)
- [apps/ui_automation/views_config.py](file://apps/ui_automation/views_config.py)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue](file://frontend/src/views/requirement-analysis/AIModelConfig.vue)
- [frontend/src/views/configuration/DifyConfig.vue](file://frontend/src/views/configuration/DifyConfig.vue)
- [frontend/src/locales/lang/zh-cn/api-testing.js](file://frontend/src/locales/lang/zh-cn/api-testing.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向 TestHub 平台的 AI 智能化能力，系统性梳理并解释平台五大 AI 核心功能：
- AI 需求分析：需求文档解析、业务需求提取、测试用例生成
- 智能测试用例生成：基于需求自动生成、多测试类型支持
- 智能助手：Dify AI 集成、多会话管理、聊天历史
- 多模型支持：DeepSeek、通义千问、硅基流动等模型集成
- AI 智能模式：Browser-use 框架、智能浏览器自动化、文本/视觉模式

文档涵盖技术实现原理、配置方法、使用场景、最佳实践、API 接口说明、模型配置参数与故障排除指南。

## 项目结构
围绕 AI 能力的关键目录与文件如下：
- 需求分析与用例生成：apps/requirement_analysis 下的 models、services、advanced_analyzer、views
- 智能助手：apps/assistant 下的 models、views、urls、serializers
- UI 自动化与智能模式：apps/ui_automation 下的 ai_agent、ai_base、views_config
- 前端配置与界面：frontend/src/views 下的 AIModelConfig.vue、DifyConfig.vue 以及国际化文案

```mermaid
graph TB
subgraph "需求分析与用例生成"
RA_Models["models.py<br/>需求/用例/任务/配置模型"]
RA_Services["services.py<br/>AI服务/文档处理/任务调度"]
RA_Advanced["advanced_analyzer.py<br/>高级需求分析器"]
RA_Views["views.py<br/>文档/分析/用例/任务视图"]
end
subgraph "智能助手"
AS_Models["models.py<br/>Dify配置/会话/消息"]
AS_Views["views.py<br/>会话/聊天视图"]
AS_URLs["urls.py<br/>路由"]
AS_Serializers["serializers.py<br/>序列化器"]
end
subgraph "UI自动化与智能模式"
UA_Agent["ai_agent.py<br/>浏览器代理工厂/入口"]
UA_Base["ai_base.py<br/>BaseBrowserAgent/执行引擎"]
UA_Config["views_config.py<br/>模型/配置校验"]
end
subgraph "前端"
FE_AIModel["AIModelConfig.vue<br/>AI模型配置界面"]
FE_Dify["DifyConfig.vue<br/>Dify配置界面"]
FE_I18N["api-testing.js<br/>国际化文案"]
end
RA_Views --> RA_Services
RA_Services --> RA_Advanced
RA_Views --> RA_Models
AS_Views --> AS_Models
UA_Agent --> UA_Base
UA_Config --> RA_Models
FE_AIModel --> RA_Models
FE_Dify --> AS_Models
FE_I18N --> FE_AIModel
FE_I18N --> FE_Dify
```

**图表来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/services.py:27-140](file://apps/requirement_analysis/services.py#L27-L140)
- [apps/requirement_analysis/advanced_analyzer.py:17-74](file://apps/requirement_analysis/advanced_analyzer.py#L17-L74)
- [apps/requirement_analysis/views.py:52-163](file://apps/requirement_analysis/views.py#L52-L163)
- [apps/assistant/models.py:6-92](file://apps/assistant/models.py#L6-L92)
- [apps/assistant/views.py:15-163](file://apps/assistant/views.py#L15-L163)
- [apps/assistant/urls.py:1-14](file://apps/assistant/urls.py#L1-L14)
- [apps/assistant/serializers.py:1-43](file://apps/assistant/serializers.py#L1-L43)
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [apps/ui_automation/views_config.py:384-421](file://apps/ui_automation/views_config.py#L384-L421)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:117-131](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L117-L131)
- [frontend/src/views/configuration/DifyConfig.vue:117-125](file://frontend/src/views/configuration/DifyConfig.vue#L117-L125)
- [frontend/src/locales/lang/zh-cn/api-testing.js:583-628](file://frontend/src/locales/lang/zh-cn/api-testing.js#L583-L628)

**章节来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/assistant/models.py:6-92](file://apps/assistant/models.py#L6-L92)
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:117-131](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L117-L131)
- [frontend/src/views/configuration/DifyConfig.vue:117-125](file://frontend/src/views/configuration/DifyConfig.vue#L117-L125)

## 核心组件
- 需求分析与用例生成
  - 模型层：RequirementDocument、RequirementAnalysis、BusinessRequirement、GeneratedTestCase、AnalysisTask、AIModelConfig、PromptConfig、GenerationConfig、TestCaseGenerationTask
  - 服务层：DocumentProcessor（文档文本提取）、AIService（需求分析/用例生成/评审）、AIModelService（OpenAI兼容API调用）
  - 视图层：RequirementDocumentViewSet、RequirementAnalysisViewSet、用例/任务相关视图
- 智能助手
  - 模型层：DifyConfig、AssistantSession、ChatMessage、AssistantMessage
  - 视图层：AssistantSessionViewSet、ChatViewSet
  - 路由与序列化：assistant/urls.py、assistant/serializers.py
- UI 自动化与智能模式
  - BrowserAgent 工厂与 BaseBrowserAgent 执行引擎
  - 模型配置校验与连通性测试
- 前端配置界面
  - AI 模型配置界面（AIModelConfig.vue）
  - Dify 配置界面（DifyConfig.vue）
  - 国际化文案（api-testing.js）

**章节来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/services.py:27-140](file://apps/requirement_analysis/services.py#L27-L140)
- [apps/assistant/models.py:6-92](file://apps/assistant/models.py#L6-L92)
- [apps/assistant/views.py:15-163](file://apps/assistant/views.py#L15-L163)
- [apps/assistant/urls.py:1-14](file://apps/assistant/urls.py#L1-L14)
- [apps/assistant/serializers.py:1-43](file://apps/assistant/serializers.py#L1-L43)
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [apps/ui_automation/views_config.py:384-421](file://apps/ui_automation/views_config.py#L384-L421)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:117-131](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L117-L131)
- [frontend/src/views/configuration/DifyConfig.vue:117-125](file://frontend/src/views/configuration/DifyConfig.vue#L117-L125)
- [frontend/src/locales/lang/zh-cn/api-testing.js:583-628](file://frontend/src/locales/lang/zh-cn/api-testing.js#L583-L628)

## 架构总览
平台通过“前端界面 + Django DRF 后端 + 第三方模型/助手服务”的分层架构实现 AI 能力：
- 前端负责配置与交互（AI 模型配置、Dify 配置、用例生成界面）
- 后端负责数据模型、业务编排、异步任务与对外 API
- 第三方服务包括：Dify（智能助手）、OpenAI 兼容模型（DeepSeek/Qwen/SiliconFlow 等）

```mermaid
graph TB
FE["前端界面<br/>AIModelConfig.vue / DifyConfig.vue"]
DRF["Django DRF 后端"]
RA["需求分析/用例生成<br/>models/services/views"]
AS["智能助手<br/>models/views/urls/serializers"]
UA["UI自动化/智能模式<br/>ai_agent/ai_base/views_config"]
TTS["第三方模型/助手服务<br/>Dify / OpenAI兼容API"]
FE --> DRF
DRF --> RA
DRF --> AS
DRF --> UA
RA --> TTS
AS --> TTS
UA --> TTS
```

**图表来源**
- [apps/requirement_analysis/views.py:52-163](file://apps/requirement_analysis/views.py#L52-L163)
- [apps/assistant/views.py:15-163](file://apps/assistant/views.py#L15-L163)
- [apps/assistant/urls.py:1-14](file://apps/assistant/urls.py#L1-L14)
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:117-131](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L117-L131)
- [frontend/src/views/configuration/DifyConfig.vue:117-125](file://frontend/src/views/configuration/DifyConfig.vue#L117-L125)

## 详细组件分析

### AI 需求分析与测试用例生成
- 技术实现要点
  - 文档解析：支持 PDF/DOCX/TXT/MD，统一提取文本
  - 高级需求分析：分阶段（预处理/提取/结构化/质量评估/风险分析）生成综合报告
  - 用例生成：基于提示词与模型配置，支持流式/完整输出；支持评审与改进
  - 任务编排：AnalysisTask、TestCaseGenerationTask 管理异步任务生命周期
- 关键模型与服务
  - AIModelConfig：模型类型（deepseek/qwen/siliconflow/zhipu/other）、角色（writer/reviewer/browser_use_text）、参数（max_tokens、temperature、top_p）
  - PromptConfig：用例编写/评审提示词
  - GenerationConfig：输出模式（流式/完整）、是否自动评审、评审超时
  - AIModelService：封装 OpenAI 兼容 API 调用，支持续写与超时控制
  - AIService：需求分析（含降级回退）、用例生成/评审
- 使用场景与最佳实践
  - 场景：需求文档上传 → 文本提取 → 高级分析 → 结构化需求 → 自动生成用例 → 评审改进 → 保存记录
  - 最佳实践：合理设置 max_tokens、temperature、top_p；开启自动评审；使用流式输出提升交互体验

```mermaid
classDiagram
class RequirementDocument {
+文档类型
+状态
+提取文本
}
class RequirementAnalysis {
+分析报告
+需求计数
+分析耗时
}
class BusinessRequirement {
+需求ID/名称/类型
+模块/级别/评审人
+描述/验收标准
}
class GeneratedTestCase {
+用例ID/标题/优先级
+前置条件/步骤/预期结果
+状态/生成AI/评审AI
}
class AIModelConfig {
+模型类型/角色
+API Key/Base URL
+max_tokens/temperature/top_p
}
class PromptConfig {
+提示词类型/内容
}
class GenerationConfig {
+输出模式/自动评审/评审超时
}
class AIModelService {
+call_openai_compatible_api()
+call_openai_compatible_api_stream()
+generate_test_cases()
+review_test_cases()
}
class AIService {
+analyze_requirements()
+generate_test_cases()
+review_test_cases()
}
RequirementDocument "1" --> "1" RequirementAnalysis
RequirementAnalysis "1" --> "*" BusinessRequirement
BusinessRequirement "1" --> "*" GeneratedTestCase
AIModelConfig <.. AIService : "配置使用"
PromptConfig <.. AIService : "提示词使用"
GenerationConfig <.. AIService : "行为配置"
AIService --> AIModelService : "调用"
```

**图表来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/models.py:199-325](file://apps/requirement_analysis/models.py#L199-L325)
- [apps/requirement_analysis/models.py:419-521](file://apps/requirement_analysis/models.py#L419-L521)
- [apps/requirement_analysis/services.py:91-140](file://apps/requirement_analysis/services.py#L91-L140)
- [apps/requirement_analysis/advanced_analyzer.py:17-74](file://apps/requirement_analysis/advanced_analyzer.py#L17-L74)

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "DRF接口"
participant SVC as "AIService"
participant CFG as "AIModelConfig/PromptConfig"
participant LLM as "OpenAI兼容API"
FE->>API : "提交需求文本/配置"
API->>SVC : "触发用例生成任务"
SVC->>CFG : "加载writer/reviewer配置"
SVC->>LLM : "调用生成接口(可流式)"
LLM-->>SVC : "返回用例内容"
SVC->>CFG : "加载评审提示词"
SVC->>LLM : "调用评审接口"
LLM-->>SVC : "返回评审反馈"
SVC-->>API : "保存用例/反馈"
API-->>FE : "返回生成结果"
```

**图表来源**
- [apps/requirement_analysis/views.py:52-163](file://apps/requirement_analysis/views.py#L52-L163)
- [apps/requirement_analysis/services.py:432-450](file://apps/requirement_analysis/services.py#L432-L450)
- [apps/requirement_analysis/models.py:419-521](file://apps/requirement_analysis/models.py#L419-L521)

**章节来源**
- [apps/requirement_analysis/models.py:14-120](file://apps/requirement_analysis/models.py#L14-L120)
- [apps/requirement_analysis/models.py:199-325](file://apps/requirement_analysis/models.py#L199-L325)
- [apps/requirement_analysis/models.py:419-521](file://apps/requirement_analysis/models.py#L419-L521)
- [apps/requirement_analysis/services.py:91-140](file://apps/requirement_analysis/services.py#L91-L140)
- [apps/requirement_analysis/services.py:234-450](file://apps/requirement_analysis/services.py#L234-L450)
- [apps/requirement_analysis/advanced_analyzer.py:17-74](file://apps/requirement_analysis/advanced_analyzer.py#L17-L74)
- [apps/requirement_analysis/views.py:52-163](file://apps/requirement_analysis/views.py#L52-L163)

### 智能助手（Dify 集成）
- 技术实现要点
  - DifyConfig：保存 API URL 与 API Key，支持启用/禁用
  - AssistantSession：用户会话，支持 conversation_id 连续性
  - ChatMessage：用户/助手消息持久化
  - ChatViewSet.send_message：转发消息至 Dify，保存会话与消息
- 使用场景与最佳实践
  - 场景：配置 Dify → 新建会话 → 发送消息 → 查看历史 → 继续对话
  - 最佳实践：启用活动配置；保持 conversation_id；超时与异常处理

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "ChatViewSet"
participant CFG as "DifyConfig"
participant MSG as "ChatMessage"
participant DIFY as "Dify API"
FE->>API : "send_message(session_id, message)"
API->>CFG : "获取活动配置"
API->>MSG : "保存用户消息"
API->>DIFY : "POST /chat-messages"
DIFY-->>API : "answer/conversation_id/message_id"
API->>MSG : "保存助手回复"
API-->>FE : "返回消息与会话ID"
```

**图表来源**
- [apps/assistant/views.py:50-163](file://apps/assistant/views.py#L50-L163)
- [apps/assistant/models.py:6-92](file://apps/assistant/models.py#L6-L92)

**章节来源**
- [apps/assistant/models.py:6-92](file://apps/assistant/models.py#L6-L92)
- [apps/assistant/views.py:50-163](file://apps/assistant/views.py#L50-L163)
- [apps/assistant/urls.py:1-14](file://apps/assistant/urls.py#L1-L14)
- [apps/assistant/serializers.py:1-43](file://apps/assistant/serializers.py#L1-L43)

### 多模型支持（DeepSeek、通义千问、硅基流动等）
- 技术实现要点
  - AIModelConfig 支持多种模型类型（deepseek/qwen/siliconflow/zhipu/other）
  - AIModelService 统一封装 OpenAI 兼容 API 调用，自动补全 /chat/completions 路径
  - views_config 提供连通性测试，自动推断 Base URL
- 配置参数
  - 配置名称、模型类型、角色、API Key、Base URL、模型名称、max_tokens、temperature、top_p、是否启用
- 使用场景与最佳实践
  - 场景：为不同角色（writer/reviewer/browser_use_text）配置不同模型；测试连通性
  - 最佳实践：为不同角色配置独立的活跃配置；合理设置温度与最大 Token

**章节来源**
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/requirement_analysis/models.py:419-521](file://apps/requirement_analysis/models.py#L419-L521)
- [apps/ui_automation/views_config.py:384-421](file://apps/ui_automation/views_config.py#L384-L421)
- [frontend/src/views/requirement-analysis/AIModelConfig.vue:117-131](file://frontend/src/views/requirement-analysis/AIModelConfig.vue#L117-L131)
- [frontend/src/locales/lang/zh-cn/api-testing.js:583-628](file://frontend/src/locales/lang/zh-cn/api-testing.js#L583-L628)

### AI 智能模式（Browser-use 框架、智能浏览器自动化）
- 技术实现要点
  - BaseBrowserAgent：封装 Agent/Controller/BrowserProfile，支持文本模式（use_vision=False）
  - 流程控制：llm_timeout、step_timeout、max_actions_per_step、max_retries/max_failures
  - GIF 录制：enable_gif 控制是否生成 GIF
  - get_agent_class：始终返回文本模式实现
- 使用场景与最佳实践
  - 场景：基于任务描述自动执行浏览器操作；支持分析/执行/全流程运行
  - 最佳实践：根据模型性能调整超时与重试；谨慎开启视觉模式

```mermaid
classDiagram
class BaseBrowserAgent {
+execution_mode
+enable_gif
+case_name
+run_task()
+analyze_task()
+run_full_process()
}
class BrowserAgent {
+继承BaseBrowserAgent
}
class AIModelConfig {
+model_type/role/api_key/base_url/model_name
}
BrowserAgent --|> BaseBrowserAgent
BaseBrowserAgent --> AIModelConfig : "加载配置"
```

**图表来源**
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)

**章节来源**
- [apps/ui_automation/ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)

## 依赖分析
- 组件耦合
  - AIService 依赖 AIModelConfig/PromptConfig/GenerationConfig/AIModelService
  - BaseBrowserAgent 依赖 AIModelConfig 读取模型配置
  - ChatViewSet 依赖 DifyConfig
- 外部依赖
  - Dify API（聊天消息）
  - OpenAI 兼容 API（DeepSeek/Qwen/SiliconFlow/Zhipu 等）
- 潜在风险
  - API 超时与网络异常处理
  - 多角色配置一致性（同一角色仅允许一个 is_active=True）

```mermaid
graph LR
AIService --> AIModelConfig
AIService --> PromptConfig
AIService --> GenerationConfig
AIService --> AIModelService
BaseBrowserAgent --> AIModelConfig
ChatViewSet --> DifyConfig
```

**图表来源**
- [apps/requirement_analysis/services.py:91-140](file://apps/requirement_analysis/services.py#L91-L140)
- [apps/requirement_analysis/models.py:199-237](file://apps/requirement_analysis/models.py#L199-L237)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [apps/assistant/views.py:50-163](file://apps/assistant/views.py#L50-L163)
- [apps/assistant/models.py:6-92](file://apps/assistant/models.py#L6-L92)

**章节来源**
- [apps/requirement_analysis/services.py:91-140](file://apps/requirement_analysis/services.py#L91-L140)
- [apps/ui_automation/ai_base.py:937-1722](file://apps/ui_automation/ai_base.py#L937-L1722)
- [apps/assistant/views.py:50-163](file://apps/assistant/views.py#L50-L163)

## 性能考虑
- 流式输出：AIModelService 支持流式 API，结合回调实时保存，降低等待时间
- 超时与重试：AIModelService 设置连接/读取/写入/池化超时；BaseBrowserAgent 设置 LLM/Step 超时与重试次数
- Token 与温度：合理设置 max_tokens、temperature、top_p，平衡质量与性能
- 并发与异步：需求分析与用例生成采用异步任务，避免阻塞主线程

[本节为通用指导，无需特定文件分析]

## 故障排除指南
- Dify 配置问题
  - 症状：发送消息时报“未配置 Dify API”
  - 处理：在配置中心启用并填写 API URL 与 API Key，点击“测试连接”
- 模型连通性问题
  - 症状：模型配置保存后无法连通
  - 处理：使用“测试连接”按钮验证；确认 Base URL 正确且包含 /chat/completions
- 用例生成失败
  - 症状：生成超时或返回错误
  - 处理：增大 max_tokens、调整 temperature；检查网络与模型配额
- 会话历史缺失
  - 症状：切换会话后历史为空
  - 处理：确认 conversation_id 是否正确传递与保存

**章节来源**
- [apps/assistant/views.py:50-163](file://apps/assistant/views.py#L50-L163)
- [apps/ui_automation/views_config.py:384-421](file://apps/ui_automation/views_config.py#L384-L421)
- [apps/requirement_analysis/models.py:419-521](file://apps/requirement_analysis/models.py#L419-L521)

## 结论
TestHub 平台通过完善的模型配置、提示词与任务编排体系，实现了从需求文档到测试用例的智能化生成；通过 Dify 集成与 Browser-use 框架，提供了多会话智能助手与智能浏览器自动化能力。建议在生产环境中：
- 为不同角色配置独立的活跃模型
- 启用自动评审与流式输出
- 合理设置超时与 Token 参数
- 定期测试连通性与监控异常

[本节为总结，无需特定文件分析]

## 附录
- API 接口概览（示意）
  - 需求分析：文档上传/分析/文本提取
  - 用例生成：任务创建/流式生成/评审/保存
  - 智能助手：会话创建/消息发送/历史查询
  - 模型配置：增删改查/测试连接
- 国际化与界面
  - 前端界面提供多语言支持，便于团队协作与国际化部署

[本节为概览，无需特定文件分析]