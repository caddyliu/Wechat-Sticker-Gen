# 表情包配置文件 (stickers.json) 规范

本文档定义了批量生成配置文件的完整结构。

## 配置文件结构

```json
{
  "character_dna": { ... },
  "background_style": "sticker | rich | simple",
  "reference_mode": "strict | inspired",
  "output_dir": "/path/to/output",
  "prompts": [ ... ]
}
```

## 字段说明

### 顶层配置

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| character_dna | Object | ✅ | 角色 DNA，见 `character_dna_schema.md` |
| background_style | String | 可选 | 背景风格，默认 `sticker` |
| reference_mode | String | 可选 | 参考图模式，默认 `strict` |
| output_dir | String | 可选 | 输出目录，默认 `sticker/` |
| prompts | Array | ✅ | 表情列表 |

### prompts 数组元素

支持两种模式：

#### 模式1：Full Prompt（推荐）

```json
{
  "id": "01",
  "name": "01_hello",
  "full_prompt": "The baby is enthusiastically waving one chubby hand high in the air while the other hand rests on the hip, body slightly leaning forward with excitement. Bright genuine smile showing tiny teeth, eyebrows raised in delight. Soft bouncy hair with a small tuft sticking up playfully.",
  "text": "嗨~",
  "mood": "positive"
}
```

| 字段 | 必填 | 说明 |
|------|------|------|
| id | 可选 | 序号 |
| name | ✅ | 文件名前缀 |
| full_prompt | ✅ | 大模型生成的详细场景描述 |
| text | 可选 | 配文/标语 |
| mood | 可选 | 情绪标签 |

#### 模式2：Action（兼容旧版）

```json
{
  "name": "01_hello",
  "action": "Waving hand enthusiastically with a big smile",
  "text": "嗨~"
}
```

| 字段 | 必填 | 说明 |
|------|------|------|
| name | ✅ | 文件名前缀 |
| action | ✅ | 简短动作描述 |
| text | 可选 | 配文/标语。⚠️ **重要**：如需图中有字，必须填写此字段 |

## 📝 关于文字生成 (Text Generation)

如果不填写 `text` 字段，生成的图片将**没有文字**（即使 `name` 或 `theme` 包含文字含义）。

如需在表情包中包含文字（如“早安”、“谢谢”），**必须**遵循以下规则：
1. **显式使用 `text` 字段**（推荐）：脚本会自动构建高质量的文字生成指令。
   - 示例：`"text": "早安"`
2. **在 `full_prompt` 中手动包含**：如果需要更精细的控制。
   - 示例：`... holding a sign that says 'Good Morning' ...`

> ❌ **常见错误**：仅定义文件名 `01_hello` 或备注 `theme: "问好"`，但忘记填写 `text` 字段，导致生成无字图片。

## Prompt 自动注入机制

使用 `full_prompt` 模式时，脚本会自动组装最终 Prompt：

```
[Character DNA 描述]          ← 自动注入，锁定角色一致性
[一致性关键词]                ← 自动注入
[Full Prompt 场景描述]        ← 你写的内容
[贴纸风格约束]               ← 自动注入（当 background_style=sticker）
[配文]                       ← 自动注入
```

## 背景风格

| 风格 | 说明 | 特殊约束 |
|------|------|----------|
| `sticker` | 贴纸风格 | 纯白背景 + 单人 |
| `rich` | 丰富背景 | 无限制 |
| `simple` | 简单纯色背景 | 无限制 |
| `simple_pink` | 粉色背景 | 无限制 |
| `simple_blue` | 蓝色背景 | 无限制 |
| `simple_yellow` | 黄色背景 | 无限制 |

## 完整示例

```json
{
  "character_dna": {
    "role_name": "Mobao",
    "role_type": "Cute Baby",
    "visual_identity": {
      "head_features": "Smooth round face, large glossy round eyes, small button nose, rosy cheeks",
      "hair_style": "Soft sparse baby hair",
      "clothing": "Pastel colored onesie",
      "body": "Chibi proportions, rounded 3D forms"
    },
    "personality": {
      "core_personality": "Happy, energetic, adorable",
      "expression_style": "exaggerated"
    },
    "style_positioning": {
      "art_style": "3D Pixar Animation Style",
      "vibe": "Joyful, Heartwarming"
    }
  },
  "background_style": "sticker",
  "reference_mode": "strict",
  "output_dir": "/path/to/mobao_stickers",
  "prompts": [
    {
      "name": "01_hello",
      "full_prompt": "The baby is enthusiastically waving one chubby hand high in the air while the other hand rests on the hip. Bright genuine smile showing tiny teeth, eyebrows raised in delight.",
      "text": "嗨~"
    },
    {
      "name": "02_love",
      "full_prompt": "The baby making a heart shape with both chubby hands above the head, eyes sparkling with love, slight blush on cheeks, leaning forward adorably.",
      "text": "爱你哟"
    }
  ]
}
```
