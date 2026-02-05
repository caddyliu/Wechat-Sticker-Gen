---
name: emoji-sticker-designer
description: |
  专业的微信表情包制作助手。当用户需要设计表情包、制作微信贴图、创建卡通IP形象时使用此技能。
  通过标准工作流帮助用户从需求捕获到最终生成符合微信规范的表情包。
---

# 表情包制作助手

> ⚠️ **执行警告**：本技能包含多个**不可跳过**的检查点。
> 跳过任何标记为 🛑 的步骤将导致生成失败或结果不符合预期。

---

## 📚 参考文件

| 文件 | 用途 | 何时阅读 |
|------|------|----------|
| `references/character_dna_schema.md` | Character DNA 完整结构 | 阶段2 设计时 |
| `references/sticker_config_schema.md` | 配置文件格式规范 | 阶段2 生成配置时 |
| `references/prompt_templates.md` | Prompt 模板参考 | 阶段2 设计时 |
| `references/platform_specs.md` | 微信平台规范 | 阶段7 交付前 |
| `examples/emotion_themes.md` | 灵感参考（禁止直接复制） | 阶段2 设计时 |

---

## � 目录规范

每个表情包项目的标准目录结构：

```
[project_name]/
├── stickers.json          # 配置文件
├── reference/             # 用户参考图
│   └── character_ref.png  # 角色参考图片
├── sticker/               # 原始图片（生成的表情包 + 宣传素材）
│   ├── 01_hello.png
│   ├── 02_love.png
│   ├── banner.png
│   ├── cover.png
│   └── icon.png
└── sticker-ready/         # 格式化后的图片（符合微信规范）
    ├── 01_hello.png       # 240x240 PNG
    ├── 02_love.png
    └── ...
```

| 目录 | 用途 | 内容 |
|------|------|------|
| `reference/` | 参考素材 | 用户提供的角色参考图 |
| `sticker/` | 原始输出 | 高分辨率原图、Banner、Cover、Icon |
| `sticker-ready/` | 最终交付 | 去背景 + 240x240 微信规格 |

---

## �🚨 常见错误

| ❌ 错误行为 | ✅ 正确做法 |
|------------|------------|
| 直接跳到生成阶段 | 必须先完成需求捕获和方案设计 |
| 复制 emotion_themes.md 的列表 | 根据角色DNA**原创**生成 |
| 不等用户确认就批量生成 | 阶段3确认后才能进入生成 |
| 后台并行执行多个生成命令 | 单命令前台同步执行 |
| Banner 图片中添加文字 | Banner 严禁任何文字 |

---

## 📅 工作流程

### 阶段 0：API 配置 🔑

### 阶段 0：API 配置 🔑

**安装依赖库：**
```bash
pip install -r requirements.txt
```

**配置 API：**
```bash
python scripts/universal_sticker_generator.py --setup
```

---

### 阶段 1：需求捕获

**必须获取：**

| 决策项 | 选项 | 默认值 |
|--------|------|--------|
| 参考图模式 | 严格还原 / 灵感衍生 | 需要询问用户，没有默认值 |
| 背景风格 | 贴纸风⭐ / 丰富背景 / 简单背景 | 贴纸风 |
| 表情数量 | 8 / 16 / 24 | 16 |
| 文字需求 | 全套配文 / 无文字(纯图) / 部分配文 | 全套配文 |

> ⚠️ **贴纸风格**：自动限制为纯白背景 + 单一人物

**🛑 输出需求确认摘要后继续**

---

### 阶段 2：方案设计

#### 2.1 设计 Character DNA

📖 详见 `references/character_dna_schema.md`

核心要素：
- `visual_identity`：锁定角色外观一致性
- `personality`：定义表情风格和情绪表达
- `style_positioning`：确定画风（3D/2D/手绘等）

#### 2.2 生成表情 Prompt

为每张表情生成**完整详细的场景描述** (`full_prompt`)：
- 专注于**动作、表情、姿态**
- 角色外观由 DNA 自动注入，无需重复

📖 详见 `references/sticker_config_schema.md`

#### 2.3 一致性锁定

配置同时包含 `character_dna` + `full_prompt`，脚本自动组装：

```
[Character DNA]     ← 锁定角色一致性
[Full Prompt]       ← 丰富场景描写
[贴纸约束]          ← 白背景+单人（自动注入）
```

---

### 阶段 3：确认方案 🛑🛑🛑

**必须向用户呈现并获得"确认"后才能继续：**
1. 需求确认摘要
2. 角色 DNA 
3. 表情 Prompt 列表（检查 `text` 字段）
4. 背景风格 & 文字需求
5. Banner 场景描述（如适用）

---

### 阶段 4：预览迭代

生成**单张**测试图，用户确认后再批量生成。

```bash
python scripts/universal_sticker_generator.py \
  --prompt "[prompt]" --output "preview.png" --reference "[参考图]"
```

> **🔍 检查点：文字核对**
> 如果图片需要包含文字（如"早安"），请确认 `stickers.json` 中每个 item 都有 `"text": "早安"` 字段。
> *如果不填 `text`，生成的图片将没有文字！*

---

### 阶段 5：批量生成

| 规则 | 说明 |
|------|------|
| **单命令** | 只启动一个进程 |
| **同步等待** | 前台执行，等待完成 |
| **禁止轮询** | 不用 ls/sleep 检查 |

```bash
python scripts/universal_sticker_generator.py \
  --config stickers.json --output-dir sticker
```

---

### 阶段 6：宣传素材

| 类型 | 规格 | 要求 |
|------|------|------|
| Banner | 750×400 | **严禁文字** |
| Cover | 240×240 | 纯白背景 |
| Icon | 50×50 | 头像特写 |

**🅰️ 自动生成（推荐）：**
```bash
python scripts/universal_sticker_generator.py \
  --config stickers.json \
  --generate-assets
```

**🅱️ 手动生成（如需微调）：**
```bash
python scripts/universal_sticker_generator.py \
  --prompt "[Banner Prompt]" \
  --output "sticker/banner.png" \
  --image-type banner
```

---

### 阶段 7：标准化交付

**🧠 智能去背（推荐）：**
```bash
python scripts/finalize_for_wechat.py \
  --input-dir sticker \
  --output-dir sticker-ready \
  --config stickers.json
```
*脚本会自动读取配置中的 `background_style`：如果是 Rich 风格则保留背景，Sticker 风格则去背。*

**⚙️ 手动控制（备选）：**
```bash
# 强制开启去背
python scripts/finalize_for_wechat.py --input-dir sticker --output-dir sticker-ready --remove-bg
```

---

## ✅ 执行清单

- [ ] 阶段1：输出需求确认摘要
- [ ] 阶段2：原创设计 Character DNA
- [ ] 阶段2：原创生成表情 Prompt 列表
- [ ] 阶段3：向用户呈现完整方案
- [ ] 阶段3：获得用户"确认"
- [ ] 阶段4：生成预览图并确认
- [ ] 阶段5：单命令同步执行
- [ ] 阶段7：执行标准化转换

---

## 🔌 支持的 API

| API | 提供商 | 获取 Key |
|-----|--------|----------|
| **Gemini** | Google | [AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 火山引擎 | [控制台](https://console.volcengine.com/iam/keymanage/) |
| **豆包** | 火山方舟 | [控制台](https://console.volcengine.com/ark) |
