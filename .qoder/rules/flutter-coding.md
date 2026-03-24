---
trigger: model_decision
description: 在 Flutter + Dart 项目中生效
---

# Flutter 编码规则

适用于 Flutter 3.7.12 + Dart 2.19.6 项目。**加粗条目**为 AI 代码评审必检项。

## 命名规范

| 对象 | 规则 | 示例 |
|------|------|------|
| 文件名 | snake_case | `constant.dart`、`icon_logo.png` |
| 类名 | PascalCase | `CommonAppBar`、`CommonTabBarWidget` |
| 函数/变量/参数 | lowerCamelCase | `getCommonAppBar()`、`userName` |
| 私有变量 | `_` 开头 | `_userName` |
| 文件夹名 | 全小写无下划线 | `page`、`model` |
| 常量 | lowerCamelCase 或 UPPER_CASE | `colorPrimary`、`MAX_COUNT` |
| 枚举值 | camelCase | `VideoPlayRate.onePointFive` |

- 文件名：单个关键词不加下划线，关键词不超过 4 个
- 目录结构：按功能分子目录，嵌套不超过 4 层
- **拒绝弱命名**：❌ `a`、`b`、`c`；✅ `commentCount`、`likeCount`

## 项目架构

```
lib/
├── common/          # 公共组件
├── enum/            # 全局枚举
├── logic/           # 业务逻辑层
├── model/           # 数据模型
├── module/          # 业务功能模块
├── router/          # 路由配置
├── store/           # 全局状态
├── utils/           # 工具类
├── widget/          # 公共 Widget
├── main.dart        # 入口
└── page_index.dart  # 统一导出
```

**模块依赖**：module_business → module_common → common → lib

⚠️ **禁止循环依赖，禁止跨层级依赖**

## Widget 开发

| 原则 | 要求 |
|------|------|
| **结构清晰** | 单个方法不超过 **100 行** |
| 代码复用 | 复杂/可复用 Widget 封装为独立组件 |
| build 职责 | 复杂组合拆分到 `_buildHeader()`、`_buildBody()` |
| 通用组件 | 封装 `CommonAppBar`、`CommonTabBarWidget` 等 |

| 场景 | 选择 |
|------|------|
| 纯展示、无内部状态 | StatelessWidget |
| 需要动画控制器、焦点管理 | StatefulWidget |
| 响应式状态更新 | StatelessWidget + 状态管理 |

**const 构造函数**：优先使用提升性能

```dart
class MyWidget extends StatelessWidget {
  const MyWidget({super.key, required this.title});
  final String title;
  @override
  Widget build(BuildContext context) => Text(title);
}
// 使用：const MyWidget(title: 'Hello'),
```

## 状态管理

| 场景 | 方式 |
|------|------|
| 页面状态 | `GetxController` + `Obx` |
| 简单状态 | `Rx<T>`（`RxInt`、`RxString`、`RxBool`） |
| 复杂状态 | 自定义 Controller 继承 `GetxController` |

```dart
class MyController extends GetxController {
  final count = 0.obs;
  void increment() => count.value++;
}
```

**Rx 对象**：GetX 自动管理生命周期，**不需要**显式释放

**生命周期**（`BaseLifeState` 基类）：

| 方法 | 时机 |
|------|------|
| `onWillCreate` | initState，context 不可用 |
| `onCreate` | 首帧绘制完毕 |
| `onStart` | 页面可见 |
| `onResumed` | 页面获得焦点 |
| `onPause` | 页面失去焦点 |
| `onStop` | 页面不可见 |
| `onDestroy` | dispose 前 |

## 路由管理

**定义**：路由 URL 统一在 `FlutterRouterUrl` 类中

```dart
class FlutterRouterUrl {
  static const String HOME = '/home';
  static const String GOODS_DETAIL = '/goods/detail';
}
```

| 方式 | 方法 | 场景 |
|------|------|------|
| 普通跳转 | `Navigator.pushNamed()` | 原生 Flutter |
| 带参数 | `pushNamed(arguments: data)` | 传参 |
| 替换当前页 | `pushReplacementNamed()` | 登录后跳转 |
| 清空栈 | `pushAndRemoveUntil()` | 退出登录 |
| 混合栈 | `BoostNavigator.instance.push()` | FlutterBoost |

## 数据模型

| 类型 | 后缀 | 示例 |
|------|------|------|
| 接口响应 | Entity | `UserEntity` |
| 请求数据 | Request | `LoginRequest` |
| 业务数据 | Bean/Model | `OrderBean` |

**推荐 `json_annotation`**：

