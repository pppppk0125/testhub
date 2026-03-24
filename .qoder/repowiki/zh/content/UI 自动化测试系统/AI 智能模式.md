# AI 智能模式

<cite>
**本文档引用的文件**
- [ai_agent.py](file://apps/ui_automation/ai_agent.py)
- [ai_base.py](file://apps/ui_automation/ai_base.py)
- [test_executor.py](file://apps/ui_automation/test_executor.py)
- [playwright_engine.py](file://apps/ui_automation/playwright_engine.py)
- [selenium_engine.py](file://apps/ui_automation/selenium_engine.py)
- [views.py](file://apps/ui_automation/views.py)
- [models.py](file://apps/ui_automation/models.py)
- [views_config.py](file://apps/ui_automation/views_config.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向 UI 自动化测试系统的 AI 智能模式，系统性阐述基于 Browser-use 框架的 AI 集成方案，涵盖 AI Agent 的实现、AI Base 模块的基础设施、智能测试生成流程、模型配置与连接测试、以及执行优化策略。文档旨在帮助开发者与测试工程师快速理解并高效使用 AI 智能模式，实现从自然语言到可执行测试脚本的自动化生成与执行。

## 项目结构
UI 自动化模块围绕“AI 智能模式”形成以下关键子系统：
- AI Agent 与 AI Base：负责与 Browser-use 框架集成，规范化 LLM 输出，增强动作执行与稳定性。
- 测试执行引擎：提供 Playwright 与 Selenium 两种执行引擎，支持多浏览器与异步/同步执行。
- 视图与模型：提供 REST API 与数据模型支撑，包括测试用例、脚本、套件、执行记录等。
- 配置与环境：提供 AI 模型配置、连接测试、环境检测与驱动安装等实用功能。

```mermaid
graph TB
subgraph "AI 智能模式"
Agent["AI Agent<br/>ai_agent.py"]
Base["AI Base<br/>ai_base.py"]
end
subgraph "测试执行"
Exec["TestExecutor<br/>test_executor.py"]
PW["Playwright 引擎<br/>playwright_engine.py"]
SE["Selenium 引擎<br/>selenium_engine.py"]
end
subgraph "后端服务"
Views["视图层<br/>views.py"]
Models["模型层<br/>models.py"]
Cfg["配置视图<br/>views_config.py"]
end
Agent --> Base
Base --> PW
Base --> SE
Exec --> PW
Exec --> SE
Views --> Models
Cfg --> Models
```

图表来源
- [ai_agent.py:1-40](file://apps/ui_automation/ai_agent.py#L1-L40)
- [ai_base.py:1-200](file://apps/ui_automation/ai_base.py#L1-L200)
- [test_executor.py:1-120](file://apps/ui_automation/test_executor.py#L1-L120)
- [playwright_engine.py:1-120](file://apps/ui_automation/playwright_engine.py#L1-L120)
- [selenium_engine.py:1-120](file://apps/ui_automation/selenium_engine.py#L1-L120)
- [views.py:1-120](file://apps/ui_automation/views.py#L1-L120)
- [models.py:1-120](file://apps/ui_automation/models.py#L1-L120)
- [views_config.py:1-120](file://apps/ui_automation/views_config.py#L1-L120)

章节来源
- [ai_agent.py:1-40](file://apps/ui_automation/ai_agent.py#L1-L40)
- [ai_base.py:1-200](file://apps/ui_automation/ai_base.py#L1-L200)
- [test_executor.py:1-120](file://apps/ui_automation/test_executor.py#L1-L120)
- [playwright_engine.py:1-120](file://apps/ui_automation/playwright_engine.py#L1-L120)
- [selenium_engine.py:1-120](file://apps/ui_automation/selenium_engine.py#L1-L120)
- [views.py:1-120](file://apps/ui_automation/views.py#L1-L120)
- [models.py:1-120](file://apps/ui_automation/models.py#L1-L120)
- [views_config.py:1-120](file://apps/ui_automation/views_config.py#L1-L120)

## 核心组件
- AI Agent（文本模式）：封装 Browser-use 的 Agent，提供同步任务执行入口，支持 GIF 截图与用例名称标记。
- AI Base（Browser-use 集成）：对 Agent.get_model_output、TokenCost.register_llm、BrowserSession.connect、ToolRegistry.execute_action 等进行补丁与增强，提升稳定性与兼容性。
- 测试执行器：统一调度 Playwright/Selenium 引擎，支持预加载步骤数据、逐用例独立浏览器实例、失败截图与结果汇总。
- 执行引擎：Playwright 引擎（异步）与 Selenium 引擎（同步），内置下拉框、元素可见性、等待策略与断言逻辑。
- 配置与环境：AI 模型配置视图集，支持创建/更新/删除、连接测试、环境检测与驱动安装。

章节来源
- [ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)
- [ai_base.py:200-407](file://apps/ui_automation/ai_base.py#L200-L407)
- [test_executor.py:27-141](file://apps/ui_automation/test_executor.py#L27-L141)
- [playwright_engine.py:16-120](file://apps/ui_automation/playwright_engine.py#L16-L120)
- [selenium_engine.py:23-120](file://apps/ui_automation/selenium_engine.py#L23-L120)
- [views_config.py:201-530](file://apps/ui_automation/views_config.py#L201-L530)

## 架构总览
AI 智能模式通过 AI Agent 与 AI Base 与 Browser-use 框架深度集成，将自然语言任务转化为标准化的动作序列，再由测试执行器调度 Playwright/Selenium 引擎执行。整体流程如下：

```mermaid
sequenceDiagram
participant 用户 as "用户"
participant 视图 as "AI配置视图<br/>views_config.py"
participant Agent as "AI Agent<br/>ai_agent.py"
participant Base as "AI Base<br/>ai_base.py"
participant 引擎 as "执行引擎<br/>Playwright/Selenium"
participant 数据 as "模型/视图<br/>models.py/views.py"
用户->>视图 : 配置/测试 AI 模型
视图->>数据 : 保存/校验配置
用户->>Agent : 触发智能任务
Agent->>Base : 规范化 LLM 输出/动作
Base->>引擎 : 执行动作点击/输入/断言等
引擎-->>Base : 返回执行结果/截图
Base-->>Agent : 标准化动作序列
Agent-->>用户 : 返回执行进度/结果
引擎-->>数据 : 写入执行记录/截图
```

图表来源
- [views_config.py:201-530](file://apps/ui_automation/views_config.py#L201-L530)
- [ai_agent.py:25-40](file://apps/ui_automation/ai_agent.py#L25-L40)
- [ai_base.py:238-406](file://apps/ui_automation/ai_base.py#L238-L406)
- [playwright_engine.py:90-120](file://apps/ui_automation/playwright_engine.py#L90-L120)
- [selenium_engine.py:346-120](file://apps/ui_automation/selenium_engine.py#L346-L120)
- [models.py:463-531](file://apps/ui_automation/models.py#L463-L531)
- [views.py:765-800](file://apps/ui_automation/views.py#L765-L800)

## 详细组件分析

### AI Agent 实现
- 角色职责
  - 文本模式 Browser Agent：继承 BaseBrowserAgent，提供同步任务执行入口，支持 GIF 截图与用例名称标记。
  - 工厂函数：统一返回文本模式实现，保证一致性。
- 同步执行接口
  - run_ai_task_sync：执行单次任务。
  - analyze_task_sync：分析任务描述。
  - run_full_process_sync：完整流程执行（分析+步骤回调+停止信号）。

```mermaid
classDiagram
class BrowserAgent {
+enable_gif : bool
+case_name : str
+__init__(execution_mode, enable_gif, case_name)
}
class 工具函数 {
+get_agent_class(execution_mode)
+run_ai_task_sync(...)
+analyze_task_sync(...)
+run_full_process_sync(...)
}
BrowserAgent <|-- BaseBrowserAgent
```

图表来源
- [ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)

章节来源
- [ai_agent.py:7-40](file://apps/ui_automation/ai_agent.py#L7-L40)

### AI Base 模块（Browser-use 集成）
- 补丁与增强
  - Agent.get_model_output：增强 JSON 解析、移除思考标签、规范化动作参数、强制单任务边界、挂起状态结算。
  - TokenCost.register_llm：增强响应解析、兼容 Markdown/JSON 块、重试与降级。
  - BrowserSession.connect：增强 Windows CDP 连接与重试。
  - ToolRegistry.execute_action：参数规范化、强制别名映射、点击后延时以适配 UI 框架渲染。
  - ScreenshotWatchdog：优化超时与参数，减少卡顿。
- 动作规范化与安全
  - 参数键名归一化（element_index/id/tab/target 等）。
  - 终止动作优先策略，防止业务动作污染。
  - 挂起任务状态结算，避免跨步混入业务动作。

```mermaid
flowchart TD
Start(["进入 get_model_output"]) --> Parse["解析响应内容"]
Parse --> Clean["清理 <thinking> 标签与 Markdown"]
Clean --> Normalize["规范化动作参数键名"]
Normalize --> SingleTask{"强制单任务边界?"}
SingleTask --> |是| Trim["裁剪多余动作"]
SingleTask --> |否| Keep["保留动作序列"]
Trim --> Settle{"存在挂起任务状态?"}
Keep --> Settle
Settle --> |是| Enforce["强制结算挂起状态"]
Settle --> |否| Done["返回标准化动作"]
Enforce --> Done
```

图表来源
- [ai_base.py:238-406](file://apps/ui_automation/ai_base.py#L238-L406)
- [ai_base.py:57-92](file://apps/ui_automation/ai_base.py#L57-L92)
- [ai_base.py:150-185](file://apps/ui_automation/ai_base.py#L150-L185)

章节来源
- [ai_base.py:200-407](file://apps/ui_automation/ai_base.py#L200-L407)

### 智能测试生成与执行优化
- 自然语言到动作序列
  - 通过 AI Base 的输出规范化，将 LLM 的自由文本转化为标准化动作数组，确保后续执行器可直接消费。
- 页面元素识别与动作编排
  - 执行器根据步骤描述与元素定位策略，选择 Playwright/Selenium 动作（点击、输入、断言等），并处理下拉框、可见性、等待等细节。
- 断言自动生成
  - 基于步骤断言类型（文本包含/等于、元素可见、存在等）自动执行断言，失败时捕获截图并记录。
- 执行优化
  - 预加载步骤数据，避免在执行上下文中频繁访问 ORM。
  - 逐用例独立浏览器实例，降低状态干扰。
  - 失败截图与详细日志，便于回溯与定位。

```mermaid
sequenceDiagram
participant 执行器 as "TestExecutor"
participant 引擎 as "Playwright/Selenium"
participant 数据 as "模型/步骤数据"
执行器->>数据 : 预加载用例步骤
执行器->>引擎 : 启动浏览器实例
loop 步骤循环
执行器->>引擎 : 执行动作点击/输入/断言
引擎-->>执行器 : 返回结果/截图
alt 失败
执行器->>数据 : 写入失败截图与错误
end
end
执行器->>数据 : 汇总执行结果与统计
```

图表来源
- [test_executor.py:142-387](file://apps/ui_automation/test_executor.py#L142-L387)
- [playwright_engine.py:90-120](file://apps/ui_automation/playwright_engine.py#L90-L120)
- [selenium_engine.py:346-120](file://apps/ui_automation/selenium_engine.py#L346-L120)

章节来源
- [test_executor.py:142-387](file://apps/ui_automation/test_executor.py#L142-L387)
- [playwright_engine.py:90-120](file://apps/ui_automation/playwright_engine.py#L90-L120)
- [selenium_engine.py:346-120](file://apps/ui_automation/selenium_engine.py#L346-L120)

### 执行引擎（Playwright 与 Selenium）
- Playwright 引擎
  - 异步执行，支持标签页切换、元素定位（CSS/XPath/Text/Role 等）、下拉框选项处理、断言与截图。
  - 针对 Element Plus 等 UI 框架，提供可见性与事件链处理策略。
- Selenium 引擎
  - 同步执行，支持浏览器可用性检测、驱动安装建议、StaleElement 重试与 JavaScript 操作。
  - 针对下拉框与可见性问题，提供显式等待与滚动策略。

章节来源
- [playwright_engine.py:16-120](file://apps/ui_automation/playwright_engine.py#L16-L120)
- [selenium_engine.py:23-120](file://apps/ui_automation/selenium_engine.py#L23-L120)

### AI 模型配置与连接测试
- 配置管理
  - 支持创建、查询、更新、删除 AI 模型配置，自动互斥启用（仅一个生效）。
  - 字段包含：名称、模型类型、模型名、Base URL、API Key、是否启用。
- 连接测试
  - 提供“保存前预览测试”与“保存后测试”，调用 chat/completions 接口验证连通性与鉴权。
  - 超时控制：连接超时 60 秒，读取超时 900 秒。
- 环境检测与驱动安装
  - 检测系统浏览器与 Playwright 缓存，提供安装命令建议。
  - 支持一键安装指定浏览器驱动。

章节来源
- [views_config.py:201-530](file://apps/ui_automation/views_config.py#L201-L530)

## 依赖关系分析
- 组件耦合
  - AI Agent 依赖 AI Base 的补丁与增强，确保与 Browser-use 的稳定交互。
  - TestExecutor 与执行引擎解耦，可通过配置切换 Playwright/Selenium。
  - 视图层与模型层通过序列化器与过滤器解耦，便于扩展与维护。
- 外部依赖
  - Browser-use：Agent 输出规范化、Token 计费、会话连接。
  - Playwright/Selenium：真实浏览器驱动与页面自动化。
  - OpenAI 兼容 API：Chat Completions 接口用于连接测试。

```mermaid
graph LR
Agent["AI Agent"] --> Base["AI Base"]
Base --> BrowserUse["Browser-use"]
Base --> PW["Playwright"]
Base --> SE["Selenium"]
Exec["TestExecutor"] --> PW
Exec --> SE
Views["视图层"] --> Models["模型层"]
Cfg["配置视图"] --> Models
```

图表来源
- [ai_agent.py:1-20](file://apps/ui_automation/ai_agent.py#L1-L20)
- [ai_base.py:200-407](file://apps/ui_automation/ai_base.py#L200-L407)
- [test_executor.py:1-25](file://apps/ui_automation/test_executor.py#L1-L25)
- [views.py:1-48](file://apps/ui_automation/views.py#L1-L48)
- [views_config.py:198-206](file://apps/ui_automation/views_config.py#L198-L206)

章节来源
- [ai_agent.py:1-20](file://apps/ui_automation/ai_agent.py#L1-L20)
- [ai_base.py:200-407](file://apps/ui_automation/ai_base.py#L200-L407)
- [test_executor.py:1-25](file://apps/ui_automation/test_executor.py#L1-L25)
- [views.py:1-48](file://apps/ui_automation/views.py#L1-L48)
- [views_config.py:198-206](file://apps/ui_automation/views_config.py#L198-L206)

## 性能考量
- 输出规范化与重试
  - 对 LLM 输出进行 JSON 解析与 Markdown 清洗，失败时回退至原实现，减少异常传播。
  - TokenCost.register_llm 与 Agent.get_model_output 增加重试与降级策略，提升鲁棒性。
- 执行器优化
  - 预加载步骤数据，避免在执行上下文中频繁访问 ORM。
  - 逐用例独立浏览器实例，减少状态污染与并发竞争。
- 引擎优化
  - Playwright/Selenium 针对下拉框与可见性问题提供专用等待与事件链策略，减少重试与失败。
  - 截图与日志记录采用异步/延迟策略，避免阻塞主流程。

## 故障排查指南
- AI 模型连接失败
  - 使用“连接测试”接口验证 Base URL、API Key 与模型名是否正确。
  - 检查网络连通性与超时设置（连接 60 秒，读取 900 秒）。
- LLM 输出异常
  - 关注 AI Base 的输出规范化日志，确认是否触发回退逻辑。
  - 检查是否存在 <thinking> 标签或 Markdown 块影响解析。
- 执行失败与截图
  - 查看 TestExecution 的 error_message 与 screenshots 字段，结合 Playwright/Selenium 的失败截图定位问题。
- 浏览器驱动问题
  - 使用环境检测接口确认系统浏览器与 Playwright 缓存状态。
  - 通过“安装驱动”接口一键安装所需浏览器驱动。

章节来源
- [views_config.py:374-530](file://apps/ui_automation/views_config.py#L374-L530)
- [ai_base.py:238-406](file://apps/ui_automation/ai_base.py#L238-L406)
- [test_executor.py:126-141](file://apps/ui_automation/test_executor.py#L126-L141)
- [playwright_engine.py:708-741](file://apps/ui_automation/playwright_engine.py#L708-L741)
- [selenium_engine.py:765-800](file://apps/ui_automation/selenium_engine.py#L765-L800)

## 结论
AI 智能模式通过 AI Agent 与 AI Base 的深度集成，实现了从自然语言到可执行动作序列的稳定转化，并借助 Playwright/Selenium 引擎完成高质量的 UI 自动化执行。配合完善的配置管理、连接测试与环境检测，系统在易用性与可靠性方面达到良好平衡。建议在生产环境中启用互斥配置、合理设置超时与重试策略，并结合失败截图与日志进行持续优化。

## 附录
- 关键流程参考
  - AI 任务执行：[run_full_process_sync:33-40](file://apps/ui_automation/ai_agent.py#L33-L40)
  - LLM 输出规范化：[get_model_output 补丁:238-406](file://apps/ui_automation/ai_base.py#L238-L406)
  - 测试套件执行入口：[TestSuiteViewSet.run_suite:765-800](file://apps/ui_automation/views.py#L765-L800)
  - Playwright 步骤执行：[execute_step:90-120](file://apps/ui_automation/playwright_engine.py#L90-L120)
  - Selenium 步骤执行：[execute_step:346-120](file://apps/ui_automation/selenium_engine.py#L346-L120)
  - AI 模型配置与连接测试：[AIIntelligentModeConfigViewSet:201-530](file://apps/ui_automation/views_config.py#L201-L530)