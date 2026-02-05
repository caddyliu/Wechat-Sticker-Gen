# 提示词模板库 (Prompt Templates)

本文档包含了表情包设计各阶段所需的标准 Prompt 模板、风格定义和锁定策略。

## 0. 参考图使用模式 (Reference Image Mode) 🆕

当用户提供参考图时，必须明确其使用意图，这会直接影响 Character DNA 的构建策略。

### 模式 A: 严格还原模式 (Strict Replication)

*   **用户意图**: "我要这个形象，只是做不同表情"
*   **DNA 构建策略**: 
    - 精确分析参考图的每一个视觉细节
    - 发型、眼型、服装颜色、道具必须与原图完全一致
    - Prompt 中使用 `EXACTLY AS SHOWN IN REFERENCE IMAGE` 强调还原
*   **适用场景**: 用户已有成熟IP、品牌吉祥物、真人卡通化等
*   **Prompt 增强片段**:
    ```markdown
    EXACTLY AS SHOWN IN REFERENCE IMAGE,
    maintaining identical character design, color scheme, and visual style,
    only changing expression and pose,
    ```

### 模式 B: 灵感衍生模式 (Inspired Derivation)

*   **用户意图**: "这是我喜欢的风格/感觉，帮我设计一个新形象"
*   **DNA 构建策略**:
    - 提取参考图的核心气质和关键元素
    - 基于表情包最佳实践进行优化重设计
    - 可以简化细节、调整比例、增强萌感和表现力
*   **适用场景**: 用户提供的是灵感图、风格参考、或希望"像这样但更可爱"
*   **Prompt 增强片段**:
    ```markdown
    Inspired by the reference image style and mood,
    reimagined as a cute sticker-optimized character,
    enhanced expressiveness and simplified details for emoji use,
    ```

---

## 1. 角色设计标准 (Character DNA)

在设计阶段（确认方案时），必须向用户明确展示并确认以下核心要素。这构成了 Prompt 的 **Style Prefix**。

### 1.1 基础信息 (Basic Info)

| 要素 | 描述指南 | 示例 |
| :--- | :--- | :--- |
| **[Role Name]** | 角色名称或昵称 | `小摄 (Xiao She)` |
| **[Role Type]** | 角色定位/类型 | `可爱的Q版摄影师小女孩` |

### 1.2 视觉特征 (Visual Identity)

| 要素 | 描述指南 | 示例 |
| :--- | :--- | :--- |
| **[Head Features]** | 脸型、眼睛(大小/形状/眼神)、眉毛、鼻子、嘴巴 | `round face with large sparkling eyes, small cute nose, expressive mouth` |
| **[Hair Style]** | 发型、发色、刘海、发饰 | `short brown hair with a playful ahoge on top, side-swept bangs` |
| **[Clothing]** | 服装款式、颜色、图案、细节装饰 | `wearing a pastel pink T-shirt with a small camera print, denim shorts` |
| **[Props]** | 贯穿全套的核心道具 | `mini Q-version camera hanging around the neck as signature prop` |
| **[Body]** | 头身比例、体型特征 | `2-head-tall chibi proportions, round soft body shape` |
| **[Color Palette]** | 主色调、辅助色、点缀色 | `主色: 粉色系, 辅色: 牛仔蓝, 点缀: 金色(相机)` |

### 1.3 性格设定 (Personality Profile)

| 要素 | 描述指南 | 示例 |
| :--- | :--- | :--- |
| **[Core Personality]** | 1-3个关键性格词 | `活泼开朗、好奇心强、有点小迷糊` |
| **[Traits]** | 具体行为习惯或小癖好 | `喜欢到处拍照、经常歪头卖萌、激动时会蹦跳` |
| **[Expression Style]** | 情绪表达方式 | `夸张型 - 喜怒哀乐都写在脸上，表情幅度大` |

### 1.4 整体风格定位 (Style Positioning)

| 要素 | 描述指南 | 示例 |
| :--- | :--- | :--- |
| **[Art Style]** | 画风定位 | `日系Q版、软萌可爱风` |
| **[Vibe]** | 整体氛围 | `元气满满、温馨治愈` |
| **[Target]** | 目标受众 | `年轻女性、摄影爱好者` |

### 1.5 Prompt 构建示例

将以上 DNA 整合为 Prompt Style Prefix:

