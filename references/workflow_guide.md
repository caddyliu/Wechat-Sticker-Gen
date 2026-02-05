# 执行指南

## 1. 脚本结构

```
scripts/
├── universal_sticker_generator.py  # 主入口（精简版）
├── lib/                            # 模块化库
│   ├── config.py                   # 配置管理
│   ├── prompt_builder.py           # Prompt 构建
│   ├── api_gemini.py               # Gemini API
│   ├── api_jimeng.py               # 即梦 API
│   ├── api_doubao.py               # 豆包 API
│   └── image_utils.py              # 图片工具
└── finalize_for_wechat.py          # 微信规范转换
```

## 2. 快速开始

```bash
# 1. 首次配置 API
python universal_sticker_generator.py --setup

# 2. 单张生成
python universal_sticker_generator.py --prompt "可爱猫咪" --output "cat.png"

# 3. 批量生成
python universal_sticker_generator.py --config stickers.json --output-dir output

# 4. 转换为微信规范
python finalize_for_wechat.py --input-dir output --output-dir final --remove-bg
```

## 3. 批量配置文件 (stickers.json)

```json
{
  "character_dna": {
    "role_name": "小摄",
    "role_type": "可爱的Q版摄影师",
    "visual_identity": { ... },
    "personality": { ... },
    "style_positioning": { ... }
  },
  "background_style": "sticker",
  "reference_mode": "strict",
  "prompts": [
    {"name": "01_hello", "prompt": "waving hello happily", "text": "你好"},
    {"name": "02_happy", "prompt": "jumping with joy", "text": "开心"}
  ]
}
```

## 4. ⚠️ 执行规范 [CRITICAL]

**🚨 核心原则：单一任务执行，禁止并行**

| 规则 | 说明 |
|------|------|
| **单终端单命令** | 只启动一个进程运行生成命令 |
| **同步等待** | 前台执行，等待 `🎉 完成!` |
| **禁止轮询** | 不要用 `ls`/`sleep` 检查进度 |

**✅ 正确做法：**
```bash
python universal_sticker_generator.py --config stickers.json --output-dir output
# 等待看到 "🎉 完成!" 再进行下一步
```

**❌ 禁止做法：**
```bash
nohup python ... &                    # 后台执行
python ... & sleep 10 && ls output/   # 轮询检查
python --config a.json & python --config b.json &  # 并行
```

## 5. 支持的 API

| API | 提供商 | 配置 |
|-----|--------|------|
| `gemini` | Google | `GEMINI_API_KEY` |
| `jimeng` | 火山引擎 | `JIMENG_AK`, `JIMENG_SK` |
| `doubao` | 火山方舟 | `DOUBAO_API_KEY` |

配置存储在：`sticker_workspace/.sticker_config.json`

## 6. 文件名格式

所有输出自动添加时间戳，避免覆盖：

- 单张：`output_20260205_143052_a1b2c3.png`
- 批量：`01_hello_20260205_143052.png`
- 报告：`generation_report_20260205_143052.json`

## 7. 常用命令参考

```bash
# 查看配置
python universal_sticker_generator.py --show-config

# 列出 API
python universal_sticker_generator.py --list-apis

# 临时切换 API
python universal_sticker_generator.py --api jimeng --prompt "..."

# 跳过已存在文件
python universal_sticker_generator.py --config x.json --skip-existing

# 强制重新生成
python universal_sticker_generator.py --config x.json --force
```

---

> 📘 详细 API 文档：见各 `lib/api_*.py` 模块
