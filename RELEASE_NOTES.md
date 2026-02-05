# 发布说明

## v1.0.0 (2025-02-05)

### 🎉 首次发布

Wechat-Sticker-Gen 是一个专业的微信表情包制作工具，支持通过 AI 图片生成服务快速创建高质量表情包。

### ✨ 主要功能

- **多 API 支持**: Google Gemini、即梦 AI (火山引擎)
- **Character DNA 系统**: 确保角色批量生成一致性
- **八阶段工作流**: 从需求到交付的完整流程
- **微信规范支持**: 自动生成 240x240/750x400/50x50 标准尺寸
- **三种背景风格**: 经典贴纸风、丰富场景风、纯色背景风

### 📦 文件清单

```
emoji-sticker-designer/
├── README.md              # 项目介绍
├── LICENSE                # MIT 许可证
├── CONTRIBUTING.md        # 贡献指南
├── SKILL.md              # 技能文档
├── .gitignore            # Git 忽略配置
├── RELEASE_NOTES.md      # 发布说明
├── references/           # 参考资料
│   ├── workflow_guide.md
│   ├── prompt_templates.md
│   ├── platform_specs.md
│   └── stickers_example.json
├── scripts/              # 核心脚本
│   ├── universal_sticker_generator.py
│   ├── gemini_image_generator.py
│   └── finalize_for_wechat.py
├── examples/             # 示例图片
│   └── mobao_*.png
├── .github/              # GitHub 配置
│   ├── workflows/
│   └── ISSUE_TEMPLATE/
└── assets/               # 模板资源
```

### 🚀 快速开始

1. 解压文件
2. 安装依赖: `pip install Pillow aiohttp`
3. 配置 API: `python3 scripts/universal_sticker_generator.py --setup`
4. 运行生成: `python3 scripts/universal_sticker_generator.py --config stickers.json`

### 🙏 致谢

感谢所有测试和反馈的用户！

---

## 后续计划

- [ ] Web UI 界面
- [ ] 更多 AI 模型支持 (DALL-E, Midjourney API)
- [ ] 自动配文功能
- [ ] 表情包商店一键上传

---

**完整文档**: [README.md](README.md)  
