# 小程序编码评审检查清单

适用于 Taro 3 + React 18 + TypeScript 小程序项目。

| 维度 | 检查项 |
|------|--------|
| **命名** | 变量/函数 lowerCamelCase、常量全大写下划线、组件 PascalCase、Helper 工具类 hXxx 前缀、Storage Key 禁止硬编码 |
| **组件设计** | 单文件不超 500 行、动态组件使用异步 import、禁止页面间交叉 import、列表 key 不使用索引 |
| **Taro 规范** | 使用 @tarojs/components、禁止原生 HTML 标签、优先使用 FQ 组件库 |
| **状态管理** | 只存 UI 必需数据、避免深层嵌套对象、全局 store 只存跨页面数据 |
| **图片资源** | 网络图片必须经过 hOssAction.resizeImageToWebpAndInterlace 处理 |
| **网络请求** | 使用 hRequest 封装、禁止空 catch 块、错误需日志或提示 |
| **副作用管理** | useEffect 注册的事件/定时器/订阅必须在清理函数中取消 |
| **性能优化** | 高频事件使用节流/防抖、禁止整体引入 lodash、控制分包体积 |
| **TypeScript** | 禁止 any、禁止 @ts-ignore、组件 props 显式声明 |
| **日志规范** | 禁止 console.*、统一使用 hLogger、临时调试代码需删除 |
| **安全规范** | XSS 防护、敏感信息不硬编码、Storage Key 常量引用 |
