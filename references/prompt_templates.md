# Prompt 模板参考

本文档包含表情包生成的核心 Prompt 模板。详细的构建逻辑已内置于 `scripts/lib/prompt_builder.py` 模块。

## 1. 参考图使用模式

| 模式 | 用户意图 | Prompt 关键词 |
|------|---------|--------------|
| **严格还原** (strict) | "我要这个形象做表情" | `EXACTLY AS SHOWN IN REFERENCE IMAGE` |
| **灵感衍生** (inspired) | "参考这个风格设计新形象" | `Inspired by the reference image style` |

## 2. Character DNA 结构

```json
{
  "role_name": "角色名称",
  "role_type": "角色定位",
  "visual_identity": {
    "head_features": "脸型/眼睛/五官",
    "hair_style": "发型/发色/发饰",
    "clothing": "服装款式/颜色",
    "props": "核心道具",
    "body": "头身比例",
    "color_palette": "配色方案"
  },
  "personality": {
    "core_personality": "核心性格词",
    "traits": "行为习惯",
    "expression_style": "exaggerated | subtle | dramatic"
  },
  "style_positioning": {
    "art_style": "画风定位",
    "vibe": "整体氛围"
  }
}
```

## 3. 背景风格

| 风格 | Prompt Suffix | 白色边框 |
|------|--------------|---------|
| **贴纸风** (sticker) | `pure white background, white contour border, vector style` | ✅ 添加 |
| **丰富背景** (rich) | `detailed background scene, soft pastel colors` | ❌ 不加 |
| **简单背景** (simple) | `simple solid [COLOR] background, minimalist` | ❌ 不加 |

## 4. 一致性锁定关键词

批量生成时自动注入：
- `IDENTICAL CHARACTER DESIGN in every image`
- `SAME FACIAL FEATURES throughout the set`
- `CONSISTENT ART STYLE across all stickers`
- `MATCHING COLOR PALETTE for visual unity`

## 5. 宣传素材要点

### Banner (横幅)
- 宽高比：`16:9` 或 `15:8`
- **严禁文字**：`ABSOLUTELY NO TEXT, NO TYPOGRAPHY`
- 要求：展示角色魅力，有故事性，视觉丰富

### Cover (封面) / Icon (图标)
- 封面：`240x240`，居中构图，纯白背景
- 图标：`50x50`，头像特写，可识别性强

## 6. 完整 Prompt 示例

**表情贴图：**
```
可爱的Q版摄影师小女孩 named '小摄',
IDENTICAL CHARACTER DESIGN in every image,
SAME FACIAL FEATURES throughout the set,
2-head-tall chibi proportions, round face with large sparkling eyes,
short brown hair with playful ahoge,
wearing pastel pink T-shirt with camera print,
mini camera as signature prop,
color palette: pink, denim blue, gold,

[EXPRESSION/ACTION]: waving hello happily with bright smile,

[STYLE]: High quality sticker illustration style,
pure white background, white contour border, vector style,
consistent bold clean rounded outlines,
soft pastel color palette,
with bold cute rounded Chinese text '你好' at the bottom.
```

---

> 📘 详细实现参见：`scripts/lib/prompt_builder.py`
