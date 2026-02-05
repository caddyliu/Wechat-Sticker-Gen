# Character DNA 结构规范

本文档定义了角色 DNA 的完整 JSON Schema，用于锁定角色一致性。

## 完整结构

```json
{
  "role_name": "角色名称",
  "role_type": "角色定位 (如: 可爱宝宝/职场丽人/萌宠猫咪)",
  
  "visual_identity": {
    "head_features": "脸型/眼睛/五官特征 (如: 圆脸、大眼睛、小鼻子、红润脸颊)",
    "hair_style": "发型/发色/发饰 (如: 柔软稀疏的婴儿发、棕色短发配发夹)",
    "clothing": "服装款式/颜色/细节 (如: 粉色连体衣、牛仔背带裤)",
    "props": "标志性道具 (如: 奶瓶、小熊玩偶、相机)",
    "body": "头身比例/体型特征 (如: 2头身Q版比例、圆润可爱)",
    "color_palette": "配色方案 (如: 粉色、奶白、淡蓝)"
  },
  
  "personality": {
    "core_personality": "核心性格词 (如: 活泼开朗/温柔体贴/调皮捣蛋)",
    "traits": "行为习惯 (如: 爱笑爱闹/安静内敛/好奇心强)",
    "quirks": "独特小癖好 (如: 吃东西时摇头晃脑/开心时拍手)",
    "emotional_range": "情绪幅度 (如: 喜怒哀乐都很明显/情绪起伏大)",
    "signature_gestures": "标志性手势 (如: 比心/嘟嘴/揉眼睛)",
    "expression_style": "表情风格: exaggerated(夸张) | subtle(含蓄) | dramatic(戏剧) | playful(俏皮)"
  },
  
  "style_positioning": {
    "art_style": "画风定位 (如: 3D皮克斯风/Q版动漫风/手绘水彩风/盲盒玩具风)",
    "vibe": "整体氛围 (如: 治愈温馨/活力四射/萌系可爱)"
  }
}
```

## 字段说明

### visual_identity (视觉特征)
| 字段 | 必填 | 说明 |
|------|------|------|
| head_features | ✅ | 面部特征，影响角色辨识度 |
| hair_style | ✅ | 发型是重要的识别特征 |
| clothing | ✅ | 统一的服装保持一致性 |
| props | 可选 | 标志性道具增加角色特色 |
| body | ✅ | 头身比例决定整体风格 |
| color_palette | 可选 | 统一配色增强视觉一致性 |

### personality (性格设定)
| 字段 | 必填 | 说明 |
|------|------|------|
| core_personality | ✅ | 核心性格，影响所有动作设计 |
| traits | 可选 | 行为习惯，丰富角色细节 |
| quirks | 可选 | 小癖好，增加个性化 |
| emotional_range | 可选 | 情绪表达幅度 |
| signature_gestures | 可选 | 标志性动作 |
| expression_style | ✅ | 影响表情夸张程度 |

### style_positioning (风格定位)
| 字段 | 必填 | 说明 |
|------|------|------|
| art_style | ✅ | 画风，如 3D/2D/手绘 |
| vibe | 可选 | 整体氛围感 |

## 示例：墨宝 (Mobao)

```json
{
  "role_name": "Mobao",
  "role_type": "Cute Baby",
  "visual_identity": {
    "head_features": "Smooth round face, large glossy round eyes, small button nose, rosy cheeks",
    "hair_style": "Soft sparse baby hair, slightly messy and adorable",
    "clothing": "Pastel colored onesie or comfortable baby outfit",
    "props": "Milk bottle, stuffed toy, blanket",
    "body": "Chibi proportions (2-head-tall), rounded 3D forms, soft skin texture",
    "color_palette": "Warm pastels: pink, cream, soft yellow, baby blue"
  },
  "personality": {
    "core_personality": "Happy, energetic, adorable",
    "traits": "Curious about everything, loves to explore",
    "quirks": "Tilts head when confused, claps when excited",
    "emotional_range": "Very expressive, emotions clearly visible",
    "signature_gestures": "Waving, reaching out for hugs, rubbing eyes when sleepy",
    "expression_style": "exaggerated"
  },
  "style_positioning": {
    "art_style": "3D Pixar Animation Style, High Quality Render",
    "vibe": "Joyful, Heartwarming, Premium"
  }
}
```