```markdown
A cute chibi photographer girl named "Xiao She",
2-head-tall chibi proportions with round soft body,
round face with large sparkling eyes, small cute nose, expressive mouth,
short brown hair with a playful ahoge on top and side-swept bangs,
wearing a pastel pink T-shirt with camera print and denim shorts,
mini Q-version camera hanging around the neck as signature prop,
cheerful, curious and slightly clumsy personality,
exaggerated expressive emotions, energetic and heartwarming vibe,
```

## 2. 背景风格选项 (Background Styles)

用户必须在以下三种风格中选择其一。这将决定 Prompt 的 **Style Suffix**。

### 选项 A: 经典贴纸风 (Sticker Style) - *强烈推荐*
*   **特点**: 纯白背景，仅图案+白色描边。最经典、最干净，适合微信表情。
*   **Prompt Suffix**: `pure white background, with a white contour border for stickers, vector style, 2d, flat, die-cut sticker look`

### 选项 B: 丰富背景风 (Rich Background)
*   **特点**: 包含符合场景的背景（如房间、户外）。画面丰富，但可能分散注意力。
*   **Prompt Suffix**: `detailed background scene matching the activity, soft pastel colors, cute atmosphere, full illustration`

### 选项 C: 简单背景风 (Simple Background)
*   **特点**: 指定特定颜色的纯色背景。
*   **Prompt Suffix**: `simple solid [COLOR] background, clean look, minimalist`

## 3. 强力锁定模式 (Strong Lock Mode)

当需要确保角色在批量生成中高度一致时（推荐默认开启），使用以下模板构建 Prompt。

**Prompt 结构公式**:
> `[Character DNA Style Prefix]` + `IDENTICAL constraint` + `[Emotion/Action]` + `[Text]` + `[Style Suffix]`

**完整模板**:

```markdown
[Role Name & Type], 
IDENTICAL CHARACTER DESIGN AND FACIAL FEATURES in every shot,

[Visual Identity]:
[Body proportions],
[Head Features],
[Hair Style],
[Clothing],
[Props],
[Color Palette],

[Personality & Style]:
[Core Personality traits],
[Expression Style - 当前表情的表达方式],
[Art Style and Vibe],

[EMOTION/ACTION: 具体表情动作描述],

[STYLE/SUFFIX] High quality sticker illustration style, 
[Background Style Suffix (from above)],
consistent bold clean rounded outlines,
soft pastel color palette,
[Optional: with bold cute rounded Chinese text '[配文]' at the bottom.]
```

**一致性锁定关键词** (在批量生成时务必包含):
- `IDENTICAL CHARACTER DESIGN` - 锁定角色整体设计
- `SAME FACIAL FEATURES` - 锁定五官特征
- `CONSISTENT ART STYLE` - 锁定画风
- `MATCHING COLOR PALETTE` - 锁定配色方案

## 4. 宣传素材专用模板

### 4.1 横幅 (Banner) - 🚫 严禁文字
*   **关键约束**: `ABSOLUTELY NO TEXT, NO LETTERS, NO WORDS, NO CHARACTERS`
*   **模板**:
    ```markdown
    [Role Name] with [Head Features] and [Clothing]. 
    Multiple poses of the same character in a playful scene: [Scene Description]. 
    Background: [Detailed Background]. 
    High quality sticker illustration style matching the sticker set. 
    ABSOLUTELY NO TEXT, NO LETTERS, NO WORDS, NO CHARACTERS, NO TYPOGRAPHY, pure visual design only.
    ```
*   **宽高比**: `16:9`

### 4.2 封面 (Cover) & 图标 (Icon) - 透明背景
*   **关键约束**: `Transparent Background` (虽然 AI 生成的不一定是透明 PNG，但 Prompt 会引导其生成易于去背的纯净背景)
*   **封面模板**:
    ```markdown
    [Role Name] with [Head Features] and [Clothing]. 
    Signature cheerful pose: [Specific Pose, e.g., waving hello]. 
    STRICTLY TRANSPARENT BACKGROUND (pure white), clear silhouette, centered composition, single character.
    ```
*   **图标模板**:
    ```markdown
    [Role Name] with [Head Features]. 
    HEAD CLOSE-UP ONLY, face filling most of the frame, [Expression]. 
    STRICTLY TRANSPARENT BACKGROUND (pure white), simple composition, recognizable at small size.
    ```
