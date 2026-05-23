# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

## 图像生成工作流

**重要约束**：所有图像生成任务必须使用 `generate-image-by-llm` 技能。

### 工作流程

1. **解析需求** —— 理解用户要生成的图像内容（架构图/流程图/框架图等）
2. **生成 Mermaid 语法** —— 先用 Mermaid 语法描述图表结构和内容
   - 确保语法正确、结构清晰
   - 包含所有组件、连接、标签和流向
3. **细化视觉描述** —— 将 Mermaid 内容转化为详细的文本描述
   - 包含风格、色彩、构图、细节等
   - 说明图表类型、布局方向、元素关系
4. **调用技能** —— 使用 `generate-image-by-llm` 技能生成图片
5. **返回链接** —— 输出公网可访问的 OSS 图片 URL

### 优势

- **Mermaid 作为中间层** —— 确保技术准确性，结构化描述图表
- **LLM 生成最终图像** —— 获得更美观、专业的视觉效果
- **可追溯** —— 保留 Mermaid 源码便于后续编辑

---

Add whatever helps you do your job. This is your cheat sheet.
