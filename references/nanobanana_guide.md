# Nanobanana 图片生成指南

## 工具概述

**nanobanana** 是用于生成表情包图片的 MCP 工具。通过精确的 Prompt 构建，可以生成高质量的表情包素材。

## 调用方式

```
工具名: mcp__nanobanana__generate_image

参数:
  - prompt: string (必填) - 图片描述，使用英文
  - aspect_ratio: string (必填) - 宽高比
  - style: string (可选) - 风格预设
```

## 宽高比设置

| 用途 | aspect_ratio | 对应尺寸 |
|-----|-------------|---------|
| 表情图片 | "1:1" | 240x240 px |
| 封面 | "1:1" | 240x240 px |
| 图标 | "1:1" | 50x50 px |
| 横幅 | "15:8" | 750x400 px |

---

## Prompt 构建指南

### 基础结构

```
[主体描述] + [表情/动作] + [特效] + [配文指令] + [风格/技术参数]
```

### 主体描述要素

1. **体型特征**
   - round, chubby, fluffy, slim, small
   - chibi proportions, big head small body

2. **角色类型**
   - cat, dog, rabbit, bear, panda
   - little girl, little boy, creature

3. **颜色描述**
   - orange fur, white belly, pink ears
   - pastel colors, bright colors

4. **五官特征**
   - big round eyes, sparkling eyes, small nose
   - cute mouth, pointed ears, whiskers

5. **服饰配件**
   - wearing a bow tie, with a hat
   - holding a heart, carrying a bag

### 表情情绪词汇

```
开心: happy, joyful, laughing, excited, cheerful, big smile, grinning
难过: sad, crying, tears, disappointed, melancholy, sobbing
生气: angry, furious, annoyed, steam from head, frowning, grumpy
惊讶: surprised, shocked, wide eyes, jaw drop, amazed, startled
无语: speechless, deadpan, poker face, sweat drop, unimpressed
害羞: shy, blushing, embarrassed, covering face, coy
困倦: sleepy, yawning, drowsy, half-closed eyes, tired, zzz floating
疑惑: confused, questioning, head tilt, question mark
爱心: loving, heart eyes, sending love, affectionate
得意: proud, smug, confident, showing off
```

### 动作姿态词汇

```
招手: waving hand, greeting gesture
再见: waving goodbye, farewell gesture
点赞: thumbs up, approval gesture
比心: heart gesture, making heart shape with hands/paws
拥抱: hugging, open arms, wanting hug
跳跃: jumping, hopping, bouncing
躺平: lying down, relaxing, lazy pose
思考: thinking pose, hand on chin, pondering
奔跑: running, rushing, hurrying
蹲坐: sitting, squatting, curled up
```

### 特效元素

```
爱心: hearts floating, small hearts around
星星: sparkles, stars twinkling
汗滴: sweat drops, nervous sweat
眼泪: tears streaming, tear drops
火焰: flames, fire around (angry)
问号: question marks floating
感叹号: exclamation marks
音符: music notes (singing/happy)
睡眠: zzz symbols, sleep bubbles
闪电: lightning bolts (shocked)
```

---

## 配文处理

### 添加配文

```
with text "[简体中文]" at the bottom in cute rounded font
with large bold text "[简体中文]" centered below character
with text "[简体中文]" in speech bubble style
```

### 配文样式变体

```
cute rounded font - 可爱圆润字体
bold comic style font - 粗体漫画风
handwritten style - 手写风格
clean sans-serif - 简洁无衬线
```

### 无配文

```
no text, no letters, no words, no characters
absolutely no text elements
pure visual, text-free
```

---

## 风格关键词

### 整体风格

```
kawaii style - 日系可爱风
chibi style - Q版风格
cartoon style - 卡通风格
flat design - 扁平设计
hand-drawn style - 手绘风格
pixel art - 像素风
3D render style - 3D渲染风
watercolor style - 水彩风格
```

### 画面质量

```
high quality - 高质量
detailed - 细节丰富
clean lines - 干净线条
smooth shading - 平滑着色
vibrant colors - 鲜艳色彩
soft colors - 柔和色彩
pastel palette - 粉彩色调
```

### 技术参数

```
sticker style - 贴纸风格
centered composition - 居中构图
clean edges - 干净边缘
white background - 白色背景
transparent background - 透明背景
no watermark - 无水印
isolated character - 独立角色
```

