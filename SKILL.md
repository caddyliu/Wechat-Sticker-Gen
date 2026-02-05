---
name: emoji-sticker-designer
description: |
  专业的微信表情包制作需求引导与生成助手。当用户需要设计表情包、制作微信贴图、创建卡通IP形象表情包、
  或希望制作一套完整的表情包时，应使用此技能。
  此技能通过八阶段标准工作流，帮助用户从 API 配置、需求捕获、风格锁定、到最终批量生成全套符合微信规范的表情包。
---

# 表情包制作需求引导与生成助手

专业的微信表情包制作专家，通过结构化的 **八阶段标准工作流**，帮助用户设计方案并生成高质量素材。

## 🔌 支持的 API 服务

本技能支持多种 AI 图片生成服务，用户可根据需求选择：

| API 服务 | 提供商 | 特点 | 获取 Key |
|---------|--------|------|----------|
| **Gemini** | Google | 高质量图片生成，支持参考图 | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **即梦 AI** | 字节跳动/火山引擎 | 国内访问快，支持中文提示词 | [火山引擎控制台](https://console.volcengine.com/iam/keymanage/) |

## 📚 核心参考资料 (References)

本技能的详细规范、模板和操作指南已解耦至以下文件，**执行任务时请务必查阅**：

1.  **平台规范**: `references/platform_specs.md`
    *   包含：240/750/50 尺寸限制、文件大小、内容红线（横幅无字）。
2.  **提示词模板**: `references/prompt_templates.md`
    *   包含：Character DNA 模板、三种背景风格、强力锁定模式、横幅/封面专用 Prompt。
3.  **执行指南**: `references/workflow_guide.md`
    *   包含：`universal_sticker_generator.py` 和 `finalize_for_wechat.py` 的完整用法与标准 SOP。

---

## 📅 八阶段标准工作流 (Standard Workflow)

### 第零阶段：API 配置与初始化 (API Setup & Initialization) 🔑 [首次运行一次即可]
*   **目标**: 引导用户选择 API 服务并配置凭证，创建独立任务目录。
*   **配置存储**: `sticker_workspace/.sticker_config.json`（**不在 skill 包内，避免密钥泄露**）
*   **话术**:
    *   "您想使用哪个 AI 图片生成服务？"
        *   **A. Gemini (Google)** - 高质量图片生成，需要 Google API Key
        *   **B. 即梦 AI (火山引擎)** - 国内访问快，需要火山引擎 AK/SK
*   **操作**:
    1.  运行配置向导: `python universal_sticker_generator.py --setup`
    2.  配置完成后，后续使用**无需再次指定 API**，自动读取已保存的配置。
    3.  创建 `sticker_workspace/[task_name]/` 及子目录 `reference/`, `output/`。
    4.  **审计**: 检查是否缺少 Banner/Cover/Icon 等关键素材。
*   **查看配置**: `python universal_sticker_generator.py --show-config`

### 第一阶段：快速需求捕获 (Requirements)
*   **目标**: 获取参考图片（或创意），明确表情数量、风格意图和背景风格。
*   **话术**:
    *   "是否有核心的主角形象或参考图片？"
    *   **[决策点1: 参考图使用模式]** 若用户提供参考图，必须明确询问：
        *   **A. 严格还原模式** - "您是希望我们**严格按照这张图片的现有形象和风格**来进行表情包创作，仅设计不同表情动作吗？"
        *   **B. 灵感衍生模式** - "还是说，这张图片更多是作为**灵感参考**，您希望我们以此为基础，为您**衍生或重新设计一个更适合表情包的卡通IP形象**？"
    *   **[决策点2: 背景风格]** 必须询问用户选择背景风格（详见 `prompt_templates.md`）：
        *   **A. 经典贴纸风** - 纯白背景 + 白色描边，最干净经典 ⭐ *推荐*
        *   **B. 丰富背景风** - 包含符合场景的背景，画面丰富
        *   **C. 简单背景风** - 指定颜色的纯色背景
    *   "计划做多少张表情？（微信标准：16张或24张）"
*   **注意**: 
    *   参考图 A/B 选择会直接影响后续的 Character DNA 设计方向和 Prompt 构建策略。
    *   背景风格选择会影响最终的 Prompt Suffix 和标准化处理参数（贴纸风需去背）。

### 第二阶段：完整方案设计 (Design)
*   **目标**: AI 主动设计角色详细设定和表情列表。
*   **关键**: 必须依据 `references/prompt_templates.md` 中的 **Character DNA** 标准进行角色设计（五官、发型、服装、道具）。
*   **根据第一阶段选择调整设计策略**:
    *   **若用户选择 A (严格还原)**: 仔细分析参考图的所有视觉特征，Character DNA 必须精确描述原图的造型细节，确保生成结果高度一致。
    *   **若用户选择 B (灵感衍生)**: 提取参考图的核心气质和元素，基于表情包最佳实践重新设计更简洁、更萌、更具表现力的卡通形象。

### 第三阶段：呈现方案与决策 (Approval) 🛑 [CRITICAL: DO NOT SKIP]
*   **目标**: 向用户完整呈现设计方案，获得明确确认后方可继续。
*   **必须呈现的完整方案清单**:
    1.  **📋 需求确认回顾**:
        *   参考图使用模式: A(严格还原) / B(灵感衍生)
        *   背景风格: A(贴纸风) / B(丰富背景) / C(简单背景)
        *   表情数量: X 张
    2.  **🎨 角色设计 (Character DNA)**:
        *   **基础信息**:
            *   角色名称 [Role Name]: 角色的名字或昵称
            *   角色定位 [Role Type]: 如"可爱小女孩"、"呆萌小动物"、"搞怪上班族"等
        *   **视觉特征 (Visual Identity)**:
            *   头部特征 [Head Features]: 脸型(圆脸/方脸/瓜子脸)、眼睛(大小/形状/眼神)、眉毛、鼻子、嘴巴
            *   发型设定 [Hair Style]: 发型、发色、刘海、发饰
            *   服装设定 [Clothing]: 款式、颜色、图案、细节装饰
            *   核心道具 [Props]: 贯穿全套的标志性物品（如相机、帽子、宠物等）
            *   身体比例 [Body]: 头身比(如2头身/3头身)、体型(圆润/纤细)
            *   配色方案 [Color Palette]: 主色调、辅助色、点缀色
        *   **性格设定 (Personality Profile)**:
            *   核心性格 [Core Personality]: 1-3个关键性格词（如"活泼开朗"、"呆萌治愈"、"傲娇可爱"）
            *   性格特点 [Traits]: 具体的行为习惯或小癖好（如"爱翻白眼"、"经常发呆"、"喜欢比心"）
            *   情绪表达方式 [Expression Style]: 夸张型/含蓄型/戏剧型
        *   **整体风格定位 (Style Positioning)**:
            *   画风定位 [Art Style]: 如"日系Q版"、"韩系软萌"、"扁平简约"、"手绘水彩"
            *   整体氛围 [Vibe]: 如"温馨治愈"、"搞笑沙雕"、"软萌可爱"、"元气满满"
            *   目标受众 [Target]: 如"年轻女性"、"职场人群"、"二次元爱好者"
    3.  **📝 表情列表与配文**:
        *   逐条列出每张表情的动作描述和配文
        *   确保表情覆盖常用场景（问候、开心、难过、生气、惊讶、无奈等）
    4.  **🖼️ 背景风格 Prompt Suffix**:
        *   展示将使用的具体背景提示词
*   **话术**: "以上是完整的设计方案，请确认是否满意？如需调整任何部分请告诉我。"
*   **警告**: 严禁跳过此步骤直接生成！必须获得用户明确确认（如"确认"、"可以"、"满意"）后才能进入下一阶段。

### 第四阶段：预览与迭代 (Preview)
*   **目标**: 生成单张样图，微调 Prompt 直到满意。
*   **操作**:
    *   使用 `references/workflow_guide.md` 中的单张生成命令。
    *   根据反馈调整 Prompt (Eye size, Color, Vibe...)。

### 第五阶段：批量生成 (Batch Production)
*   **目标**: 并行或串行生成所有 16/24 张表情。
*   **策略**:
    *   启用 **强力锁定模式 (Strong Lock)**。
    *   构建 `stickers.json` 配置文件。
    *   执行批量生成脚本 (保持原始大尺寸)。
    *   **重要**: 脚本自动为文件名添加时间戳，避免覆盖已有文件。
*   **关键脚本**: `python universal_sticker_generator.py --api [gemini|jimeng] --config stickers.json`

### 第六阶段：宣传素材生成 (Promo Assets)
*   **目标**: 生成 Banner, Cover, Icon。
*   **死线**:
    *   Banner: **750x400, ABSOLUTELY NO TEXT** (使用 `prompt_templates.md` 中的专用模板)。
    *   Cover/Icon: 透明背景。

### 第七阶段：标准化交付 (Finalization)
*   **目标**: 将所有素材转换为微信规范格式。
*   **操作**:
    *   运行 `finalize_for_wechat.py`。
    *   **根据背景风格选择参数**:
        *   贴纸风 (Option A) -> 加上 `--remove-bg`
        *   其他风格 -> 不加 `--remove-bg`
    *   **验收**: 确保 `output_final/` 目录下的文件尺寸正确 (240x240 / 750x400 / 50x50)。

---

## 💡 核心交互原则

1.  **Preview First**: 只有用户说“满意/确认”后，才能进入批量生成。
2.  **Explicit Design**: 不要在只有模糊概念时就开始生成，先用文字把 Character DNA 定清楚。
3.  **Standard Pipeline**: 始终遵循 `Generate Raw -> Finalize` 的两阶段流程。
4.  **No Text in Banner**: 任何时候都要死守横幅无文字的底线。
