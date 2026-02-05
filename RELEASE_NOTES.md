# 发布说明

## v2.0.0 (2026-02-05) - 架构重构版

### 🆕 新增豆包 API 支持

本版本新增对字节跳动 **豆包 Seedream 4.5** 图片生成模型的支持：

| 特性 | 说明 |
|------|------|
| **模型** | Seedream 4.5 (火山方舟) |
| **垫图功能** | ✅ 支持参考图生成 |
| **高分辨率** | 最高 2880×1536 (banner) / 2048×2048 (表情) |
| **无水印** | ✅ 原生支持 |

**获取 API Key**: [火山方舟控制台](https://console.volcengine.com/ark)

### 🏗️ 架构解耦

本版本对整个 Skill 进行了全面的模块化重构，提升可维护性和可读性。

#### 1. 脚本模块化

将 2000+ 行的 `universal_sticker_generator.py` 拆分为模块化结构：

```
scripts/
├── universal_sticker_generator.py  # 主入口 (~350行)
├── finalize_for_wechat.py          # 规范转换
├── README.md                       # 脚本使用说明
└── lib/
    ├── __init__.py                 # 模块导出
    ├── config.py                   # 配置管理
    ├── prompt_builder.py           # Prompt 构建
    ├── api_gemini.py               # Gemini API
    ├── api_jimeng.py               # 即梦 API
    ├── api_doubao.py               # 豆包 API
    └── image_utils.py              # 图片工具
```

#### 2. 删除冗余文件

| 删除文件 | 原因 |
|---------|------|
| `references/wechat_platform_specs.md` | 与 platform_specs.md 重复 |
| `references/nanobanana_guide.md` | 已废弃的 MCP 指南 |
| `scripts/gemini_image_generator.py` | 已被通用脚本取代 |
| `assets/requirement_template.md` | 使用场景不明确 |

#### 3. 文档精简与重组

| 文件 | 变化 |
|------|------|
| `SKILL.md` | 精简核心工作流 |
| `references/prompt_templates.md` | 精简为 Character DNA 模板 |
| `references/workflow_guide.md` | 精简为执行指南 |
| `references/emotion_themes.md` | 移动至 `examples/` (可选参考) |

### 📁 当前项目结构

```
Wechat-Sticker-Gen/
├── SKILL.md                 # AI 技能定义（工作流 + 话术）
├── README.md                # 项目介绍
├── RELEASE_NOTES.md         # 发布说明
├── LICENSE                  # MIT 许可证
├── scripts/                 # 执行脚本
│   ├── universal_sticker_generator.py  # 通用生成器
│   ├── finalize_for_wechat.py          # 规范转换
│   ├── README.md                       # 脚本说明
│   └── lib/                            # 模块化库
│       ├── __init__.py
│       ├── config.py
│       ├── prompt_builder.py
│       ├── api_gemini.py
│       ├── api_jimeng.py
│       ├── api_doubao.py
│       └── image_utils.py
├── references/              # AI 参考文档
│   ├── prompt_templates.md  # Character DNA 模板
│   ├── workflow_guide.md    # 执行指南
│   ├── platform_specs.md    # 微信规范
│   └── stickers_example.json
├── examples/                # 示例资源
│   ├── emotion_themes.md    # 表情主题参考
│   ├── mobao_01_xinnian.png
│   └── mobao_02_longma.png
└── assets/                  # 资源目录
```

### 💡 使用方式

所有命令行用法保持不变，完全向后兼容：
```bash
python universal_sticker_generator.py --setup
python universal_sticker_generator.py --config stickers.json
```

---

## v1.1.0 (2025-02-05)

### 🔧 优化更新

本次更新针对以下三个方面进行了优化：

#### 1. 背景风格与白色边框分离

**改进内容**：
- 白色边框现在仅在「贴纸风格」(sticker) 下添加
- 「丰富背景风」和「简单背景风」不再添加白色边框，保持画面自然
- 更新了 `build_full_prompt()` 函数逻辑

**影响文件**：
- `scripts/universal_sticker_generator.py`
- `references/prompt_templates.md`

#### 2. Banner Prompt 增强

**改进内容**：
- 增强了 Banner 的故事性和叙事感
- Banner 背景风格现在会参考整套表情包的风格设定
- 增加了角色风格定位的延续 (art_style, vibe)
- 更丰富的背景描述，根据不同风格选项提供差异化背景
- 新增 `background_style` 参数传递

**影响文件**：
- `scripts/universal_sticker_generator.py` - `build_banner_prompt()` 函数重写
- `references/prompt_templates.md` - Banner 模板增强

#### 3. 批量生成执行规范强化

**改进内容**：
- 新增详细的「单一任务执行」强制规则说明
- 添加了 Token 消耗对比表格
- 强调禁止并行调用 API 的后果
- 增加了正确/错误做法的详细示例

**影响文件**：
- `SKILL.md` - 第五阶段执行规范重写
- `references/workflow_guide.md` - 步骤3执行规范增强

### 📋 更新摘要

| 优化项 | 改动 |
|-------|------|
| 白色边框 | 仅贴纸风格添加，其他风格不添加 |
| Banner Prompt | 增加故事性、风格一致性、背景丰富度 |
| 执行规范 | 强化单任务执行要求，禁止并行调用 |

---

## v1.0.0 (2025-02-05)

### 🎉 首次发布

**AI 驱动的微信表情包全自动制作技能** —— 只需提供一张参考图，AI 自动完成角色设计、Prompt 生成、批量出图到微信规范适配的全流程。

### ✨ 核心亮点

| 特性 | 说明 |
|------|------|
| 🧠 **AI 自动设计** | 分析参考图，自动生成完整的 Character DNA（五官/服装/配色/性格） |
| 📝 **Prompt 自动生成** | 根据角色 DNA 自动构建每张表情的专业 Prompt，无需手写 |
| 🎯 **一致性保证** | 内置强力锁定模式，确保 16/24 张表情角色形象高度一致 |
| 🖼️ **全套素材** | 自动生成表情包 + Banner + Cover + Icon 完整套装 |
| ✅ **规范适配** | 自动转换为微信要求的 240×240 / 750×400 / 50×50 尺寸 |

### 📅 八阶段自动化工作流

| 阶段 | 谁来做 | 做什么 |
|------|--------|--------|
| **0. API 配置** | 用户 | 选择 Gemini / 即梦 / 豆包，配置一次即可 |
| **1. 需求输入** | 用户 | 提供参考图、选择风格、确定数量 |
| **2. 角色设计** | 🤖 AI | 自动分析参考图，生成完整 Character DNA |
| **3. 方案确认** | 用户 | 确认 AI 设计的角色方案 |
| **4. 预览迭代** | 🤖 AI | 生成样图，用户反馈后 AI 自动调整 |
| **5. 批量生成** | 🤖 AI | 自动生成全套 Prompt，批量出图 |
| **6. 宣传素材** | 🤖 AI | 自动生成 Banner/Cover/Icon |
| **7. 规范转换** | 🤖 AI | 自动适配微信尺寸规范 |

### 🎨 三种背景风格

| 风格 | 效果 | 适用场景 |
|------|------|----------|
| **A. 经典贴纸风** ⭐ | 纯白背景 + 白色描边 | 日常聊天表情 |
| **B. 丰富场景风** | 带主题场景背景 | 节日祝福、特定主题 |
| **C. 纯色背景风** | 指定颜色纯色背景 | 品牌配色、简约风格 |

### 🔧 支持的 AI 服务

| API | 提供商 | 特点 | 获取方式 |
|-----|--------|------|----------|
| **Gemini** | Google | 多模态理解强 | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 火山引擎 | 国内访问稳定 | [火山引擎控制台](https://console.volcengine.com/iam/keymanage/) |
| **豆包 Seedream** 🆕 | 字节跳动 | 高分辨率、垫图功能 | [火山方舟控制台](https://console.volcengine.com/ark) |

### 🚀 快速开始

1. 安装依赖: `pip install Pillow aiohttp`
2. 配置 API: `python3 scripts/universal_sticker_generator.py --setup`
3. 运行生成: `python3 scripts/universal_sticker_generator.py --config stickers.json`

---

## 后续计划

- [ ] Web UI 界面
- [ ] 更多 AI 模型支持 (DALL-E, Midjourney API)
- [x] ~~豆包 Seedream 4.5 支持~~ ✅ v2.0.0 已实现
- [ ] 自动配文功能
- [ ] 表情包商店一键上传

---

**完整文档**: [README.md](README.md)  