---

## 完整 Prompt 示例

### 示例1：开心的橘猫（带配文）

```
A cute round orange cat, chubby body with short legs, bright orange fur with white belly and paws, big round sparkling eyes full of joy, small pink nose, tiny pointed ears, extremely happy expression with wide open mouth laughing showing teeth, both front paws raised up in celebration, small sparkle effects and hearts floating around, with text "好开心" at the bottom in cute rounded pink font, kawaii chibi style, sticker style, pure white background, centered composition, clean edges, high quality cute illustration, no watermark
```

### 示例2：生气的橘猫（带配文）

```
A cute round orange cat, chubby body, bright orange fur with white belly, big round eyes narrowed in anger, small pink nose scrunched up, furrowed brows, annoyed grumpy expression with puffed cheeks, steam coming out from head, small fists clenched, with text "气死了" at the bottom in bold red font, kawaii chibi style, sticker style, pure white background, centered composition, clean edges, high quality cute illustration, no watermark
```

### 示例3：横幅（无文字）

```
Multiple poses of a cute round orange cat showing different expressions and actions in a playful composition, the cat waving hello, sleeping peacefully, eating happily, playing with yarn, looking surprised, all arranged in a dynamic scattered layout, soft pastel gradient background transitioning from light blue to soft pink, warm cheerful atmosphere, absolutely no text no letters no words no characters anywhere in image, kawaii sticker art style, high quality illustration, clean design
```

### 示例4：困倦的橘猫（带配文）

```
A cute round orange cat, chubby sleepy body, bright orange fur looking slightly disheveled, half-closed drowsy eyes, small pink nose, mouth open in a big yawn showing tiny tongue, one paw rubbing eye tiredly, small zzz symbols floating above head, droopy ears, with text "困了" at the bottom in soft blue rounded font, kawaii chibi style, sticker style, pure white background, centered composition, clean edges, high quality cute illustration, no watermark
```

---

## 调整技巧

### 常见问题与解决方案

| 问题 | 解决方案 |
|-----|---------|
| 角色太小 | 添加 `large character, filling the frame` |
| 表情不明显 | 添加 `exaggerated expression, very expressive` |
| 风格不够Q | 添加 `super chibi, extremely cute, baby-like proportions` |
| 颜色太暗 | 添加 `bright colors, vibrant, well-lit` |
| 细节过多 | 添加 `simple design, minimal details, clean` |
| 背景杂乱 | 强调 `pure white background, clean isolated` |
| 配文模糊 | 添加 `clear legible text, high contrast font` |

### 风格微调词汇

**更可爱：** `extra cute, adorable, precious, sweet`
**更简约：** `minimalist, simple, clean, streamlined`
**更活泼：** `dynamic, energetic, lively, playful`
**更柔和：** `soft, gentle, muted colors, pastel`
**更鲜明：** `bold, striking, high contrast, vivid`

---

## 并行生成策略

### 批量生成时的注意事项

1. **统一角色描述**
   - 所有表情使用完全相同的角色基础描述
   - 确保风格一致性

2. **差异化表情部分**
   - 仅修改表情、动作、特效、配文部分
   - 保持其他参数不变

3. **并行调用数量**
   - 建议同时发起 4-8 个并行请求
   - 避免一次性发起过多请求

### 并行调用模板

```
// 基础角色描述（所有表情共用）
BASE = "A cute round orange cat, chubby body, bright orange fur with white belly, big round eyes, small pink nose, kawaii chibi style"

// 统一风格后缀（所有表情共用）
SUFFIX = "sticker style, pure white background, centered composition, clean edges, high quality cute illustration, no watermark"

// 各表情差异部分
EMOTION_1 = "happy laughing expression, paws raised, sparkles around, with text '好开心'"
EMOTION_2 = "sad crying expression, tears streaming, with text '呜呜'"
EMOTION_3 = "angry expression, steam from head, fists clenched, with text '气死了'"
...

// 最终 Prompt = BASE + EMOTION_N + SUFFIX
```

---

## 质量检查清单

生成后检查以下要点：

- [ ] 角色形象一致
- [ ] 表情清晰可辨
- [ ] 配文正确显示（如有）
- [ ] 背景干净
- [ ] 整体风格统一
- [ ] 无多余元素
- [ ] 横幅无任何文字
