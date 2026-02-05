# 🎨 Wechat-Sticker-Gen

**专业的微信表情包制作 AI 技能** —— 通过八阶段标准工作流，从需求捕获到批量生成，一站式产出符合微信规范的完整表情包套装。

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🤖 **多 API 支持** | Google Gemini / 即梦 AI (火山引擎) |
| 🎯 **Character DNA** | 角色基因系统，确保批量生成形象一致 |
| 🖼️ **三种背景风格** | 经典贴纸风 / 丰富场景风 / 纯色背景风 |
| 📦 **一键批量生成** | 支持 16/24 张标准套装 + Banner/Cover/Icon |
| ✅ **微信规范适配** | 自动转换为 240×240 / 750×400 / 50×50 尺寸 |

---

## 📅 八阶段标准工作流

```
第0阶段 → 第1阶段 → 第2阶段 → 第3阶段 → 第4阶段 → 第5阶段 → 第6阶段 → 第7阶段
   ↓         ↓         ↓         ↓         ↓         ↓         ↓         ↓
 API配置   需求捕获   方案设计   确认方案   预览迭代   批量生成   宣传素材   标准化交付
```

| 阶段 | 目标 |
|------|------|
| **0. API 配置** | 选择并配置 AI 服务（Gemini / 即梦），首次运行一次即可 |
| **1. 需求捕获** | 获取参考图、选择背景风格、确定表情数量 |
| **2. 方案设计** | AI 设计完整 Character DNA（五官/发型/服装/配色/性格） |
| **3. 确认方案** | 🛑 向用户呈现方案，获得明确确认后方可继续 |
| **4. 预览迭代** | 生成单张样图，微调 Prompt 直到满意 |
| **5. 批量生成** | 启用强力锁定模式，一键生成 16/24 张表情 |
| **6. 宣传素材** | 生成 Banner (750×400, 禁止文字) / Cover / Icon |
| **7. 标准化交付** | 转换为微信规范尺寸，验收输出 |

---

## 🚀 快速开始

### 1️⃣ 安装依赖

```bash
pip install Pillow aiohttp
```

### 2️⃣ 配置 API

```bash
cd scripts
python3 universal_sticker_generator.py --setup
```

### 3️⃣ 准备角色配置 (`stickers.json`)

```json
{
  "character_dna": {
    "role_name": "墨宝",
    "role_type": "3D泡泡玛特风格可爱婴儿",
    "visual_identity": {
      "head_features": "round chubby face with large sparkling eyes",
      "clothing": "red sweater, gray overalls",
      "body": "2.5-head-tall chibi proportions"
    },
    "style_positioning": {
      "art_style": "3D POP MART vinyl figure style",
      "vibe": "fresh and cute"
    }
  },
  "background_style": "rich",
  "prompts": [
    { "name": "01_hello", "prompt": "waving hello happily", "text": "你好" }
  ]
}
```

### 4️⃣ 批量生成

```bash
python3 universal_sticker_generator.py \
  --config stickers.json \
  --reference reference.png \
  --output-dir output
```

### 5️⃣ 标准化处理

```bash
python3 finalize_for_wechat.py \
  --input-dir output \
  --output-dir output_final \
  --remove-bg  # 贴纸风需要去背，场景风不加此参数
```

---

## 🎨 背景风格选项

| 风格 | 效果 | Prompt 关键词 | 后处理 |
|------|------|---------------|--------|
| **A. 经典贴纸风** ⭐ | 纯白背景 + 白色描边 | `pure white background, die-cut sticker look` | 需 `--remove-bg` |
| **B. 丰富场景风** | 带场景背景 | `detailed background scene, full illustration` | 保留背景 |
| **C. 纯色背景风** | 指定颜色背景 | `simple solid [COLOR] background` | 保留背景 |

---

## 📸 效果展示

<img src="examples/mobao_01_xinnian.png" width="240" alt="新年快乐">

*墨宝马年祝福系列 - 3D 泡泡玛特风格*

---

## 🔧 API 配置

| API | 提供商 | 获取方式 |
|-----|--------|----------|
| **Gemini** | Google | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 火山引擎 | [火山引擎控制台](https://console.volcengine.com/iam/keymanage/) |

---

## 📁 项目结构

```
Wechat-Sticker-Gen/
├── SKILL.md                 # 技能定义文档
├── scripts/                 # 核心脚本
│   ├── universal_sticker_generator.py  # 通用生成器
│   ├── gemini_image_generator.py       # Gemini 专用
│   └── finalize_for_wechat.py          # 微信标准化
├── references/              # 参考文档
│   ├── workflow_guide.md    # 执行指南
│   ├── prompt_templates.md  # Prompt 模板库
│   └── platform_specs.md    # 微信规范
└── examples/                # 示例图片
```

---

## 📖 核心原则

1. **Preview First** - 预览满意后再批量生成
2. **Explicit Design** - 先用文字定清 Character DNA，再动手生成
3. **Standard Pipeline** - 始终遵循 `生成原图 → 标准化处理` 两阶段流程
4. **No Text in Banner** - 横幅严禁文字

---

## 📄 许可证

[MIT](LICENSE)

---

<p align="center">Made with ❤️ for emoji lovers</p>
