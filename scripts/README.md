# 表情包生成工具集

使用多种 AI API 服务生成表情包图片，支持传入参考图片进行形象还原。

## 🔌 支持的 API 服务

| API | 提供商 | 说明 | 获取 Key |
|-----|--------|------|----------|
| **Gemini** | Google | 高质量图片生成，支持参考图 | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 字节跳动/火山引擎 | 国内访问快，支持中文提示词 | [火山引擎控制台](https://console.volcengine.com/iam/keymanage/) |

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install aiohttp Pillow
```

### 2. 首次配置 API（只需一次）

运行配置向导，选择 API 并输入密钥：

```bash
python universal_sticker_generator.py --setup
```

配置会保存到 `sticker_workspace/.sticker_config.json`（**不在 skill 包内，避免密钥泄露**）。

### 3. 生成图片

配置完成后，后续使用**无需再次指定 API**：

```bash
# 自动使用已配置的默认 API
python universal_sticker_generator.py --prompt "A cute chibi cat" --output "cat.png"
```

## 📁 配置文件说明

配置保存在项目本地，**不会包含在 skill 包内**：

```
sticker_workspace/
├── .sticker_config.json    # ← API 配置（自动添加到 .gitignore）
├── reference/
└── output/
```

配置文件内容示例：
```json
{
  "default_api": "gemini",
  "gemini": {
    "api_key": "your-api-key"
  },
  "jimeng": {
    "ak": "your-access-key",
    "sk": "your-secret-key"
  }
}
```

### 查看当前配置

```bash
python universal_sticker_generator.py --show-config
```

### 切换默认 API

```bash
python universal_sticker_generator.py --setup
# 选择新的 API 即可
```

## 📖 命令参数

| 参数 | 简写 | 说明 |
|------|-----|------|
| `--setup` | | 配置 API（交互式，只需运行一次） |
| `--show-config` | | 显示当前配置状态 |
| `--api` | `-a` | 临时指定 API（不修改已保存的配置） |
| `--prompt` | `-p` | 图片生成提示词 |
| `--reference` | `-r` | 参考图片路径 |
| `--output` | `-o` | 输出文件路径 |
| `--config` | `-c` | 批量生成配置文件 (JSON) |
| `--output-dir` | `-d` | 批量输出目录 |
| `--list-apis` | | 列出支持的 API |

## 🎨 使用示例

### 单张生成

```bash
# 使用默认 API（已配置）
python universal_sticker_generator.py \
  --prompt "A cute chibi baby character, happy expression" \
  --output "preview.png"

# 临时使用其他 API
python universal_sticker_generator.py \
  --api jimeng \
  --prompt "可爱的Q版宝宝，开心表情" \
  --output "preview.png"
```

### 带参考图生成

```bash
python universal_sticker_generator.py \
  --prompt "A cute chibi baby character matching the reference" \
  --reference "baby_photo.png" \
  --output "preview.png"
```

### 批量生成

```bash
python universal_sticker_generator.py \
  --config stickers.json \
  --reference "baby_photo.png"
```

## 🆕 文件名唯一性

为避免新生成的图片覆盖已有文件，脚本自动添加时间戳：

| 场景 | 文件名格式 | 示例 |
|------|-----------|------|
| 单张生成 | `{name}_{timestamp}_{uuid}.png` | `output_20260205_143052_a1b2c3.png` |
| 批量生成 | `{name}_{batch_timestamp}.png` | `01_happy_20260205_143052.png` |

## 🚀 两阶段工作流（推荐）

```bash
# 阶段一：生成高质量原始图片
python universal_sticker_generator.py \
  --config stickers.json \
  --reference "reference/baby.jpg" \
  --output-dir "output"

# 阶段二：批量转换为微信规范尺寸
python finalize_for_wechat.py \
  --input-dir "output" \
  --output-dir "output_final"
```

## ⚠️ 注意事项

1. **配置安全**: API 密钥保存在 `sticker_workspace/.sticker_config.json`，已自动添加到 `.gitignore`
2. **API 限制**: 请注意各 API 的调用频率限制
3. **并发数**: 批量生成时建议 `--max-concurrent 1`
4. **网络**: Gemini 需要访问 Google API，即梦可在国内直接访问
