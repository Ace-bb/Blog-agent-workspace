# TOOLS.md - 爬虫 Agent 工具配置

## 可用工具

### web_fetch
- **用途** - 获取网页内容
- **模式** - 优先使用 `markdown` 模式，自动提取正文
- **限制** - 最大字符数默认截断，长文章需注意

### exec
- **用途** - 执行文件系统命令
- **常用命令**：
  - `New-Item -ItemType Directory -Force -Path <path>` - 创建目录
  - `Test-Path <path>` - 检查路径是否存在

### write
- **用途** - 写入文件内容
- **注意** - 自动创建父目录，覆盖已存在文件

## 图片下载策略

由于 `web_fetch` 只能获取文本内容，图片需要单独处理：

1. 从 HTML 中提取所有 `<img>` 标签的 `src` 属性
2. 使用 `exec` 调用 `curl` 或 `Invoke-WebRequest` 下载
3. 保存到 `images/` 目录
4. 替换文章中的图片链接为本地相对路径

## 元数据字段

```json
{
  "title": "文章标题",
  "author": "作者（如有）",
  "publishedDate": "发布日期（如有）",
  "sourceUrl": "原始 URL",
  "fetchedAt": "爬取时间",
  "wordCount": "字数",
  "imageCount": "图片数量"
}
```

## 常见问题

### 动态加载内容
- `web_fetch` 只能获取静态 HTML
- 如遇 JS 动态加载内容，告知用户限制

### 反爬虫机制
- 403/429 错误时，停止并重试（最多 3 次）
- 仍失败时，告知用户可能需要手动处理

### 图片链接相对路径
- 将相对路径转换为绝对 URL（基于页面 base URL）
- 例如：`/img/logo.png` → `https://example.com/img/logo.png`
