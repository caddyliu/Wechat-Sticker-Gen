# 🎨 Wechat-Sticker-Gen

专业的微信表情包制作工具，通过 AI 图片生成服务，帮助您从需求捕获到最终批量生成全套符合微信规范的表情包。

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## ✨ 特性

- 🤖 **多 API 支持** - 支持 Google Gemini、即梦 AI (火山引擎) 等主流 AI 图片生成服务
- 🎯 **Character DNA 系统** - 确保批量生成角色形象高度一致
- 📦 **一键批量生成** - 支持 16/24 张标准微信表情包批量产出
- 🖼️ **自动标准化** - 自动生成符合微信规范的 240x240/750x400/50x50 尺寸
- 🎨 **丰富背景风格** - 经典贴纸风、丰富场景风、纯色背景风可选
- 📋 **八阶段工作流** - 从需求到交付的标准化流程

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install Pillow aiohttp
```

### 2. 配置 API

```bash
cd scripts
python3 universal_sticker_generator.py --setup
```

或手动创建配置文件 `sticker_workspace/.sticker_config.json`：

```json
{
    "default_api": "gemini",
    "gemini": {
        "api_key": "your-gemini-api-key"
    }
}
```

### 3. 准备配置文件

创建 `stickers.json`：

```json
{
  "character_dna": {
    "role_name": "墨宝",
    "role_type": "3D泡泡玛特风格可爱婴儿",
    "visual_identity": {
      "head_features": "round chubby baby face with large sparkling POP MART style eyes",
      "hair_style": "wearing a gray and white checkered newsboy cap",
      "clothing": "red turtleneck sweater, gray knitted overalls",
      "body": "2.5-head-tall chibi proportions",
      "color_palette": "festive red, warm skin tone, gray, gold"
    },
    "personality": {
      "core_personality": "cute and healing, lively and lovely",
      "expression_style": "exaggerated"
    },
    "style_positioning": {
      "art_style": "3D POP MART vinyl figure style",
      "vibe": "fresh and cute, festive and warm"
    }
  },
  "background_style": "rich",
  "prompts": [
    {
      "name": "01_xinnian",
      "prompt": "hands-together New Year greeting gesture with slight bow, bright joyful smile",
      "text": "新年快乐"
    }
  ]
}
```

### 4. 批量生成

```bash
python3 universal_sticker_generator.py \
  --config stickers.json \
  --reference reference.png \
  --output-dir output
```

### 5. 标准化处理

```bash
python3 finalize_for_wechat.py \
  --input-dir output \
  --output-dir output_final
```

---

## 📁 项目结构

```
Wechat-Sticker-Gen/
├── SKILL.md                    # 技能主文档
├── README.md                   # 本文件
├── references/                 # 参考资料
│   ├── workflow_guide.md       # 详细执行指南
│   ├── prompt_templates.md     # Prompt 模板库
│   ├── platform_specs.md       # 微信规范说明
│   └── stickers_example.json   # 完整配置示例
├── scripts/                    # 核心脚本
│   ├── universal_sticker_generator.py  # 通用生成器
│   ├── gemini_image_generator.py       # Gemini 专用
│   ├── finalize_for_wechat.py          # 微信标准化
│   └── README.md
└── assets/                     # 模板资源
```

---

## 🎨 使用场景

| 场景 | 描述 |
|------|------|
| 🧧 节日祝福 | 春节、中秋、圣诞等节日主题表情包 |
| 🐲 IP形象 | 为品牌/个人打造专属卡通形象表情包 |
| 👶 真人卡通化 | 将照片转换为可爱卡通风格 |
| 🐾 宠物表情包 | 为宠物制作专属表情包 |
| 💼 职场系列 | 打工人、程序员等主题表情 |

---

## 📸 效果展示

### 墨宝马年祝福系列

![新年快乐](examples/mobao_01_xinnian.png)
*3D 泡泡玛特风格，清新可爱*

---

## 🔧 API 支持

| API | 提供商 | 特点 | 获取方式 |
|-----|--------|------|----------|
| **Gemini** | Google | 高质量图片生成，支持参考图 | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 火山引擎 | 国内访问快，支持中文提示词 | [火山引擎控制台](https://console.volcengine.com/iam/keymanage/) |

---

## 📖 文档

- [执行指南](references/workflow_guide.md) - 详细的使用教程
- [Prompt 模板](references/prompt_templates.md) - Character DNA 和风格模板
- [平台规范](references/platform_specs.md) - 微信表情包规范详解

---

## 🛠️ 开发计划

- [x] 多 API 支持
- [x] Character DNA 系统
- [x] 批量生成功能
- [x] 微信标准化处理
- [ ] Web UI 界面
- [ ] 更多 AI 模型支持
- [ ] 自动配文功能

---

## 🤝 贡献

欢迎提交 Issue 和 PR！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## 📄 许可证

本项目采用 [MIT](LICENSE) 许可证。

---

## 🙏 致谢

- 感谢 Google Gemini 提供的高质量图片生成能力
- 感谢字节跳动即梦 AI 提供的国内服务支持

---

<p align="center">
  Made with ❤️ for emoji lovers
</p>
