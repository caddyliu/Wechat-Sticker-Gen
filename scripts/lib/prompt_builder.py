"""
Prompt 构建模块
Prompt Builder Module

包含：
- Character DNA 描述构建
- 表情贴图 Prompt 构建
- Banner/Cover/Icon 专用 Prompt 构建
"""

from typing import Dict, List, Optional
from .config import BACKGROUND_STYLE_SUFFIX, CONSISTENCY_LOCK_KEYWORDS


def build_character_dna_prompt(character_dna: Dict) -> str:
    """
    根据 Character DNA 配置构建角色描述 Prompt
    
    Args:
        character_dna: 角色 DNA 字典，包含：
            - role_name: 角色名称
            - role_type: 角色定位
            - visual_identity: 视觉特征
            - personality: 性格设定
            - style_positioning: 风格定位
    
    Returns:
        构建好的角色描述 Prompt 字符串
    """
    if not character_dna:
        return ""
    
    parts = []
    
    # 基础信息
    role_name = character_dna.get("role_name", "")
    role_type = character_dna.get("role_type", "")
    if role_name or role_type:
        parts.append(f"{role_type} named '{role_name}'" if role_name and role_type else (role_name or role_type))
    
    # 一致性锁定
    parts.append("\n".join(CONSISTENCY_LOCK_KEYWORDS))
    
    # 视觉特征
    visual = character_dna.get("visual_identity", {})
    if visual:
        visual_parts = []
        if visual.get("body"):
            visual_parts.append(visual["body"])
        if visual.get("head_features"):
            visual_parts.append(visual["head_features"])
        if visual.get("hair_style"):
            visual_parts.append(visual["hair_style"])
        if visual.get("clothing"):
            visual_parts.append(visual["clothing"])
        if visual.get("props"):
            visual_parts.append(f"with {visual['props']} as signature prop")
        if visual.get("color_palette"):
            visual_parts.append(f"color palette: {visual['color_palette']}")
        if visual_parts:
            parts.append(", ".join(visual_parts))
    
    # 性格设定 - 丰富的性格描写
    personality = character_dna.get("personality", {})
    if personality:
        personality_parts = []
        if personality.get("core_personality"):
            personality_parts.append(f"deeply {personality['core_personality']} personality that shines through every expression")
        if personality.get("traits"):
            personality_parts.append(f"characterized by {personality['traits']}")
        if personality.get("quirks"):
            personality_parts.append(f"with unique quirks: {personality['quirks']}")
        if personality.get("emotional_range"):
            personality_parts.append(f"emotional range: {personality['emotional_range']}")
        if personality.get("signature_gestures"):
            personality_parts.append(f"signature gestures: {personality['signature_gestures']}")
        if personality.get("expression_style"):
            expr_style = personality["expression_style"]
            if expr_style == "exaggerated" or expr_style == "夸张型":
                personality_parts.append("with highly exaggerated expressive emotions, big bold reactions, cartoonish emotional displays")
            elif expr_style == "subtle" or expr_style == "含蓄型":
                personality_parts.append("with subtle gentle expressions, nuanced emotional cues, soft and delicate reactions")
            elif expr_style == "dramatic" or expr_style == "戏剧型":
                personality_parts.append("with dramatic theatrical expressions, stage-worthy emotional performances, grand gestures")
            elif expr_style == "playful" or expr_style == "俏皮型":
                personality_parts.append("with playful mischievous expressions, cheeky grins, fun-loving energy")
        if personality_parts:
            parts.append(", ".join(personality_parts))
    
    # 风格定位
    style = character_dna.get("style_positioning", {})
    if style:
        style_parts = []
        if style.get("art_style"):
            style_parts.append(f"{style['art_style']} art style")
        if style.get("vibe"):
            style_parts.append(f"{style['vibe']} vibe")
        if style_parts:
            parts.append(", ".join(style_parts))
    
    return ",\n".join(parts)


