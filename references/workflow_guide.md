# 执行与脚本指南 (Workflow Guide)

本文档详细说明了如何使用 `scripts/` 目录下的 Python 脚本来执行表情包的生成和处理任务。

## 1. 脚本目录位置
```
skill/emoji-sticker-designer/scripts/
```
所有命令建议在此目录下执行。

## 2. 核心脚本说明

### 2.1 `universal_sticker_generator.py` (通用图片生成) ⭐ 推荐

**支持多 API 服务的统一生成脚本，内置 Character DNA 一致性控制系统。**

#### 核心特性 🆕

- **Character DNA 支持**: 自动注入角色设计信息，确保批量生成的一致性
- **一致性锁定**: 内置多重一致性约束关键词
- **智能 Prompt 构建**: 自动整合角色信息、动作描述、背景风格

#### 支持的 API 服务

| API | 提供商 | 环境变量 | 配置文件 |
|-----|--------|---------|---------|
| `gemini` | Google | `GEMINI_API_KEY` | `~/.config/gemini/api_key` |
| `jimeng` | 火山引擎 | `JIMENG_AK`, `JIMENG_SK` | `~/.config/jimeng/credentials` |

#### 主要参数

| 参数 | 说明 |
|------|------|
| `--setup` | 交互式配置向导（推荐首次使用） |
| `--show-config` | 显示当前配置状态 |
| `--api / -a` | 临时指定 API: `gemini` 或 `jimeng` |
| `--prompt / -p` | 提示词 |
| `--reference / -r` | 参考图片路径 |
| `--output / -o` | 单张输出路径 |
| `--config / -c` | 批量生成配置文件 (JSON，支持 Character DNA) |
| `--output-dir` | 批量输出目录 |

#### 文件名唯一性

**脚本自动为生成的图片添加时间戳，确保不会覆盖已有文件：**

- 单张生成: `output_20260205_143052_a1b2c3.png`
- 批量生成: `01_happy_20260205_143052.png`

#### API 配置方式

**方式一：交互式配置（推荐）**
```bash
python universal_sticker_generator.py --interactive
```

**方式二：环境变量**
```bash
# Gemini
export GEMINI_API_KEY='your-api-key'

# 即梦
export JIMENG_AK='your-access-key'
export JIMENG_SK='your-secret-key'
```

**方式三：配置文件**
```bash
# Gemini: ~/.config/gemini/api_key
echo 'your-api-key' > ~/.config/gemini/api_key

# 即梦: ~/.config/jimeng/credentials
echo '{"ak": "your-ak", "sk": "your-sk"}' > ~/.config/jimeng/credentials
```

**方式四：命令行参数**
```bash
python universal_sticker_generator.py --api gemini --api-key 'your-key' --prompt "..."
python universal_sticker_generator.py --api jimeng --jimeng-ak 'ak' --jimeng-sk 'sk' --prompt "..."
```

### 2.2 `gemini_image_generator.py` (Gemini 专用 - 旧版)

仅支持 Gemini API 的生成脚本，保留用于兼容性。**建议使用 `universal_sticker_generator.py` 替代。**

### 2.3 `finalize_for_wechat.py` (标准化转换)
用于将原始大图批量转换为符合微信规范的成品。

*   **功能**:
    *   **Downsampling**: 高质量缩小到 240/750/50 像素。
    *   **Format**: 转为 PNG。
    *   **Background Removal** (可选): 去除白色背景。

*   **主要参数**:
    *   `--input-dir`: 原始图片目录。
    *   `--output-dir`: 成品输出目录。
    *   `--remove-bg`: **[重要]** 开启自动去背（适用于“经典贴纸风”）。若不加此参数，则保留原背景（适用于“丰富场景风”）。

## 3. 标准操作流程 (Standard SOP)

### 步骤 0: API 配置 🔑 [首次运行一次即可]

首次使用时，运行配置向导：
```bash
python universal_sticker_generator.py --setup
```

配置会保存到 `sticker_workspace/.sticker_config.json`（**不在 skill 包内**），后续使用无需重复配置。

**查看当前配置：**
```bash
python universal_sticker_generator.py --show-config
```

### 步骤 1: 准备项目目录
确保在 `sticker_workspace` 下创建了任务文件夹：
```bash
mkdir -p sticker_workspace/[task_name]/reference
mkdir -p sticker_workspace/[task_name]/output
```

### 步骤 2: 单张预览 (Preview)

**使用已配置的默认 API（无需指定 --api）：**
```bash
python universal_sticker_generator.py \
  --prompt "[Prompt Template]" \
  --reference "reference/ref.png" \
  --output "output/preview_01.png"
```

**临时使用其他 API：**
```bash
python universal_sticker_generator.py \
  --api jimeng \
  --prompt "[Prompt Template]" \
  --reference "reference/ref.png" \
  --output "output/preview_01.png"
```

> **注意**: 输出文件名会自动添加时间戳，如 `preview_01_20260205_143052_a1b2c3.png`

### 步骤 3: 批量生成 (Batch Generation) 🆕 支持 Character DNA

