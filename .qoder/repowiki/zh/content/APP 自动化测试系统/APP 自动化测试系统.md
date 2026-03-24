# APP 自动化测试系统

<cite>
**本文档引用的文件**
- [models.py](file://apps/app_automation/models.py)
- [constants.py](file://apps/app_automation/constants.py)
- [device_manager.py](file://apps/app_automation/managers/device_manager.py)
- [airtest_base.py](file://apps/app_automation/utils/airtest_base.py)
- [ui_flow_runner.py](file://apps/app_automation/runners/ui_flow_runner.py)
- [test_executor.py](file://apps/app_automation/executors/test_executor.py)
- [device_views.py](file://apps/app_automation/views/device_views.py)
- [element_views.py](file://apps/app_automation/views/element_views.py)
- [test_case_views.py](file://apps/app_automation/views/test_case_views.py)
- [execution_views.py](file://apps/app_automation/views/execution_views.py)
- [tasks.py](file://apps/app_automation/tasks.py)
- [consumers.py](file://apps/app_automation/consumers.py)
- [routing.py](file://apps/app_automation/routing.py)
- [urls.py](file://apps/app_automation/urls.py)
- [test_app_flow.py](file://apps/app_automation/tests/test_app_flow.py)
- [app-automation.js](file://frontend/src/api/app-automation.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本系统是一个基于 Airtest 框架的 Android APP 自动化测试平台，提供设备管理、元素识别、UI Flow 编排、组件化组合、变量系统、测试执行引擎、进度追踪与报告生成功能。系统支持本地模拟器与远程设备，具备设备资源池管理、设备锁定机制、ADB 集成能力；通过 UI Flow JSON 定义复杂交互流程，支持 10+ Airtest 动作；提供全局/局部/输出作用域的变量系统与 {{variable}} 语法；采用 AppTestExecutor + UiFlowRunner + AirtestBase 的执行架构，并通过 Celery 异步任务与 WebSocket 实现实时进度推送。

## 项目结构
系统采用 Django + Django REST Framework + Channels + Vue 前端的分层架构：
- 后端核心模块位于 apps/app_automation，包含模型、视图、执行器、运行器、管理器、任务与路由
- 前端位于 frontend/src，通过 app-automation.js 统一调用后端 API
- 测试位于 apps/app_automation/tests，包含 UI Flow 执行测试

```mermaid
graph TB
subgraph "前端"
FE_API["前端API(app-automation.js)"]
FE_Page["Vue 页面"]
end
subgraph "后端"
DRF["Django REST Framework"]
Views["视图集(ViewSets)"]
Models["Django 模型"]
Tasks["Celery 任务(tasks.py)"]
WS["WebSocket 消费者(consumers.py)"]
end
subgraph "执行引擎"
Executor["AppTestExecutor"]
Runner["UiFlowRunner"]
Airtest["AirtestBase(Airtest)"]
DeviceMgr["DeviceManager(ADB)"]
end
FE_API --> DRF
DRF --> Views
Views --> Models
Views --> Tasks
Tasks --> Executor
Executor --> Runner
Runner --> Airtest
Views --> DeviceMgr
Tasks --> WS
WS --> FE_Page
```

图表来源
- [urls.py:1-46](file://apps/app_automation/urls.py#L1-L46)
- [routing.py:1-8](file://apps/app_automation/routing.py#L1-L8)
- [consumers.py:1-33](file://apps/app_automation/consumers.py#L1-L33)
- [tasks.py:1-575](file://apps/app_automation/tasks.py#L1-L575)
- [test_executor.py:1-389](file://apps/app_automation/executors/test_executor.py#L1-L389)
- [ui_flow_runner.py:1-800](file://apps/app_automation/runners/ui_flow_runner.py#L1-L800)
- [airtest_base.py:1-348](file://apps/app_automation/utils/airtest_base.py#L1-L348)
- [device_manager.py:1-231](file://apps/app_automation/managers/device_manager.py#L1-L231)

章节来源
- [urls.py:1-46](file://apps/app_automation/urls.py#L1-L46)
- [routing.py:1-8](file://apps/app_automation/routing.py#L1-L8)
- [consumers.py:1-33](file://apps/app_automation/consumers.py#L1-L33)

## 核心组件
- 设备管理：AppDevice 模型 + DeviceManager(ADB) + 视图集，支持本地模拟器、远程设备与真机，提供发现、连接、断开、锁定/解锁、截图等能力
- 元素管理：AppElement 模型 + 视图集，支持图片/坐标/区域三类元素，提供上传、分类、裁剪、预览、去重等能力
- 组件系统：AppComponent/AppCustomComponent/AppComponentPackage，支持基础组件定义、自定义组件组合、组件包导入导出
- UI Flow 执行：UiFlowRunner，解析 UI Flow JSON，支持 10+ Airtest 动作、断言、控制流、变量渲染
- 执行引擎：AppTestExecutor，封装 pytest + Allure 执行链路，生成报告并提供进度计算
- 任务与通知：Celery 任务异步执行，WebSocket 推送进度，支持定时任务与通知日志
- 前端 API：统一的 app-automation.js 接口，覆盖设备、元素、用例、执行、套件、组件、定时任务等

章节来源
- [models.py:65-141](file://apps/app_automation/models.py#L65-L141)
- [device_manager.py:1-231](file://apps/app_automation/managers/device_manager.py#L1-L231)
- [element_views.py:1-522](file://apps/app_automation/views/element_views.py#L1-L522)
- [ui_flow_runner.py:1-800](file://apps/app_automation/runners/ui_flow_runner.py#L1-L800)
- [test_executor.py:1-389](file://apps/app_automation/executors/test_executor.py#L1-L389)
- [tasks.py:1-575](file://apps/app_automation/tasks.py#L1-L575)
- [app-automation.js:1-700](file://frontend/src/api/app-automation.js#L1-L700)

## 架构总览
系统采用“视图层-模型层-执行层-设备层”的分层设计，配合 Celery 异步任务与 WebSocket 实时通信，形成完整的自动化测试闭环。

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "DRF 视图"
participant Task as "Celery 任务"
participant Exec as "AppTestExecutor"
participant Runner as "UiFlowRunner"
participant Air as "AirtestBase"
participant Dev as "DeviceManager(ADB)"
participant WS as "WebSocket"
FE->>API : 提交执行请求
API->>Task : 创建异步任务
Task->>Exec : run_tests()
Exec->>Runner : run(ui_flow, variables)
Runner->>Air : setup_airtest()/操作
Air->>Dev : ADB 命令
Task->>WS : 进度推送
Exec-->>Task : 生成报告
Task-->>FE : 返回执行结果
```

图表来源
- [test_case_views.py:50-105](file://apps/app_automation/views/test_case_views.py#L50-L105)
- [tasks.py:192-353](file://apps/app_automation/tasks.py#L192-L353)
- [test_executor.py:41-177](file://apps/app_automation/executors/test_executor.py#L41-L177)
- [ui_flow_runner.py:87-171](file://apps/app_automation/runners/ui_flow_runner.py#L87-L171)
- [airtest_base.py:57-115](file://apps/app_automation/utils/airtest_base.py#L57-L115)
- [device_manager.py:47-117](file://apps/app_automation/managers/device_manager.py#L47-L117)
- [consumers.py:28-33](file://apps/app_automation/consumers.py#L28-L33)

## 详细组件分析

### 设备管理设计与 ADB 集成
- 设备模型：AppDevice 支持状态枚举、连接类型、锁定机制、规格信息与多索引优化
- 设备管理器：DeviceManager 封装 ADB 命令，提供设备发现、连接/断开、信息获取、超时与异常处理
- 视图集：AppDeviceViewSet 提供 discover/lock/unlock/connect/disconnect/screenshot 等接口，支持远程设备断开与实时截图

```mermaid
classDiagram
class AppDevice {
+device_id
+name
+status
+connection_type
+ip_address
+port
+locked_by
+locked_at
+max_allocation_time
+lock(user)
+unlock()
+is_lock_expired()
}
class DeviceManager {
+adb_path
+list_devices()
+connect_device(ip,port)
+disconnect_device(device_id)
+get_device_info(device_id)
-_verify_adb()
}
AppDevice <.. DeviceManager : "使用ADB命令"
```

图表来源
- [models.py:65-141](file://apps/app_automation/models.py#L65-L141)
- [device_manager.py:9-231](file://apps/app_automation/managers/device_manager.py#L9-L231)

章节来源
- [models.py:65-141](file://apps/app_automation/models.py#L65-L141)
- [device_manager.py:1-231](file://apps/app_automation/managers/device_manager.py#L1-L231)
- [device_views.py:44-286](file://apps/app_automation/views/device_views.py#L44-L286)

### Airtest 基础框架与设备连接
- AirtestBase 提供设备连接超时控制、截图目录管理、应用启停、设备状态检查、重试策略等能力
- 通过 G.DEVICE 与 Airtest API 交互，确保连接稳定性与异常恢复

```mermaid
classDiagram
class AirtestBase {
+device_id
+is_connected
+setup_airtest(config)
+teardown_airtest()
+screenshot(name)
+open_app(package_name,retry)
+close_app(package_name)
+is_app_installed(package_name)
+is_app_running(package_name)
-_init_device_with_timeout(platform,uuid,timeout)
-_disconnect_device()
+is_device_connected()
}
```

图表来源
- [airtest_base.py:21-348](file://apps/app_automation/utils/airtest_base.py#L21-L348)

章节来源
- [airtest_base.py:1-348](file://apps/app_automation/utils/airtest_base.py#L1-L348)

### UI Flow 编排与动作执行
- UiFlowRunner 支持 UI Flow JSON 解析、变量系统、步骤级重试、Allure 截图附件、OCR 断言
- 动作覆盖：点击、输入、滑动、双击、长按、拖拽、图片存在点击、条件分支、循环、序列、异常捕获、断言等
- 选择器解析：element_id、图片、坐标、区域四类定位方式，支持多分辨率配置与阈值

```mermaid
flowchart TD
Start(["开始执行"]) --> Init["初始化上下文<br/>加载变量/运行时配置"]
Init --> Loop["遍历步骤列表"]
Loop --> Render["渲染变量 {{var}}/${var}"]
Render --> Dispatch{"动作类型"}
Dispatch --> |基础动作| DoAction["执行对应Airtest动作"]
Dispatch --> |自定义组件| Expand["展开子步骤并递归执行"]
Dispatch --> |控制流/断言| Control["条件/循环/断言处理"]
DoAction --> Next["下一步骤"]
Expand --> Next
Control --> Next
Next --> Loop
Loop --> |完成| Result["汇总结果/输出变量"]
Result --> End(["结束"])
```

图表来源
- [ui_flow_runner.py:87-171](file://apps/app_automation/runners/ui_flow_runner.py#L87-L171)
- [ui_flow_runner.py:240-403](file://apps/app_automation/runners/ui_flow_runner.py#L240-L403)
- [ui_flow_runner.py:442-502](file://apps/app_automation/runners/ui_flow_runner.py#L442-L502)

章节来源
- [ui_flow_runner.py:1-800](file://apps/app_automation/runners/ui_flow_runner.py#L1-L800)

### 组件化编排系统
- 基础组件：AppComponent 定义组件类型、类别、描述、Schema 与默认配置
- 自定义组件：AppCustomComponent 以步骤数组形式组合基础组件，支持参数注入与局部变量
- 组件包：AppComponentPackage 支持导入/导出，便于团队共享与版本管理
- 运行时：UiFlowRunner 加载启用的自定义组件定义，按需展开执行

```mermaid
classDiagram
class AppComponent {
+name
+type
+category
+schema
+default_config
+enabled
}
class AppCustomComponent {
+name
+type
+description
+schema
+default_config
+steps
+enabled
}
class AppComponentPackage {
+name
+version
+source
+manifest
}
class UiFlowRunner {
+_load_custom_component_defs()
+_execute_custom_component(step)
}
AppCustomComponent --> AppComponent : "组合"
UiFlowRunner --> AppCustomComponent : "运行时加载"
```

图表来源
- [models.py:264-308](file://apps/app_automation/models.py#L264-L308)
- [models.py:310-343](file://apps/app_automation/models.py#L310-L343)
- [ui_flow_runner.py:334-403](file://apps/app_automation/runners/ui_flow_runner.py#L334-L403)

章节来源
- [models.py:264-343](file://apps/app_automation/models.py#L264-L343)
- [ui_flow_runner.py:334-403](file://apps/app_automation/runners/ui_flow_runner.py#L334-L403)

### 变量管理系统
- 作用域：global/local/outputs 三层上下文，按优先级查找
- 语法：{{variable}} 与 ${variable} 两种占位符，支持字符串/字典/列表递归渲染
- 生命周期：随执行上下文初始化，支持 set/unset/extract 输出

```mermaid
flowchart TD
VStart["变量定义"] --> Load["加载变量到上下文"]
Load --> Render["渲染占位符 {{var}}/${var}"]
Render --> Scope{"按作用域查找"}
Scope --> |local| L["返回 local"]
Scope --> |global| G["返回 global"]
Scope --> |outputs| O["返回 outputs"]
L --> Done["执行动作"]
G --> Done
O --> Done
```

图表来源
- [ui_flow_runner.py:172-239](file://apps/app_automation/runners/ui_flow_runner.py#L172-L239)

章节来源
- [ui_flow_runner.py:172-239](file://apps/app_automation/runners/ui_flow_runner.py#L172-L239)

### 测试执行引擎与进度追踪
- AppTestExecutor：封装 pytest + Allure，生成结果与报告，提供进度计算与日志收集
- 任务调度：Celery 任务异步执行，设备锁定/释放，进度与结果通过 WebSocket 推送
- 前端对接：app-automation.js 统一 API，支持执行、停止、报告查看、WebSocket 状态检查

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "DRF 视图"
participant Celery as "Celery 任务"
participant Exec as "AppTestExecutor"
participant Allure as "Allure 报告"
participant WS as "WebSocket"
FE->>API : 执行用例
API->>Celery : execute_app_test_task
Celery->>Exec : run_tests()
Exec->>Allure : 生成结果/报告
Celery->>WS : 进度/状态推送
WS-->>FE : 实时更新
```

图表来源
- [test_case_views.py:50-105](file://apps/app_automation/views/test_case_views.py#L50-L105)
- [tasks.py:192-353](file://apps/app_automation/tasks.py#L192-L353)
- [test_executor.py:41-177](file://apps/app_automation/executors/test_executor.py#L41-L177)
- [execution_views.py:74-116](file://apps/app_automation/views/execution_views.py#L74-L116)
- [consumers.py:28-33](file://apps/app_automation/consumers.py#L28-L33)

章节来源
- [test_executor.py:1-389](file://apps/app_automation/executors/test_executor.py#L1-L389)
- [tasks.py:1-575](file://apps/app_automation/tasks.py#L1-L575)
- [execution_views.py:1-165](file://apps/app_automation/views/execution_views.py#L1-L165)
- [app-automation.js:350-413](file://frontend/src/api/app-automation.js#L350-L413)

### 元素识别与管理
- 元素类型：图片元素、坐标元素、区域元素，支持多分辨率配置与阈值
- 管理能力：上传/去重/分类/裁剪/预览/删除，支持标签搜索与名称模糊匹配
- OCR 断言：在区域断言基础上支持文本/数字/正则/范围断言

```mermaid
classDiagram
class AppElement {
+name
+element_type
+config
+resolution_configs
+tags
+increment_usage()
}
class AppElementViewSet {
+upload_image()
+image_categories()
+create_image_category()
+delete_image_category()
+preview()
+crop_image()
}
AppElement <.. AppElementViewSet : "CRUD与业务逻辑"
```

图表来源
- [models.py:143-262](file://apps/app_automation/models.py#L143-L262)
- [element_views.py:22-522](file://apps/app_automation/views/element_views.py#L22-L522)

章节来源
- [models.py:143-262](file://apps/app_automation/models.py#L143-L262)
- [element_views.py:1-522](file://apps/app_automation/views/element_views.py#L1-L522)

## 依赖关系分析
- 视图层依赖模型层与序列化器，部分视图调用 DeviceManager 与 AppTestExecutor
- 执行层依赖 Airtest 与 OCR 工具（可选），通过 Allure 生成报告
- 任务层依赖 WebSocket Channel Layer 实现实时推送
- 前端通过统一 API 与后端交互，支持设备截图、用例执行、报告查看与 WebSocket 状态检查

```mermaid
graph LR
Views["视图集"] --> Models["模型"]
Views --> DeviceMgr["DeviceManager"]
Tasks["Celery 任务"] --> Executor["AppTestExecutor"]
Executor --> Runner["UiFlowRunner"]
Runner --> Airtest["AirtestBase"]
Tasks --> WS["WebSocket"]
FE["前端API"] --> Views
FE --> Tasks
```

图表来源
- [urls.py:1-46](file://apps/app_automation/urls.py#L1-L46)
- [routing.py:1-8](file://apps/app_automation/routing.py#L1-L8)
- [tasks.py:1-575](file://apps/app_automation/tasks.py#L1-L575)
- [test_executor.py:1-389](file://apps/app_automation/executors/test_executor.py#L1-L389)
- [ui_flow_runner.py:1-800](file://apps/app_automation/runners/ui_flow_runner.py#L1-L800)
- [airtest_base.py:1-348](file://apps/app_automation/utils/airtest_base.py#L1-L348)
- [device_manager.py:1-231](file://apps/app_automation/managers/device_manager.py#L1-L231)
- [app-automation.js:1-700](file://frontend/src/api/app-automation.js#L1-L700)

章节来源
- [urls.py:1-46](file://apps/app_automation/urls.py#L1-L46)
- [routing.py:1-8](file://apps/app_automation/routing.py#L1-L8)
- [app-automation.js:1-700](file://frontend/src/api/app-automation.js#L1-L700)

## 性能考虑
- 设备连接超时与重试：AirtestBase 与 DeviceManager 均提供超时与重试机制，避免阻塞
- 截图与报告：截图目录按用户分组，Allure 结果与报告目录分离，减少 IO 冲突
- 进度估算：AppTestExecutor 以文件数粗略估算进度，UiFlowRunner 步骤完成后按比例推进
- OCR 断言：OCR 工具按需加载，失败时提供明确错误提示，避免不必要的开销

## 故障排查指南
- ADB 连接失败：检查 adb_path 配置、设备状态、网络连通性；使用 discover/connect 接口验证
- 设备锁定冲突：确认设备状态与锁定用户，避免跨用户释放；检查过期锁定释放任务
- 截图失败：检查设备在线状态与权限，确认 ADB screencap 命令可用
- OCR 断言报错：确认已安装 OCR 依赖，检查区域坐标与阈值配置
- WebSocket 不可用：检查 ASGI 服务器与 Channel Layer 配置，使用 ws_status 接口验证

章节来源
- [device_views.py:175-286](file://apps/app_automation/views/device_views.py#L175-L286)
- [tasks.py:554-575](file://apps/app_automation/tasks.py#L554-L575)
- [execution_views.py:57-73](file://apps/app_automation/views/execution_views.py#L57-L73)
- [ui_flow_runner.py:702-780](file://apps/app_automation/runners/ui_flow_runner.py#L702-L780)

## 结论
本系统以 Airtest 为核心，结合 Django REST Framework 与 Celery，构建了完整的 Android APP 自动化测试平台。通过设备管理、元素识别、UI Flow 编排、组件化组合与变量系统，实现了高扩展性的测试编排能力；借助 Allure 报告与 WebSocket 实时推送，提供了良好的可观测性与用户体验。建议在生产环境中完善设备资源池监控、OCR 依赖管理与异常告警机制，持续提升稳定性与可维护性。

## 附录
- 前端 API 覆盖：设备管理、元素管理、应用包名、测试用例、执行记录、测试套件、组件库、定时任务、通知日志等
- 测试用例：apps/app_automation/tests/test_app_flow.py 展示了 UI Flow 执行与进度回调的实际用法

章节来源
- [app-automation.js:1-700](file://frontend/src/api/app-automation.js#L1-L700)
- [test_app_flow.py:1-146](file://apps/app_automation/tests/test_app_flow.py#L1-L146)