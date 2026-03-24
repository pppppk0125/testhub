---
name: feishudoc
description: 解析飞书文档内容。当用户发送飞书文档链接时，自动提取文档内容并返回。
---

# 飞书文档解析

## 技能工作流

根据以下技能工作流，使用 `todo_write` 工具创建待办任务清单：

解析飞书文档链接 → 返回 Markdown 内容

## 触发条件

当用户发送飞书文档链接时，自动应用此技能。

支持的链接格式：
- `https://xxx.feishu.cn/docx/xxx`
- `https://xxx.feishu.cn/wiki/xxx`
- `https://xxx.larksuite.com/docx/xxx`
- `https://xxx.larksuite.com/wiki/xxx`

## 处理流程

使用脚本一键解析飞书文档：

```bash
python3 scripts/fetch_feishu_doc.py "https://xxx.feishu.cn/docx/xxx"
```

**环境变量配置：**

| 变量名 | 说明 |
|--------|------|
| `FEISHU_APP_ID` | 飞书应用 ID |
| `FEISHU_APP_SECRET` | 飞书应用密钥 |

**脚本内部流程：**

| 步骤 | 操作 |
|------|------|
| 1 | 从 URL 提取文档 ID |
| 2 | 调用飞书 API 获取 access_token |
| 3 | 获取文档内容块 |
| 4 | 解析并输出 Markdown |

## 内容块类型处理

| 块类型 | 处理方式 |
|--------|----------|
| `page` | 文档根节点，递归处理子块 |
| `text` | 提取纯文本内容 |
| `paragraph` | 转换为 Markdown 段落 |
| `heading1-9` | 转换为对应级别的 Markdown 标题 |
| `bullet` | 转换为无序列表项 |
| `ordered` | 转换为有序列表项 |
| `code` | 转换为 Markdown 代码块 |
| `quote` | 转换为 Markdown 引用块 |
| `table` | 转换为 Markdown 表格 |
| `image` | 提取图片 URL，以 Markdown 图片格式返回 |

## 错误码说明

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| `0` | 成功 | - |
| `99991663` | 文档不存在 | 检查文档 URL 是否正确 |
| `99991661` | 无权限访问 | 确认文档已开启「互联网上获得链接的人可阅读」或应用有权限 |
| `99991668` | 访问频率限制 | 降低请求频率 |
| `99991671` | 文档被删除 | 确认文档状态 |

## 注意事项

1. **权限要求**: 确保飞书应用有访问文档的权限
2. **文档权限**: 文档需要设置为「互联网上获得链接的人可阅读」或应用有访问权限
3. **分页处理**: 内容块较多时需处理分页（page_token）
4. **错误处理**: 处理文档不存在、无权限访问等错误情况