def build_full_prompt(
    action_prompt: str,
    character_dna: Optional[Dict] = None,
    background_style: str = "sticker",
    text_overlay: Optional[str] = None,
    reference_mode: str = "strict",
    additional_constraints: Optional[List[str]] = None,
    full_prompt: Optional[str] = None
) -> str:
    """
    构建完整的生成 Prompt，整合角色 DNA、动作描述、背景风格等
    
    工作模式：
    1. 如果提供了 full_prompt（大模型生成的详细 prompt），则直接使用
       仅自动追加贴纸风格的强制约束（白背景+单人）
    2. 否则走原有的模板组装逻辑
    
    Args:
        action_prompt: 表情动作描述（如 "waving hello happily"）
        character_dna: 角色 DNA 配置
        background_style: 背景风格 ("sticker", "rich", "simple", "simple_[color]")
        text_overlay: 配文（如 "你好"）
        reference_mode: 参考图使用模式 ("strict" 严格还原, "inspired" 灵感衍生)
        additional_constraints: 额外约束条件列表
        full_prompt: 大模型生成的完整 prompt（优先使用）
    
    Returns:
        完整的生成 Prompt
    """
    
    # ========== 模式1：直接使用大模型生成的完整 prompt ==========
    if full_prompt:
        prompt_parts = []
        
        # 如果同时提供了 character_dna，则注入角色描述以锁定一致性
        if character_dna:
            dna_prompt = build_character_dna_prompt(character_dna)
            if dna_prompt:
                prompt_parts.append(dna_prompt)
                prompt_parts.append("")  # 空行分隔
        
        # 添加大模型生成的详细描述
        prompt_parts.append(full_prompt)
        
        # 贴纸风格仍需追加强制约束
        if background_style == "sticker":
            prompt_parts.append(
                "\n[CRITICAL STICKER CONSTRAINTS]: "
                "ONLY ONE SINGLE CHARACTER in the image - no other people, no crowd, no additional figures, "
                "PURE WHITE BACKGROUND (#FFFFFF) with no patterns or gradients, "
                "character should be completely isolated as a standalone sticker design, "
                "with clean white contour border for die-cut sticker look"
            )
        
        # 配文（如果 full_prompt 中没有包含）
        if text_overlay and text_overlay not in full_prompt:
            prompt_parts.append(f"\nwith bold cute rounded Chinese text '{text_overlay}' at the bottom")
        
        return "\n".join(prompt_parts)
    
    # ========== 模式2：原有的模板组装逻辑 ==========
    prompt_parts = []
    
    # 1. 角色 DNA 描述
    if character_dna:
        dna_prompt = build_character_dna_prompt(character_dna)
        if dna_prompt:
            prompt_parts.append(dna_prompt)
    
    # 2. 参考图模式约束
    if reference_mode == "strict":
        prompt_parts.append(
            "EXACTLY AS SHOWN IN REFERENCE IMAGE, "
            "maintaining identical character design, color scheme, and visual style, "
            "only changing expression and pose"
        )
    elif reference_mode == "inspired":
        prompt_parts.append(
            "Inspired by the reference image style and mood, "
            "reimagined as a cute sticker-optimized character, "
            "enhanced expressiveness and simplified details for emoji use"
        )
    
    # 3. 表情动作描述
    if action_prompt:
        prompt_parts.append(f"\n[EXPRESSION/ACTION]: {action_prompt}")
    
    # 4. 背景风格 - 根据风格选择是否添加白色边框
    bg_suffix = BACKGROUND_STYLE_SUFFIX.get(background_style, BACKGROUND_STYLE_SUFFIX["sticker"])
    
    # 只有贴纸风格 (sticker) 才添加白色边框描述
    if background_style == "sticker":
        prompt_parts.append(f"\n[STYLE]: High quality sticker illustration style, {bg_suffix}")
        # 贴纸风格的严格约束 - 单人 + 纯白背景
        prompt_parts.append(
            "\n[CRITICAL STICKER CONSTRAINTS]: "
            "ONLY ONE SINGLE CHARACTER in the image - no other people, no crowd, no additional figures, "
            "PURE WHITE BACKGROUND (#FFFFFF) with no patterns or gradients, "
            "character should be completely isolated as a standalone sticker design"
        )
    else:
        # 非贴纸风格：移除白色边框相关描述
        prompt_parts.append(f"\n[STYLE]: High quality illustration style, {bg_suffix}")
    
    # 5. 通用质量约束 - 根据风格调整
    if background_style == "sticker":
        prompt_parts.append(
            "consistent bold clean rounded outlines, "
            "soft pastel color palette, "
            "cute and appealing design, "
            "perfect for die-cut sticker production"
        )
    else:
        # 非贴纸风格：不强调边框
        prompt_parts.append(
            "soft pastel color palette, "
            "cute and appealing design, "
            "harmonious composition"
        )
    
    # 6. 配文
    if text_overlay:
        prompt_parts.append(f"with bold cute rounded Chinese text '{text_overlay}' at the bottom")
    
    # 7. 额外约束
    if additional_constraints:
        prompt_parts.extend(additional_constraints)
    
    return ",\n".join(prompt_parts)


