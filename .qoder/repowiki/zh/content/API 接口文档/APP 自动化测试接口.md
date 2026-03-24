# APP 自动化测试接口

<cite>
**本文档引用的文件**
- [apps/app_automation/urls.py](file://apps/app_automation/urls.py)
- [apps/app_automation/views/device_views.py](file://apps/app_automation/views/device_views.py)
- [apps/app_automation/views/execution_views.py](file://apps/app_automation/views/execution_views.py)
- [apps/app_automation/views/component_views.py](file://apps/app_automation/views/component_views.py)
- [apps/app_automation/views/suite_views.py](file://apps/app_automation/views/suite_views.py)
- [apps/app_automation/managers/device_manager.py](file://apps/app_automation/managers/device_manager.py)
- [apps/app_automation/utils/airtest_base.py](file://apps/app_automation/utils/airtest_base.py)
- [apps/app_automation/runners/ui_flow_runner.py](file://apps/app_automation/runners/ui_flow_runner.py)
- [apps/app_automation/executors/test_executor.py](file://apps/app_automation/executors/test_executor.py)
- [apps/app_automation/models.py](file://apps/app_automation/models.py)
- [apps/app_automation/serializers.py](file://apps/app_automation/serializers.py)
- [apps/app_automation/tasks.py](file://apps/app_automation/tasks.py)
- [apps/app_automation/consumers.py](file://apps/app_automation/consumers.py)
- [apps/app_automation/constants.py](file://apps/app_automation/constants.py)
- [apps/app_automation/utils/image_helpers.py](file://apps/app_automation/utils/image_helpers.py)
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
本文件面向 TestHub 平台的 APP 自动化测试能力，提供设备管理、Airtest 集成、UI Flow 编排、测试执行、组件管理、设备监控、报告与截图等全链路 API 接口文档。文档以代码为依据，结合视图层、序列化器、模型与任务调度，系统性梳理接口的 HTTP 方法、URL 模式、请求参数、响应格式与调用示例，并给出最佳实践与故障排查建议。

## 项目结构
APP 自动化模块位于 apps/app_automation，采用 Django + Django REST Framework + Celery + Channels 的技术栈，核心目录与职责如下：
- urls.py：路由注册，基于 DefaultRouter 将各 ViewSet 暴露为 RESTful 接口
- views/*：各业务领域的视图层，包含设备、执行、组件、套件、元素等
- managers/device_manager.py：设备管理器，封装 ADB 命令与设备发现/连接/断开
- utils/airtest_base.py：Airtest 基础封装，提供设备连接、截图、应用启停等能力
- runners/ui_flow_runner.py：UI Flow 执行器，将 JSON 流程转换为 Airtest 动作
- executors/test_executor.py：测试执行器，封装 pytest + Allure 的执行与报告生成
- models/serializers：数据模型与序列化器，定义接口输入输出结构
- tasks.py：Celery 任务，异步执行测试、套件、设备锁释放与通知
- consumers.py：WebSocket 消费者，推送执行状态更新
- constants.py：状态枚举常量

```mermaid
graph TB
subgraph "APP自动化模块"
U["urls.py<br/>路由注册"]
V1["views/device_views.py<br/>设备管理"]
V2["views/execution_views.py<br/>执行管理"]
V3["views/component_views.py<br/>组件管理"]
V4["views/suite_views.py<br/>套件管理"]
M["managers/device_manager.py<br/>ADB设备管理"]
A["utils/airtest_base.py<br/>Airtest封装"]
R["runners/ui_flow_runner.py<br/>UI Flow执行器"]
E["executors/test_executor.py<br/>测试执行器"]
T["tasks.py<br/>Celery任务"]
C["consumers.py<br/>WebSocket消费者"]
S["serializers.py<br/>序列化器"]
MD["models.py<br/>数据模型"]
K["constants.py<br/>状态常量"]
H["utils/image_helpers.py<br/>图片URL工具"]
end
U --> V1
U --> V2
U --> V3
U --> V4
V1 --> M
V2 --> E
V2 --> T
V3 --> S
V4 --> T
V2 --> C
V1 --> S
V3 --> MD
V4 --> MD
V2 --> MD
V1 --> MD
R --> A
E --> MD
T --> MD
S --> MD
H --> S
```

图表来源
- [apps/app_automation/urls.py:1-46](file://apps/app_automation/urls.py#L1-L46)
- [apps/app_automation/views/device_views.py:34-286](file://apps/app_automation/views/device_views.py#L34-L286)
- [apps/app_automation/views/execution_views.py:24-165](file://apps/app_automation/views/execution_views.py#L24-L165)
- [apps/app_automation/views/component_views.py:25-306](file://apps/app_automation/views/component_views.py#L25-L306)
- [apps/app_automation/views/suite_views.py:24-233](file://apps/app_automation/views/suite_views.py#L24-L233)
- [apps/app_automation/managers/device_manager.py:9-231](file://apps/app_automation/managers/device_manager.py#L9-L231)
- [apps/app_automation/utils/airtest_base.py:21-348](file://apps/app_automation/utils/airtest_base.py#L21-L348)
- [apps/app_automation/runners/ui_flow_runner.py:44-800](file://apps/app_automation/runners/ui_flow_runner.py#L44-L800)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)
- [apps/app_automation/tasks.py:168-575](file://apps/app_automation/tasks.py#L168-L575)
- [apps/app_automation/consumers.py:8-33](file://apps/app_automation/consumers.py#L8-L33)
- [apps/app_automation/serializers.py:1-449](file://apps/app_automation/serializers.py#L1-L449)
- [apps/app_automation/models.py:1-835](file://apps/app_automation/models.py#L1-L835)
- [apps/app_automation/constants.py:1-40](file://apps/app_automation/constants.py#L1-L40)
- [apps/app_automation/utils/image_helpers.py:7-20](file://apps/app_automation/utils/image_helpers.py#L7-L20)

章节来源
- [apps/app_automation/urls.py:1-46](file://apps/app_automation/urls.py#L1-L46)

## 核心组件
- 设备管理：设备发现、连接/断开、锁定/解锁、截图
- Airtest 集成：设备连接、应用启停、截图、OCR 断言、模板识别
- UI Flow 编排：JSON 流程解析与执行、变量渲染、条件/循环/断言
- 测试执行：单用例/套件异步执行、进度推送、报告生成
- 组件管理：组件定义、自定义组件、组件包导入导出
- 套件管理：用例增删改、顺序执行、历史查询
- 通知与监控：WebSocket 推送、设备锁过期释放、定时任务通知

章节来源
- [apps/app_automation/views/device_views.py:34-286](file://apps/app_automation/views/device_views.py#L34-L286)
- [apps/app_automation/utils/airtest_base.py:21-348](file://apps/app_automation/utils/airtest_base.py#L21-L348)
- [apps/app_automation/runners/ui_flow_runner.py:44-800](file://apps/app_automation/runners/ui_flow_runner.py#L44-L800)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)
- [apps/app_automation/views/component_views.py:25-306](file://apps/app_automation/views/component_views.py#L25-L306)
- [apps/app_automation/views/suite_views.py:24-233](file://apps/app_automation/views/suite_views.py#L24-L233)
- [apps/app_automation/tasks.py:168-575](file://apps/app_automation/tasks.py#L168-L575)

## 架构总览
APP 自动化测试的端到端流程如下：
- 前端通过 REST API 管理设备、组件、套件与执行
- 执行请求由 Celery 任务异步处理，期间通过 WebSocket 推送进度
- 执行器调用 Airtest 与 UI Flow 执行器，结合 OCR 与模板识别完成操作
- Allure 生成测试报告，支持通过服务端接口访问

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "REST API"
participant CEL as "Celery任务"
participant EXE as "测试执行器"
participant AIR as "Airtest/UI Flow"
participant DB as "数据库"
participant WS as "WebSocket"
FE->>API : 提交执行请求
API->>CEL : 创建执行任务
CEL->>EXE : 调用执行器
EXE->>AIR : 连接设备/执行动作
AIR-->>EXE : 步骤结果/截图/日志
EXE-->>CEL : 汇总结果
CEL->>WS : 推送执行状态
WS-->>FE : 实时进度
CEL->>DB : 写入执行记录/报告路径
FE->>API : 查询报告
API-->>FE : 返回报告文件
```

图表来源
- [apps/app_automation/views/execution_views.py:24-165](file://apps/app_automation/views/execution_views.py#L24-L165)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)
- [apps/app_automation/tasks.py:168-575](file://apps/app_automation/tasks.py#L168-L575)
- [apps/app_automation/consumers.py:8-33](file://apps/app_automation/consumers.py#L8-L33)

## 详细组件分析

### 设备管理接口
- 基础路径：/api/app-automation/devices/
- 认证：需登录（IsAuthenticated）

1) 设备发现
- 方法：GET
- 路径：/api/app-automation/devices/discover/
- 请求参数：无
- 响应：设备列表（含 device_id、name、status、android_version、connection_type、ip_address、port 等）
- 行为：调用 DeviceManager.list_devices，自动创建/更新设备记录

2) 连接远程设备
- 方法：POST
- 路径：/api/app-automation/devices/connect/
- 请求体：ip_address（必填）、port（默认 5555）
- 响应：设备信息（在线）

3) 断开远程设备
- 方法：POST
- 路径：/api/app-automation/devices/{id}/disconnect/
- 请求体：无
- 响应：断开结果与设备状态更新

4) 锁定/解锁设备
- 方法：POST
- 路径：/api/app-automation/devices/{id}/lock/、/api/app-automation/devices/{id}/unlock/
- 请求体：无
- 响应：设备状态与锁定信息

5) 实时截图
- 方法：POST
- 路径：/api/app-automation/devices/{id}/screenshot/
- 请求体：无
- 响应：data URL 格式的 PNG 截图（包含文件名、时间戳、设备ID）

6) 设备列表/详情/搜索/过滤
- 方法：GET/PUT/PATCH/DELETE
- 路径：/api/app-automation/devices/{id}/
- 过滤字段：status、connection_type；搜索字段：device_id、name
- 响应：设备序列化数据

章节来源
- [apps/app_automation/views/device_views.py:34-286](file://apps/app_automation/views/device_views.py#L34-L286)
- [apps/app_automation/managers/device_manager.py:9-231](file://apps/app_automation/managers/device_manager.py#L9-L231)
- [apps/app_automation/serializers.py:77-88](file://apps/app_automation/serializers.py#L77-L88)
- [apps/app_automation/models.py:65-141](file://apps/app_automation/models.py#L65-L141)

### Airtest 集成接口
- 设备连接与环境设置
  - 方法：POST
  - 路径：/api/app-automation/devices/{id}/screenshot/（截图）
  - 也可通过 AirtestBase.setup_airtest 进行设备连接与超时配置
- 应用启停与状态检查
  - AirtestBase.open_app/package_name/retry_count/retry_interval
  - AirtestBase.close_app/package_name
  - AirtestBase.is_app_installed/package_name
  - AirtestBase.is_app_running/package_name
- 截图与日志
  - AirtestBase.screenshot/name 返回截图路径
  - 执行器会将日志写入 logs/app_automation/{username}/{date}.log

章节来源
- [apps/app_automation/utils/airtest_base.py:21-348](file://apps/app_automation/utils/airtest_base.py#L21-L348)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)

### UI Flow 编排接口
- 执行入口
  - 方法：POST
  - 路径：/api/app-automation/test-cases/{id}/run/（单用例执行）
  - 或通过套件执行：/api/app-automation/test-suites/{id}/run/
- UI Flow JSON 结构
  - 支持动作：click、touch、input、swipe、double_click、long_press、drag、swipe_to
  - 条件动作：image_exists_click、image_exists_click_chain
  - 工具类：set_variable、unset_variable、extract_output、screenshot、api_request
  - 控制流：wait/sleep、if、loop、sequence、try
  - 断言：assert、foreach_assert（text/number/regex/range/exists/image）
- 变量与渲染
  - 支持 {{var}} 与 ${var} 语法，按作用域 local/global/outputs 查找
- OCR 与模板识别
  - 断言支持 OCR 文本/数字识别，区域断言支持正则与范围
  - 模板识别支持 image/pos/region 三种选择器

```mermaid
flowchart TD
Start(["开始执行"]) --> LoadFlow["加载 UI Flow JSON"]
LoadFlow --> InitCtx["初始化上下文与变量"]
InitCtx --> StepLoop{"遍历步骤"}
StepLoop --> |是| Render["渲染变量"]
Render --> Dispatch["分发到动作处理器"]
Dispatch --> Action["执行动作/断言/控制流"]
Action --> NextStep["下一步骤"]
NextStep --> StepLoop
StepLoop --> |否| Done(["完成"])
```

图表来源
- [apps/app_automation/runners/ui_flow_runner.py:87-171](file://apps/app_automation/runners/ui_flow_runner.py#L87-L171)
- [apps/app_automation/runners/ui_flow_runner.py:240-402](file://apps/app_automation/runners/ui_flow_runner.py#L240-L402)
- [apps/app_automation/runners/ui_flow_runner.py:616-776](file://apps/app_automation/runners/ui_flow_runner.py#L616-L776)

章节来源
- [apps/app_automation/runners/ui_flow_runner.py:44-800](file://apps/app_automation/runners/ui_flow_runner.py#L44-L800)

### 测试执行接口
- 单用例执行
  - 方法：POST
  - 路径：/api/app-automation/executions/{id}/run/
  - 参数：device_id、package_name（可选）
  - 响应：任务ID、执行记录ID
- 套件执行
  - 方法：POST
  - 路径：/api/app-automation/test-suites/{id}/run/
  - 参数：device_id、package_name（可选）
  - 响应：套件ID、任务ID、用例执行ID列表
- 停止执行
  - 方法：POST
  - 路径：/api/app-automation/executions/{id}/stop/
  - 响应：停止结果
- WebSocket 实时状态
  - 连接：ws://host/ws/app-execution/{execution_id}/
  - 事件：execution_update（包含 status、progress、message、report_path、finished_at、result）
- 报告访问
  - 方法：GET
  - 路径：/api/app-automation/executions/{execution_id}/report/
  - 子资源：/api/app-automation/executions/{execution_id}/report/<path:file_path>

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "REST API"
participant CEL as "Celery任务"
participant EXE as "AppTestExecutor"
participant WS as "WebSocket"
FE->>API : POST /executions/{id}/run
API->>CEL : execute_app_test_task
CEL->>EXE : run_tests
EXE-->>CEL : 报告路径/结果
CEL->>WS : 推送进度/状态
WS-->>FE : 实时更新
FE->>API : GET /executions/{id}/report/*
API-->>FE : 返回报告文件
```

图表来源
- [apps/app_automation/views/execution_views.py:24-165](file://apps/app_automation/views/execution_views.py#L24-L165)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)
- [apps/app_automation/tasks.py:192-353](file://apps/app_automation/tasks.py#L192-L353)
- [apps/app_automation/consumers.py:8-33](file://apps/app_automation/consumers.py#L8-L33)

章节来源
- [apps/app_automation/views/execution_views.py:24-165](file://apps/app_automation/views/execution_views.py#L24-L165)
- [apps/app_automation/tasks.py:168-575](file://apps/app_automation/tasks.py#L168-L575)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)

### 组件管理接口
- 组件定义
  - 方法：GET/POST/PUT/PATCH/DELETE
  - 路径：/api/app-automation/components/
  - 查询参数：enabled（1/0/true/false）
  - 响应：组件列表/详情（name、type、category、description、schema、default_config、enabled、sort_order）
- 自定义组件
  - 方法：GET/POST/PUT/PATCH/DELETE
  - 路径：/api/app-automation/custom-components/
  - 查询参数：enabled（1/0/true/false）
  - 响应：自定义组件列表/详情（name、type、description、schema、default_config、steps、enabled、sort_order）
- 组件包导入/导出
  - 导入：POST /api/app-automation/component-packages/，支持 JSON/YAML，参数 overwrite（1/0）、file
  - 导出：GET /api/app-automation/component-packages/export/?export_format=yaml&include_disabled=0&name=&version=&author=&description=
  - 响应：安装结果（created/updated/skipped 数量）

章节来源
- [apps/app_automation/views/component_views.py:25-306](file://apps/app_automation/views/component_views.py#L25-L306)
- [apps/app_automation/serializers.py:199-228](file://apps/app_automation/serializers.py#L199-L228)
- [apps/app_automation/models.py:264-343](file://apps/app_automation/models.py#L264-L343)

### 套件管理接口
- 套件 CRUD
  - 方法：GET/POST/PUT/PATCH/DELETE
  - 路径：/api/app-automation/test-suites/{id}/
- 套件用例管理
  - 获取：GET /api/app-automation/test-suites/{id}/test_cases/
  - 添加：POST /api/app-automation/test-suites/{id}/add_test_case/（test_case_id、order）
  - 批量添加：POST /api/app-automation/test-suites/{id}/add_test_cases/（test_case_ids）
  - 移除：POST /api/app-automation/test-suites/{id}/remove_test_case/（test_case_id）
  - 更新顺序：POST /api/app-automation/test-suites/{id}/update_test_case_order/（test_case_orders）
- 套件执行
  - POST /api/app-automation/test-suites/{id}/run/（device_id、package_name）
  - 响应：套件ID、任务ID、执行ID列表、用例数量
- 套件历史
  - GET /api/app-automation/test-suites/{id}/executions/

章节来源
- [apps/app_automation/views/suite_views.py:24-233](file://apps/app_automation/views/suite_views.py#L24-L233)
- [apps/app_automation/serializers.py:252-320](file://apps/app_automation/serializers.py#L252-L320)
- [apps/app_automation/models.py:394-464](file://apps/app_automation/models.py#L394-L464)

### 设备监控接口
- 设备状态监控
  - GET /api/app-automation/devices/discover/（发现在线设备）
  - GET /api/app-automation/devices/{id}/（查看设备状态）
- 设备锁过期释放
  - Celery 任务：check_and_release_expired_devices（周期性扫描并解锁过期设备）
- WebSocket 健康检查
  - GET /api/app-automation/executions/ws_status/（检查 WebSocket 可用性）

章节来源
- [apps/app_automation/tasks.py:554-575](file://apps/app_automation/tasks.py#L554-L575)
- [apps/app_automation/views/execution_views.py:57-72](file://apps/app_automation/views/execution_views.py#L57-L72)

### 报告与截图接口
- Allure 报告访问
  - GET /api/app-automation/executions/{execution_id}/report/（默认 index.html）
  - GET /api/app-automation/executions/{execution_id}/report/<path:file_path>
- 截图
  - POST /api/app-automation/devices/{id}/screenshot/（返回 data URL PNG）
- 日志
  - 执行器将日志写入 logs/app_automation/{username}/{date}.log

章节来源
- [apps/app_automation/views/execution_views.py:118-165](file://apps/app_automation/views/execution_views.py#L118-L165)
- [apps/app_automation/executors/test_executor.py:178-201](file://apps/app_automation/executors/test_executor.py#L178-L201)

## 依赖分析
- 视图层依赖
  - 设备视图依赖 DeviceManager 与 AppDevice/AppTestConfig 模型
  - 执行视图依赖 AppTestExecution 模型与 Celery 任务
  - 组件视图依赖 AppComponent/AppCustomComponent/AppComponentPackage 模型
  - 套件视图依赖 AppTestSuite/AppTestSuiteCase/AppTestCase/AppDevice/AppTestExecution 模型
- 任务依赖
  - execute_app_test_task/execute_app_suite_task 依赖 AppTestExecutor 与 Airtest/UI Flow
  - send_execution_update 依赖 Channels
- 序列化器依赖
  - 对应模型字段与显示字段（如 created_by_name、status_display、pass_rate 等）

```mermaid
graph LR
DV["device_views.py"] --> DM["device_manager.py"]
DV --> MD["models.py(AppDevice)"]
EV["execution_views.py"] --> ME["models.py(AppTestExecution)"]
EV --> T["tasks.py"]
CV["component_views.py"] --> MC["models.py(Component)"]
SV["suite_views.py"] --> MS["models.py(TestSuite/TestSuiteCase)"]
T --> EXE["executors/test_executor.py"]
EXE --> AIR["utils/airtest_base.py"]
EXE --> RUN["runners/ui_flow_runner.py"]
T --> WS["consumers.py"]
```

图表来源
- [apps/app_automation/views/device_views.py:34-116](file://apps/app_automation/views/device_views.py#L34-L116)
- [apps/app_automation/managers/device_manager.py:9-231](file://apps/app_automation/managers/device_manager.py#L9-L231)
- [apps/app_automation/views/execution_views.py:24-165](file://apps/app_automation/views/execution_views.py#L24-L165)
- [apps/app_automation/views/component_views.py:25-306](file://apps/app_automation/views/component_views.py#L25-L306)
- [apps/app_automation/views/suite_views.py:24-233](file://apps/app_automation/views/suite_views.py#L24-L233)
- [apps/app_automation/executors/test_executor.py:19-389](file://apps/app_automation/executors/test_executor.py#L19-L389)
- [apps/app_automation/tasks.py:168-575](file://apps/app_automation/tasks.py#L168-L575)
- [apps/app_automation/consumers.py:8-33](file://apps/app_automation/consumers.py#L8-L33)

章节来源
- [apps/app_automation/serializers.py:1-449](file://apps/app_automation/serializers.py#L1-L449)
- [apps/app_automation/models.py:1-835](file://apps/app_automation/models.py#L1-L835)

## 性能考虑
- 设备连接与截图
  - 截图使用 adb screencap，建议限制并发截图频率，避免设备负载过高
  - 连接/断开设备使用 ADB 命令，注意超时与异常处理
- 执行器与报告
  - Allure 报告生成耗时较长，建议在后台任务完成后异步生成
  - 日志文件按天分目录存储，避免单文件过大
- UI Flow 执行
  - 断言与 OCR 识别会增加执行时间，建议合理设置超时与重试
  - 控制流（if/loop/try）应避免深层嵌套，减少执行复杂度

## 故障排查指南
- 设备连接失败
  - 检查 ADB 路径配置（AppTestConfig.adb_path）
  - 确认设备在线与连接类型（USB/远程模拟器/远程真机）
  - 查看日志：logs/app_automation/{username}/{date}.log
- 截图失败
  - 设备离线或超时，检查设备状态与网络
  - 截图命令返回空数据，确认设备权限与驱动
- 执行中断或卡住
  - 通过 /api/app-automation/executions/{id}/stop/ 停止任务
  - 检查 Celery worker 状态与队列
- WebSocket 不可用
  - 调用 /api/app-automation/executions/ws_status/ 检查 WebSocket 可用性
  - 确认 ASGI 服务器运行与通道层配置

章节来源
- [apps/app_automation/views/device_views.py:217-286](file://apps/app_automation/views/device_views.py#L217-L286)
- [apps/app_automation/views/execution_views.py:74-116](file://apps/app_automation/views/execution_views.py#L74-L116)
- [apps/app_automation/executors/test_executor.py:375-389](file://apps/app_automation/executors/test_executor.py#L375-L389)
- [apps/app_automation/tasks.py:554-575](file://apps/app_automation/tasks.py#L554-L575)

## 结论
TestHub 的 APP 自动化测试接口围绕设备管理、Airtest 集成、UI Flow 编排、测试执行与组件管理构建，配合 Celery 与 WebSocket 实现异步执行与实时反馈。通过统一的 REST API 与 Allure 报告体系，平台能够高效地组织与执行大规模 APP 自动化测试任务。

## 附录
- 状态常量参考
  - 设备状态：available/locked/online/offline
  - 执行状态：pending/running/completed/error/stopped
  - 执行结果：passed/failed/skipped
  - 元素类型：image/pos/region

章节来源
- [apps/app_automation/constants.py:1-40](file://apps/app_automation/constants.py#L1-L40)