```dart
@JsonSerializable()
class UserEntity {
  @JsonKey(name: 'user_id') final int userId;
  final String? nickname;
  @JsonKey(defaultValue: 0) final int age;
  
  UserEntity({required this.userId, this.nickname, this.age = 0});
  factory UserEntity.fromJson(Map<String, dynamic> json) => _$UserEntityFromJson(json);
  Map<String, dynamic> toJson() => _$UserEntityToJson(this);
}
```

## 枚举规范

```dart
/// 视频播放倍速
enum VideoPlayRate {
  three,        // 3 倍速
  two,          // 2 倍速
  onePointFive, // 1.5 倍速
  one,          // 正常速度
}

extension VideoPlayRateExt on VideoPlayRate {
  String get displayText => switch (this) {
    VideoPlayRate.three => '3',
    VideoPlayRate.two => '2',
    _ => '1',
  };
}
```

**增强枚举（Dart 2.17+）**：

```dart
enum ScanFromType {
  verify(value: 'verify', emptyTip: '扫码失败，请确认核销码是否正确'),
  payment(value: 'payment', emptyTip: '扫码失败，请确认支付码是否正确');
  final String value, emptyTip;
  const ScanFromType({required this.value, required this.emptyTip});
}
```

## 扩展方法

项目已封装：

| 类型 | 方法 | 含义 |
|------|------|------|
| `num?` | `isEmpty`/`isNotEmpty` | `null` 或 `0` |
| `String?` | `isEmptyPlus`/`isNotEmptyPlus` | `null` 或空白 |
| `List?` | `isEmptyPlus`/`isNotEmptyPlus` | `null` 或空 |

## 常量管理

**颜色**：`MyColors` 类 | **尺寸**：`Dimens` 类

```dart
class MyColors {
  static const Color COLOR_00B68F = Color(0xff00B68F);
  static const Color COLOR_333333 = Color(0xff333333);
}

class Dimens {
  static const double fontSp14 = 14;
  static const double gapDp8 = 8;
}
```

## 性能优化

| 规则 | 说明 |
|------|------|
| 避免 rebuild | `const` 构造函数 + `Obx` 局部刷新 |
| 列表优化 | `ListView.builder` 替代 `Column` + `List<Widget>` |
| 图片优化 | `CachedNetworkImage` + `cacheWidth/cacheHeight` |
| 动画优化 | `AnimatedBuilder` 替代 `setState` |

**内存管理**：`dispose()` 中释放

| 资源 | 方法 |
|------|------|
| AnimationController | `controller.dispose()` |
| TextEditingController | `controller.dispose()` |
| ScrollController | `controller.dispose()` |
| StreamSubscription | `subscription.cancel()` |
| Timer | `timer.cancel()` |

**资源释放责任边界**：

| 场景 | 是否需要释放 |
|------|--------------|
| 父组件传入 | ❌ |
| 依赖注入（`Get.find()`） | ❌ |
| 全局管理 | ❌ |
| **自己创建并持有** | ✅ |

## 代码风格

**if-else**：业务逻辑必须用 `{}`，Widget 构建可豁免

```dart
// 业务逻辑
if (condition) {
  doSomething();
} else {
  doOther();
}
// Widget 构建（豁免）
if (showHeader) HeaderWidget(),
```

| 规则 | 要求 |
|------|------|
| **拒绝硬编码** | ❌ `if (status == 1)`；✅ 常量/枚举 |
| **日志规范** | ❌ `print`；✅ 项目统一封装 |
| 错误处理 | 及时处理 Dart Analysis 警告 |

## 异常处理

```dart
try {
  final result = await fetchData();
} on NetworkException catch (e) {
  showErrorToast(e.message);
} catch (e) {
  showErrorToast('未知错误');
} finally {
  hideLoading();
}
```

| 原则 | 说明 |
|------|------|
| 不吞异常 | 禁止 `catch (e) {}` |
| 用户友好 | 转化为可理解提示 |
| 区分类型 | 针对性处理 |

## 安全规范

| 规则 | 要求 |
|------|------|
| 密码/Token | 禁止明文存储 |
| 日志脱敏 | 禁止输出敏感信息 |
| HTTPS | 网络请求必须使用 |
| 输入校验 | 合法性校验 |
| 权限 | 仅申请必要权限 |

## 详细规范

**优先级**：项目定制 > 公共规范

| 规范 | 项目定制 | 公共规范 |
|------|----------|----------|
| Flutter 编码 | [/doc/standard/Flutter编码规范.md](/doc/standard/Flutter编码规范.md) | [/wiki/standard/Flutter编码规范.md](/wiki/standard/Flutter编码规范.md) |