def build_banner_prompt(
    character_dna: Optional[Dict] = None,
    scene_description: str = "",
    background_description: str = "",
    custom_suffix: str = "",
    background_style: str = "sticker"
) -> str:
    """
    构建横幅 (Banner) 专用 Prompt - 严禁文字
    
    Banner 需要展示角色的整体魅力，具有故事性和视觉丰富度。
    
    Args:
        character_dna: 角色 DNA 配置
        scene_description: 场景描述
        background_description: 背景描述
        custom_suffix: 自定义后缀
        background_style: 背景风格
    
    Returns:
        横幅 Prompt
    """
    parts = []
    
    # 1. 角色 DNA 描述
    if character_dna:
        dna_prompt = build_character_dna_prompt(character_dna)
        if dna_prompt:
            parts.append(dna_prompt)
    
    # 2. 场景描述 - 增强故事性
    if scene_description:
        parts.append(f"[SCENE]: {scene_description}")
        parts.append("Dynamic storytelling composition with visual narrative")
    else:
        parts.append(
            "[SCENE]: Multiple poses of the same character in an engaging storyline - "
            "showing a sequence of emotions and interactions that tell a visual story, "
            "creating a sense of personality and charm"
        )
    
    # 3. 背景设计 - 根据整体风格调整
    if background_description:
        parts.append(f"[BACKGROUND]: {background_description}")
    else:
        if background_style == "sticker":
            parts.append(
                "[BACKGROUND]: Soft dreamy gradient background with whimsical floating elements, "
                "subtle sparkles and decorative motifs that complement the character, "
                "pastel color harmony matching the character's palette"
            )
        elif background_style == "rich":
            parts.append(
                "[BACKGROUND]: Richly detailed environment scene with depth and atmosphere, "
                "cozy and inviting setting that enhances the character's story, "
                "harmonious color scheme with the character"
            )
        else:
            parts.append(
                "[BACKGROUND]: Elegant simple background with subtle decorative accents, "
                "soft color that highlights the character, "
                "minimalist but visually appealing design"
            )
    
    # 4. 风格定位
    if character_dna:
        style_info = character_dna.get("style_positioning", {})
        art_style = style_info.get("art_style", "")
        vibe = style_info.get("vibe", "")
        if art_style or vibe:
            style_desc = ", ".join(filter(None, [art_style, vibe]))
            parts.append(f"[STYLE CONSISTENCY]: Maintaining {style_desc} throughout the banner")
    
    # 5. Banner 构图要求
    parts.append(
        "[COMPOSITION]: Horizontal banner layout (16:9 wide aspect ratio), "
        "balanced visual weight, character as focal point with supporting elements, "
        "professional promotional quality"
    )
    
    # 6. 视觉质量要求
    parts.append(
        "[QUALITY]: High quality illustration, vibrant yet harmonious colors, "
        "polished and eye-catching design suitable for promotional use, "
        "consistent art style matching the sticker set"
    )
    
    # 7. 自定义后缀
    if custom_suffix:
        parts.append(custom_suffix)
    
    # 8. 严禁文字
    parts.append(
        "[CRITICAL]: ABSOLUTELY NO TEXT, NO LETTERS, NO WORDS, NO CHARACTERS, "
        "NO TYPOGRAPHY, NO WATERMARKS - pure visual design only, "
        "let the artwork speak for itself"
    )
    
    return ",\n".join(parts)


def build_cover_prompt(
    character_dna: Optional[Dict] = None,
    pose_description: str = "signature cheerful pose, waving hello"
) -> str:
    """构建封面 (Cover) 专用 Prompt"""
    parts = []
    
    if character_dna:
        dna_prompt = build_character_dna_prompt(character_dna)
        if dna_prompt:
            parts.append(dna_prompt)
    
    parts.append(f"Signature pose: {pose_description}")
    parts.append(
        "STRICTLY TRANSPARENT BACKGROUND (pure white), "
        "clear silhouette, centered composition, single character"
    )
    
    return ",\n".join(parts)


def build_icon_prompt(
    character_dna: Optional[Dict] = None,
    expression: str = "happy smiling face"
) -> str:
    """构建图标 (Icon) 专用 Prompt"""
    parts = []
    
    if character_dna:
        role_name = character_dna.get("role_name", "")
        visual = character_dna.get("visual_identity", {})
        if role_name:
            parts.append(f"'{role_name}'")
        if visual.get("head_features"):
            parts.append(visual["head_features"])
        if visual.get("hair_style"):
            parts.append(visual["hair_style"])
    
    parts.append(f"HEAD CLOSE-UP ONLY, face filling most of the frame, {expression}")
    parts.append(
        "STRICTLY TRANSPARENT BACKGROUND (pure white), "
        "simple composition, recognizable at small size"
    )
    
    return ",\n".join(parts)
