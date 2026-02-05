# 🎨 Wechat-Sticker-Gen

**AI 驱动的微信表情包全自动制作技能** —— 只需提供一张参考图，AI 自动完成角色设计、Prompt 生成、批量出图到微信规范适配的全流程。

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 💡 这个 Skill 能做什么？

**传统流程** 😰
> 手动分析参考图 → 手写角色描述 → 反复调试 Prompt → 一张张生成 → 手动调整尺寸

**使用本 Skill** 🚀
> 提供参考图 → AI 自动设计角色 DNA → AI 自动生成全套 Prompt → 一键批量出图 → 自动适配微信规范

---

## ✨ 核心亮点

| 特性 | 说明 |
|------|------|
| 🧠 **AI 自动设计** | 分析参考图，自动生成完整的 Character DNA（五官/服装/配色/性格） |
| 📝 **Prompt 自动生成** | 根据角色 DNA 自动构建每张表情的专业 Prompt，无需手写 |
| 🎯 **一致性保证** | 内置强力锁定模式，确保 16/24 张表情角色形象高度一致 |
| 🖼️ **全套素材** | 自动生成表情包 + Banner + Cover + Icon 完整套装 |
| ✅ **规范适配** | 自动转换为微信要求的 240×240 / 750×400 / 50×50 尺寸 |

---

## 📅 八阶段自动化工作流

```
用户输入                     AI 自动处理                      最终输出
   │                            │                              │
   ▼                            ▼                              ▼
┌─────────┐    ┌─────────────────────────────────┐    ┌─────────────┐
│ 参考图片 │───▶│ AI 分析 → 设计角色 → 生成 Prompt │───▶│ 16张表情包  │
│ 风格选择 │    │ 预览确认 → 批量生成 → 规范转换   │    │ Banner/Icon │
│ 表情数量 │    └─────────────────────────────────┘    └─────────────┘
└─────────┘
```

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

---

## 🎯 AI 自动生成的内容

### Character DNA（角色基因）

AI 会根据参考图自动生成：

```
📋 基础信息
├── 角色名称: 墨宝
└── 角色定位: 3D泡泡玛特风格可爱婴儿

🎨 视觉特征
├── 头部特征: 圆润婴儿肥脸蛋，超大灵动圆眼，小巧精致鼻子
├── 发型/帽子: 灰白格子报童帽，黑色柔软胎发
├── 服装: 红色高领毛衣 + 灰色针织背带裤
├── 身体比例: 2.5头身Q版比例
└── 配色方案: 喜庆红、温暖米肤色、灰色、金色点缀

😊 性格设定
├── 核心性格: 呆萌治愈、活泼可爱
└── 表达方式: 夸张型，喜怒哀乐写在脸上

🖌️ 风格定位
├── 画风: 3D 泡泡玛特手办风格
└── 氛围: 清新可爱、喜庆温馨
```

### 表情 Prompt（自动生成）

AI 根据角色 DNA + 表情动作自动构建完整 Prompt：

```
用户只需说: "新年快乐 - 拜年动作"

AI 自动生成完整 Prompt:
┌────────────────────────────────────────────────────────────┐
│ 3D POP MART vinyl figure style baby named "Mo Bao",        │
│ 2.5-head-tall chibi proportions with round soft body,      │
│ round chubby baby face with large sparkling eyes,          │
│ wearing gray white checkered newsboy cap,                  │
│ red turtleneck sweater, gray knitted overalls,             │
│ IDENTICAL CHARACTER DESIGN,                                │
│ hands-together New Year greeting gesture with slight bow,  │
│ bright joyful smile,                                       │
│ Chinese New Year festive background with red lanterns...   │
└────────────────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 1️⃣ 安装依赖

```bash
pip install Pillow aiohttp
```

### 2️⃣ 配置 API（首次）

```bash
cd scripts
python3 universal_sticker_generator.py --setup
```

### 3️⃣ 使用方式

**方式 A：交互式（推荐）**

直接与 AI 对话，AI 会引导你完成全部流程：
```
用户：请帮我用这张照片制作一套马年祝福表情包，要泡泡玛特风格
 AI ：好的，我来分析这张图...[自动设计角色]...[生成方案]...请确认
用户：确认
 AI ：[自动生成 Prompt] [批量出图] [转换规范] 完成！
```

**方式 B：配置文件**

使用 AI 生成的配置文件批量执行：

```bash
# 批量生成
python3 universal_sticker_generator.py \
  --config stickers.json \
  --reference reference.png \
  --output-dir output

# 规范转换
python3 finalize_for_wechat.py \
  --input-dir output \
  --output-dir output_final
```

---

## 🎨 三种背景风格

| 风格 | 效果 | 适用场景 |
|------|------|----------|
| **A. 经典贴纸风** ⭐ | 纯白背景 + 白色描边 | 日常聊天表情 |
| **B. 丰富场景风** | 带主题场景背景 | 节日祝福、特定主题 |
| **C. 纯色背景风** | 指定颜色纯色背景 | 品牌配色、简约风格 |

---

## 📸 效果展示

<img src="examples/mobao_01_xinnian.png" width="240" alt="新年快乐">

*输入：婴儿照片 + "马年祝福、泡泡玛特风格" → AI 自动完成全部设计和生成*

---

## 🔧 支持的 AI 服务

| API | 提供商 | 特点 | 获取方式 |
|-----|--------|------|----------|
| **Gemini** | Google | 多模态理解强 | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 火山引擎 | 国内访问稳定 | [火山引擎控制台](https://console.volcengine.com/iam/keymanage/) |
| **豆包 Seedream** 🆕 | 字节跳动 | 高分辨率、垫图功能 | [火山方舟控制台](https://console.volcengine.com/ark) |

---

## 📁 项目结构

```
Wechat-Sticker-Gen/
├── SKILL.md                    # 核心工作流定义
├── README.md                   # 本文件
├── RELEASE_NOTES.md            # 版本说明
├── scripts/
│   ├── universal_sticker_generator.py  # 主入口
│   ├── lib/                            # 模块化库
│   │   ├── config.py                   # 配置管理
│   │   ├── prompt_builder.py           # Prompt 构建
│   │   ├── api_gemini.py               # Gemini API
│   │   ├── api_jimeng.py               # 即梦 API
│   │   ├── api_doubao.py               # 豆包 API
│   │   └── image_utils.py              # 图片工具
│   └── finalize_for_wechat.py          # 微信规范转换
├── references/
│   ├── platform_specs.md               # 微信平台规范
│   ├── prompt_templates.md             # Prompt 模板
│   └── workflow_guide.md               # 执行指南
├── examples/
│   ├── stickers_example.json           # 配置示例
│   └── emotion_themes.md               # 表情主题参考
└── assets/

```

---

## 📖 设计理念

1. **用户只需表达意图** - 不需要懂 Prompt 工程，AI 自动处理
2. **一致性优先** - Character DNA 系统确保批量生成不走样
3. **确认后再生成** - 方案透明，用户满意后才批量执行
4. **规范自动适配** - 无需手动调整尺寸，一键符合微信要求

---

## 📄 许可证

[MIT](LICENSE)

---

<p align="center">Made with ❤️ for emoji lovers</p>
