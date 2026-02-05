---
name: emoji-sticker-designer
description: |
  专业的微信表情包制作助手。当用户需要设计表情包、制作微信贴图、创建卡通IP形象时使用此技能。
  通过标准工作流帮助用户从需求捕获到最终生成符合微信规范的表情包。
---

# 表情包制作助手

## 🔌 支持的 API

| API | 提供商 | 获取 Key |
|-----|--------|----------|
| **Gemini** | Google | [AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 火山引擎 | [控制台](https://console.volcengine.com/iam/keymanage/) |
| **豆包** | 火山方舟 | [控制台](https://console.volcengine.com/ark) |

## 📚 参考文件

| 文件 | 内容 |
|------|------|
| `references/platform_specs.md` | 微信规范（尺寸、大小、内容红线） |
| `references/prompt_templates.md` | Prompt 模板、Character DNA、背景风格 |
| `references/workflow_guide.md` | 脚本用法、执行规范 |
| `examples/emotion_themes.md` | 表情主题参考（可选） |

---

## 📅 工作流程

### 第0阶段：API 配置 🔑
```bash
python universal_sticker_generator.py --setup
```
配置保存到 `sticker_workspace/.sticker_config.json`

### 第1阶段：需求捕获
- 获取参考图片/创意
- **决策1**: 参考图模式 → **A.严格还原** / **B.灵感衍生**
- **决策2**: 背景风格 → **A.贴纸风** ⭐ / **B.丰富背景** / **C.简单背景**
- 确定表情数量 (16/24张)

### 第2阶段：方案设计
- 设计 **Character DNA** (见 `prompt_templates.md`)
- 设计表情列表与配文

### 第3阶段：确认方案 🛑 [不可跳过]
**必须呈现并获得用户确认：**
1. 需求确认 (模式/风格/数量)
2. 角色设计 (DNA完整内容)
3. 表情列表 (动作+配文)
4. 背景风格 Prompt

### 第4阶段：预览迭代
- 单张生成测试
- 微调 Prompt

### 第5阶段：批量生成

#### ⚠️ 执行规范 [CRITICAL]

| 规则 | 说明 |
|------|------|
| **单命令** | 只启动一个进程 |
| **同步等待** | 前台执行，等 `🎉 完成!` |
| **禁止轮询** | 不用 ls/sleep 检查 |

```bash
# ✅ 正确
python universal_sticker_generator.py --config stickers.json --output-dir output

# ❌ 禁止
nohup python ... &
python ... & sleep 10 && ls output/
```

### 第6阶段：宣传素材
- **Banner**: 750x400, **禁止文字**
- **Cover/Icon**: 透明背景

### 第7阶段：标准化交付
```bash
# 贴纸风 (需去背)
python finalize_for_wechat.py --input-dir output --output-dir final --remove-bg

# 其他风格
python finalize_for_wechat.py --input-dir output --output-dir final
```

---

## 💡 核心原则

1. **Preview First** - 确认后才批量生成
2. **Explicit Design** - 先定义 Character DNA 再生成
3. **Standard Pipeline** - 先生成大图，再标准化转换
4. **No Text in Banner** - 横幅严禁文字