**配置文件格式 (stickers.json):**

```json
{
  "character_dna": {
    "role_name": "小摄",
    "role_type": "可爱的Q版摄影师小女孩",
    "visual_identity": {
      "head_features": "round face with large sparkling eyes, small cute nose",
      "hair_style": "short brown hair with playful ahoge, side-swept bangs",
      "clothing": "pastel pink T-shirt with camera print, denim shorts",
      "props": "mini camera hanging around neck",
      "body": "2-head-tall chibi proportions, round soft body",
      "color_palette": "pink, denim blue, gold accents"
    },
    "personality": {
      "core_personality": "cheerful, curious, slightly clumsy",
      "traits": "loves taking photos, often tilts head cutely",
      "expression_style": "exaggerated"
    },
    "style_positioning": {
      "art_style": "Japanese chibi, soft cute style",
      "vibe": "energetic and heartwarming"
    }
  },
  "background_style": "sticker",
  "reference_mode": "strict",
  "prompts": [
    {
      "name": "01_hello",
      "prompt": "waving hello happily with bright smile",
      "text": "你好"
    },
    {
      "name": "02_happy",
      "prompt": "jumping with joy, arms raised in celebration",
      "text": "开心"
    },
    {
      "name": "03_sad",
      "prompt": "looking down with teary eyes, slightly pouting",
      "text": "难过"
    }
  ]
}
```

**配置字段说明:**

| 字段 | 说明 | 可选值 |
|------|------|--------|
| `character_dna` | 角色 DNA 完整配置 | 见上方示例 |
| `background_style` | 背景风格 | `sticker`, `rich`, `simple`, `simple_pink` 等 |
| `reference_mode` | 参考图使用模式 | `strict`(严格还原), `inspired`(灵感衍生) |
| `prompts[].name` | 任务名称（用于文件命名） | 字符串 |
| `prompts[].prompt` | 表情动作描述 | 字符串 |
| `prompts[].text` | 配文（可选） | 中文字符串 |
| `prompts[].image_type` | 图片类型（可选） | `sticker`, `banner`, `cover`, `icon` |

**执行批量生成：**
```bash
python universal_sticker_generator.py \
  --config stickers.json \
  --reference "reference/ref.png" \
  --output-dir "output" \
  --max-concurrent 1
```

**一致性保证机制：**

脚本会自动执行以下操作：
1. 将 Character DNA 注入到每个 Prompt 中
2. 添加一致性锁定关键词（`IDENTICAL CHARACTER DESIGN`, `SAME FACIAL FEATURES` 等）
3. 统一应用背景风格和配色方案
4. 生成报告中记录完整的 DNA 配置供后续参考

> **注意**: 每个文件名会自动添加批次时间戳，如 `01_hello_20260205_143052.png`

### 步骤 4: 标准化处理 (Finalization) - **不可省略**

**场景 A: 经典贴纸风 (需去背)**
```bash
python finalize_for_wechat.py \
  --input-dir "output" \
  --output-dir "output_final" \
  --remove-bg
```

**场景 B: 场景/纯色背景 (不需去背)**
```bash
python finalize_for_wechat.py \
  --input-dir "output" \
  --output-dir "output_final"
```

### 步骤 5: 验证
检查 `output_final` 中的文件：
*   Banner 是否为 750x400？
*   Stickers/Cover 是否为 240x240？
*   Icon 是否为 50x50？

---

## 4. 文件名唯一性说明 🆕

为避免重复生成时覆盖已有文件，脚本自动为所有输出文件添加唯一标识：

| 场景 | 文件名格式 | 示例 |
|------|-----------|------|
| 单张生成 | `{name}_{timestamp}_{uuid}.png` | `output_20260205_143052_a1b2c3.png` |
| 批量生成 | `{name}_{batch_timestamp}.png` | `01_happy_20260205_143052.png` |
| 生成报告 | `generation_report_{timestamp}.json` | `generation_report_20260205_143052.json` |

**时间戳格式**: `YYYYMMDD_HHMMSS`

---

## 5. API 获取指南

### Gemini API Key
1. 访问 [Google AI Studio](https://aistudio.google.com/app/apikey)
2. 登录 Google 账号
3. 点击 "Create API Key"
4. 复制生成的 Key

### 即梦 API (火山引擎)
1. 访问 [火山引擎控制台](https://console.volcengine.com/)
2. 注册/登录账号
3. 进入 "访问控制" -> "密钥管理"
4. 创建 Access Key，记录 AK 和 SK
5. 开通 "即梦 AI" 服务

---

## 6. 常见问题

### Q: 如何切换 API 服务？
A: 使用 `--api` 参数指定，或运行 `--interactive` 重新配置。

### Q: 为什么生成的文件名多了时间戳？
A: 这是新功能，用于避免重复生成时覆盖已有文件。如果需要固定文件名，可以在生成后手动重命名。

### Q: 即梦 API 返回签名错误？
A: 请检查 AK/SK 是否正确，以及系统时间是否准确（签名依赖时间戳）。
