#!/usr/bin/env python3
"""
通用表情包图片生成脚本 (支持多 API 服务)
Universal Sticker Generator - Multi-API Support

支持的 API 服务:
    - Gemini (Google): gemini-2.0-flash-exp 模型
    - Jimeng (即梦/火山引擎): 文生图 3.0/3.1 模型

使用方法:
    # 首次使用：交互式配置 API（配置会保存到项目本地）
    python universal_sticker_generator.py --setup
    
    # 后续使用：自动读取已保存的配置
    python universal_sticker_generator.py --prompt "your prompt" --output "output.png"
    
    # 临时切换 API（不修改保存的配置）
    python universal_sticker_generator.py --api jimeng --prompt "your prompt"
    
    # 批量生成（使用包含 Character DNA 的配置文件）
    python universal_sticker_generator.py --config stickers.json

配置文件位置:
    项目本地: sticker_workspace/.sticker_config.json (不包含在 skill 包内)
    
    配置文件内容示例:
    {
        "default_api": "gemini",
        "gemini": {"api_key": "xxx"},
        "jimeng": {"ak": "xxx", "sk": "xxx"}
    }

批量生成配置文件 (stickers.json) 示例:
    {
        "character_dna": {
            "role_name": "小摄",
            "role_type": "可爱的Q版摄影师小女孩",
            "visual_identity": {
                "head_features": "round face with large sparkling eyes",
                "hair_style": "short brown hair with playful ahoge",
                "clothing": "pastel pink T-shirt with camera print",
                "props": "mini camera hanging around neck",
                "body": "2-head-tall chibi proportions",
                "color_palette": "pink, denim blue, gold accents"
            },
            "personality": {
                "core_personality": "cheerful, curious, slightly clumsy",
                "traits": "loves taking photos, often tilts head cutely",
                "expression_style": "exaggerated"
            },
            "style_positioning": {
                "art_style": "Japanese chibi, soft cute style",
                "vibe": "energetic and heartwarming",
                "target": "young women, photography lovers"
            }
        },
        "background_style": "sticker",
        "prompts": [...]
    }

文件名唯一性:
    所有生成的图片文件名自动包含时间戳，避免覆盖:
    - 单张生成: output_20260205_143052_a1b2c3.png
    - 批量生成: 01_happy_20260205_143052.png
"""

import os
import sys
import json
import base64
import argparse
import asyncio
import aiohttp
import io
import hashlib
import hmac
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict, Tuple
from urllib.parse import urlencode

# 尝试导入 PIL，用于图片后处理
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️  警告: 未安装 Pillow，无法进行图片尺寸调整。")
    print("   请安装 Pillow: pip install Pillow")

# ============================================================
# API 配置
# ============================================================

# Gemini API 配置
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_MODEL = "gemini-2.0-flash-exp-image-generation"

# 即梦/火山引擎 API 配置
JIMENG_API_HOST = "visual.volcengineapi.com"
JIMENG_API_BASE = f"https://{JIMENG_API_HOST}"
JIMENG_REGION = "cn-north-1"
JIMENG_SERVICE = "cv"

# 支持的 API 列表
SUPPORTED_APIS = {
    "gemini": {
        "name": "Google Gemini",
        "description": "Google 的 AI 图片生成服务，使用 gemini-2.0-flash-exp 模型",
        "env_keys": ["GEMINI_API_KEY"],
    },
    "jimeng": {
        "name": "即梦 AI (火山引擎)",
        "description": "字节跳动的 AI 图片生成服务，需要火山引擎 AK/SK",
        "env_keys": ["JIMENG_AK", "JIMENG_SK"],
    }
}

# 工作目录配置
SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent.parent.parent  # 从 skill/emoji-sticker-designer/scripts 回到项目根目录
WORKSPACE_DIR = PROJECT_ROOT / "sticker_workspace"
REFERENCE_DIR = WORKSPACE_DIR / "reference"
BASE_OUTPUT_DIR = WORKSPACE_DIR / "output"

# 本地配置文件路径（在 sticker_workspace 目录下，不在 skill 包内）
LOCAL_CONFIG_FILE = WORKSPACE_DIR / ".sticker_config.json"

# 微信表情包规范尺寸
WECHAT_STICKER_SIZE = 240
WECHAT_BANNER_SIZE = (750, 400)
WECHAT_COVER_SIZE = 240
WECHAT_ICON_SIZE = 50

# 背景风格 Prompt Suffix 模板
BACKGROUND_STYLE_SUFFIX = {
    "sticker": "pure white background, with a white contour border for stickers, vector style, 2d, flat, die-cut sticker look",
    "rich": "detailed background scene matching the activity, soft pastel colors, cute atmosphere, full illustration",
    "simple": "simple solid background, clean look, minimalist",
    "simple_pink": "simple solid light pink background, clean look, minimalist",
    "simple_blue": "simple solid light blue background, clean look, minimalist",
    "simple_yellow": "simple solid light yellow background, clean look, minimalist",
}

# 一致性锁定关键词
CONSISTENCY_LOCK_KEYWORDS = [
    "IDENTICAL CHARACTER DESIGN in every image",
    "SAME FACIAL FEATURES throughout the set", 
    "CONSISTENT ART STYLE across all stickers",
    "MATCHING COLOR PALETTE for visual unity",
]


# ============================================================
# Character DNA 构建与 Prompt 生成
# ============================================================

def build_character_dna_prompt(character_dna: Dict) -> str:
    """
    根据 Character DNA 配置构建角色描述 Prompt
    
    Args:
        character_dna: 角色 DNA 字典，包含以下结构：
            {
                "role_name": "角色名称",
                "role_type": "角色定位",
                "visual_identity": {
                    "head_features": "头部特征",
                    "hair_style": "发型设定",
                    "clothing": "服装设定",
                    "props": "核心道具",
                    "body": "身体比例",
                    "color_palette": "配色方案"
                },
                "personality": {
                    "core_personality": "核心性格",
                    "traits": "性格特点",
                    "expression_style": "情绪表达方式"
                },
                "style_positioning": {
                    "art_style": "画风定位",
                    "vibe": "整体氛围",
                    "target": "目标受众"
                }
            }
    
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
    
    # 性格设定
    personality = character_dna.get("personality", {})
    if personality:
        personality_parts = []
        if personality.get("core_personality"):
            personality_parts.append(f"{personality['core_personality']} personality")
        if personality.get("traits"):
            personality_parts.append(personality["traits"])
        if personality.get("expression_style"):
            expr_style = personality["expression_style"]
            if expr_style == "exaggerated" or expr_style == "夸张型":
                personality_parts.append("with exaggerated expressive emotions")
            elif expr_style == "subtle" or expr_style == "含蓄型":
                personality_parts.append("with subtle gentle expressions")
            elif expr_style == "dramatic" or expr_style == "戏剧型":
                personality_parts.append("with dramatic theatrical expressions")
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
    additional_constraints: Optional[List[str]] = None
) -> str:
    """
    构建完整的生成 Prompt，整合角色 DNA、动作描述、背景风格等
    
    Args:
        action_prompt: 表情动作描述（如 "waving hello happily"）
        character_dna: 角色 DNA 配置
        background_style: 背景风格 ("sticker", "rich", "simple", "simple_[color]")
        text_overlay: 配文（如 "你好"）
        reference_mode: 参考图使用模式 ("strict" 严格还原, "inspired" 灵感衍生)
        additional_constraints: 额外约束条件列表
    
    Returns:
        完整的生成 Prompt
    """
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
    
    # 4. 背景风格
    bg_suffix = BACKGROUND_STYLE_SUFFIX.get(background_style, BACKGROUND_STYLE_SUFFIX["sticker"])
    prompt_parts.append(f"\n[STYLE]: High quality sticker illustration style, {bg_suffix}")
    
    # 5. 通用质量约束
    prompt_parts.append(
        "consistent bold clean rounded outlines, "
        "soft pastel color palette, "
        "cute and appealing design"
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
    scene_description: str = "playful poses showcasing different emotions",
    background_description: str = "soft gradient pastel background with subtle decorative elements"
) -> str:
    """
    构建横幅 (Banner) 专用 Prompt - 严禁文字
    
    Args:
        character_dna: 角色 DNA 配置
        scene_description: 场景描述
        background_description: 背景描述
    
    Returns:
        横幅 Prompt
    """
    parts = []
    
    if character_dna:
        dna_prompt = build_character_dna_prompt(character_dna)
        if dna_prompt:
            parts.append(dna_prompt)
    
    parts.append(f"Multiple poses of the same character in a playful scene: {scene_description}")
    parts.append(f"Background: {background_description}")
    parts.append("High quality sticker illustration style matching the sticker set")
    parts.append(
        "ABSOLUTELY NO TEXT, NO LETTERS, NO WORDS, NO CHARACTERS, NO TYPOGRAPHY, "
        "pure visual design only"
    )
    
    return ",\n".join(parts)


def build_cover_prompt(
    character_dna: Optional[Dict] = None,
    pose_description: str = "signature cheerful pose, waving hello"
) -> str:
    """
    构建封面 (Cover) 专用 Prompt
    """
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
    """
    构建图标 (Icon) 专用 Prompt
    """
    parts = []
    
    if character_dna:
        # 只提取头部相关特征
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


# ============================================================
# 本地配置管理
# ============================================================

def load_local_config() -> Dict:
    """
    加载项目本地配置文件
    配置文件位于 sticker_workspace/.sticker_config.json
    """
    if LOCAL_CONFIG_FILE.exists():
        try:
            with open(LOCAL_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  读取配置文件失败: {e}")
    return {}


def save_local_config(config: Dict) -> bool:
    """
    保存配置到项目本地文件
    """
    try:
        # 确保目录存在
        LOCAL_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        with open(LOCAL_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        # 添加到 .gitignore（如果存在）
        gitignore_path = PROJECT_ROOT / ".gitignore"
        gitignore_entry = "sticker_workspace/.sticker_config.json"
        
        if gitignore_path.exists():
            content = gitignore_path.read_text()
            if gitignore_entry not in content:
                with open(gitignore_path, "a") as f:
                    f.write(f"\n# Sticker generator API config (contains secrets)\n{gitignore_entry}\n")
        
        return True
    except Exception as e:
        print(f"❌ 保存配置失败: {e}")
        return False


def get_default_api_from_config() -> Optional[str]:
    """从本地配置获取默认 API"""
    config = load_local_config()
    return config.get("default_api")


# ============================================================
# 工具函数
# ============================================================

def generate_unique_id(length: int = 6) -> str:
    """生成唯一标识符"""
    return uuid.uuid4().hex[:length]


def get_timestamp_str() -> str:
    """获取时间戳字符串"""
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def make_unique_filename(base_name: str, extension: str = ".png", include_uuid: bool = True) -> str:
    """
    生成唯一文件名，包含时间戳和可选的 UUID
    
    Args:
        base_name: 基础文件名（不含扩展名）
        extension: 文件扩展名
        include_uuid: 是否包含 UUID
    
    Returns:
        唯一文件名，如: base_name_20260205_143052_a1b2c3.png
    """
    timestamp = get_timestamp_str()
    if include_uuid:
        unique_id = generate_unique_id()
        return f"{base_name}_{timestamp}_{unique_id}{extension}"
    else:
        return f"{base_name}_{timestamp}{extension}"


def get_session_output_dir() -> Path:
    """生成带有时间戳的新输出文件夹路径"""
    timestamp = get_timestamp_str()
    session_dir = BASE_OUTPUT_DIR / f"session_{timestamp}"
    return session_dir


# ============================================================
# API Key 管理（优先从本地配置读取）
# ============================================================

def get_gemini_api_key(provided_key: Optional[str] = None) -> str:
    """获取 Gemini API Key（优先级：命令行参数 > 本地配置 > 环境变量）"""
    if provided_key:
        return provided_key
    
    # 从本地项目配置读取（优先）
    config = load_local_config()
    if config.get("gemini", {}).get("api_key"):
        return config["gemini"]["api_key"]
    
    # 从环境变量读取
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return api_key
    
    raise ValueError(
        "未找到 GEMINI_API_KEY！请运行以下命令配置：\n"
        "  python universal_sticker_generator.py --setup\n\n"
        "或手动设置环境变量: export GEMINI_API_KEY='your-key'\n"
        "获取 API Key: https://aistudio.google.com/app/apikey"
    )


def get_jimeng_credentials(provided_ak: Optional[str] = None, provided_sk: Optional[str] = None) -> Tuple[str, str]:
    """获取即梦/火山引擎 AK/SK（优先级：命令行参数 > 本地配置 > 环境变量）"""
    if provided_ak and provided_sk:
        return provided_ak, provided_sk
    
    # 从本地项目配置读取（优先）
    config = load_local_config()
    jimeng_config = config.get("jimeng", {})
    ak = provided_ak or jimeng_config.get("ak")
    sk = provided_sk or jimeng_config.get("sk")
    
    if ak and sk:
        return ak, sk
    
    # 从环境变量读取
    ak = ak or os.environ.get("JIMENG_AK") or os.environ.get("VOLC_ACCESSKEY")
    sk = sk or os.environ.get("JIMENG_SK") or os.environ.get("VOLC_SECRETKEY")
    
    if ak and sk:
        return ak, sk
    
    raise ValueError(
        "未找到即梦 API 凭证！请运行以下命令配置：\n"
        "  python universal_sticker_generator.py --setup\n\n"
        "或手动设置环境变量:\n"
        "  export JIMENG_AK='your-access-key'\n"
        "  export JIMENG_SK='your-secret-key'\n"
        "获取凭证: https://console.volcengine.com/iam/keymanage/"
    )


def interactive_api_setup() -> Tuple[Optional[str], bool]:
    """
    交互式 API 配置引导
    配置会保存到项目本地文件: sticker_workspace/.sticker_config.json
    """
    print("\n" + "=" * 60)
    print("🎨 表情包生成器 - API 配置向导")
    print("=" * 60)
    
    # 加载现有配置
    config = load_local_config()
    current_api = config.get("default_api")
    
    if current_api:
        print(f"\n📌 当前配置的默认 API: {SUPPORTED_APIS[current_api]['name']}")
    
    print("\n📋 支持的 API 服务：")
    for i, (api_id, info) in enumerate(SUPPORTED_APIS.items(), 1):
        status = "✓ 已配置" if config.get(api_id) else ""
        print(f"  {i}. {info['name']} ({api_id}) {status}")
        print(f"     {info['description']}")
    
    print("\n请选择要配置的 API 服务 (输入数字或名称)：")
    choice = input("> ").strip().lower()
    
    # 解析选择
    api_choice = None
    if choice == "1" or choice == "gemini":
        api_choice = "gemini"
    elif choice == "2" or choice == "jimeng":
        api_choice = "jimeng"
    else:
        print("❌ 无效选择，默认使用 Gemini")
        api_choice = "gemini"
    
    print(f"\n✅ 已选择: {SUPPORTED_APIS[api_choice]['name']}")
    
    # 配置 API Key
    if api_choice == "gemini":
        existing_key = config.get("gemini", {}).get("api_key")
        if existing_key:
            print(f"🔑 已有配置 (以 {existing_key[:8]}... 开头)")
            print("是否重新配置？(y/N)")
            if input("> ").strip().lower() != 'y':
                config["default_api"] = api_choice
                save_local_config(config)
                print(f"✅ 已将默认 API 设置为 {SUPPORTED_APIS[api_choice]['name']}")
                return api_choice, True
        
        print("\n请输入您的 Gemini API Key：")
        print("获取地址: https://aistudio.google.com/app/apikey")
        key = input("> ").strip()
        
        if key:
            config["gemini"] = {"api_key": key}
            config["default_api"] = api_choice
            if save_local_config(config):
                print(f"✅ 配置已保存到: {LOCAL_CONFIG_FILE}")
                print(f"✅ 默认 API 已设置为: {SUPPORTED_APIS[api_choice]['name']}")
                return api_choice, True
        else:
            print("❌ 未提供 API Key")
            return None, False
    
    elif api_choice == "jimeng":
        existing_ak = config.get("jimeng", {}).get("ak")
        if existing_ak:
            print(f"🔑 已有配置 (AK 以 {existing_ak[:8]}... 开头)")
            print("是否重新配置？(y/N)")
            if input("> ").strip().lower() != 'y':
                config["default_api"] = api_choice
                save_local_config(config)
                print(f"✅ 已将默认 API 设置为 {SUPPORTED_APIS[api_choice]['name']}")
                return api_choice, True
        
        print("\n请输入您的火山引擎 Access Key (AK)：")
        print("获取地址: https://console.volcengine.com/iam/keymanage/")
        ak = input("> ").strip()
        
        print("请输入您的火山引擎 Secret Key (SK)：")
        sk = input("> ").strip()
        
        if ak and sk:
            config["jimeng"] = {"ak": ak, "sk": sk}
            config["default_api"] = api_choice
            if save_local_config(config):
                print(f"✅ 配置已保存到: {LOCAL_CONFIG_FILE}")
                print(f"✅ 默认 API 已设置为: {SUPPORTED_APIS[api_choice]['name']}")
                return api_choice, True
        else:
            print("❌ 未提供完整凭证")
            return None, False
    
    return api_choice, True


def show_current_config():
    """显示当前配置状态"""
    config = load_local_config()
    
    print("\n" + "=" * 60)
    print("📋 当前 API 配置状态")
    print("=" * 60)
    print(f"配置文件: {LOCAL_CONFIG_FILE}")
    
    if not config:
        print("\n⚠️  尚未配置，请运行: python universal_sticker_generator.py --setup")
        return
    
    default_api = config.get("default_api")
    print(f"\n默认 API: {SUPPORTED_APIS.get(default_api, {}).get('name', '未设置')}")
    
    print("\n已配置的服务：")
    for api_id, info in SUPPORTED_APIS.items():
        api_config = config.get(api_id, {})
        if api_config:
            if api_id == "gemini" and api_config.get("api_key"):
                key = api_config["api_key"]
                print(f"  ✓ {info['name']}: API Key ({key[:8]}...)")
            elif api_id == "jimeng" and api_config.get("ak"):
                ak = api_config["ak"]
                print(f"  ✓ {info['name']}: AK ({ak[:8]}...)")
        else:
            print(f"  ✗ {info['name']}: 未配置")


# ============================================================
# 图片处理函数
# ============================================================

def process_image_for_wechat(
    image_bytes: bytes,
    target_size: int = WECHAT_STICKER_SIZE,
    output_format: str = "PNG"
) -> bytes:
    """将图片处理为微信表情包规范格式"""
    if not PIL_AVAILABLE:
        return image_bytes
    
    try:
        img = Image.open(io.BytesIO(image_bytes))
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # 居中裁剪为正方形
        width, height = img.size
        min_dim = min(width, height)
        left = (width - min_dim) // 2
        top = (height - min_dim) // 2
        img_cropped = img.crop((left, top, left + min_dim, top + min_dim))
        
        # 缩放
        img_resized = img_cropped.resize((target_size, target_size), Image.Resampling.LANCZOS)
        
        output_buffer = io.BytesIO()
        img_resized.save(output_buffer, format="PNG", optimize=True)
        return output_buffer.getvalue()
    except Exception as e:
        print(f"⚠️  图片处理失败: {e}")
        return image_bytes


def load_reference_image(image_path: str) -> Dict:
    """加载参考图片并转换为 base64"""
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"参考图片不存在: {image_path}")
    
    ext = path.suffix.lower()
    mime_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp"
    }
    mime_type = mime_types.get(ext, "image/png")
    
    with open(path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")
    
    return {"data": image_data, "mimeType": mime_type}


# ============================================================
# Gemini API 实现
# ============================================================

async def generate_image_gemini(
    prompt: str,
    api_key: str,
    reference_image: Optional[Dict] = None,
    aspect_ratio: str = "1:1",
    output_path: Optional[str] = None,
    session: Optional[aiohttp.ClientSession] = None,
    resize_to: Optional[int] = None,
    image_type: str = "sticker"
) -> Dict:
    """使用 Gemini API 生成图片"""
    url = f"{GEMINI_API_BASE}/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    
    parts = []
    
    if reference_image:
        parts.append({
            "inlineData": {
                "mimeType": reference_image["mimeType"],
                "data": reference_image["data"]
            }
        })
        generation_prompt = f"""Based on this reference image, create a cute chibi sticker illustration.
The character should closely match the features from the reference photo.

Generate an image: {prompt}"""
    else:
        generation_prompt = f"Generate an image: {prompt}"
    
    parts.append({"text": generation_prompt})
    
    # 添加宽高比提示
    ratio_hints = {
        "1:1": "square format, 1:1 aspect ratio",
        "16:9": "wide format, 16:9 aspect ratio",
        "9:16": "tall portrait format, 9:16 aspect ratio",
        "4:3": "4:3 aspect ratio",
        "3:4": "portrait 3:4 aspect ratio"
    }
    ratio_hint = ratio_hints.get(aspect_ratio, f"{aspect_ratio} aspect ratio")
    parts[-1]["text"] += f"\n\nIMPORTANT: Generate this image in {ratio_hint}."
    
    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
    }
    
    close_session = False
    if session is None:
        timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
        session = aiohttp.ClientSession(timeout=timeout)
        close_session = True
    
    try:
        async with session.post(url, json=payload, headers={"Content-Type": "application/json"}) as response:
            if response.status != 200:
                error_text = await response.text()
                return {"success": False, "error": f"API 错误 ({response.status}): {error_text}", "prompt": prompt}
            
            result = await response.json()
            
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    for part in candidate["content"]["parts"]:
                        if "inlineData" in part:
                            image_data = part["inlineData"]["data"]
                            
                            try:
                                image_bytes = base64.b64decode(image_data)
                            except Exception as e:
                                return {"success": False, "error": f"图片解码失败: {e}", "prompt": prompt}
                            
                            if len(image_bytes) < 1000:
                                return {"success": False, "error": "图片数据不完整", "prompt": prompt}
                            
                            # 处理图片
                            processed_bytes = image_bytes
                            final_size_info = "原始尺寸"
                            
                            if resize_to is not None and PIL_AVAILABLE:
                                if isinstance(resize_to, int):
                                    processed_bytes = process_image_for_wechat(image_bytes, target_size=resize_to)
                                    final_size_info = f"{resize_to}x{resize_to}"
                            elif PIL_AVAILABLE:
                                try:
                                    img = Image.open(io.BytesIO(image_bytes))
                                    final_size_info = f"{img.width}x{img.height} (原始)"
                                except:
                                    pass
                            
                            if output_path:
                                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                                with open(output_path, "wb") as f:
                                    f.write(processed_bytes)
                                    f.flush()
                                    os.fsync(f.fileno())
                                
                                return {
                                    "success": True,
                                    "output_path": output_path,
                                    "mime_type": "image/png",
                                    "file_size": os.path.getsize(output_path),
                                    "final_size": final_size_info,
                                    "prompt": prompt,
                                    "api": "gemini"
                                }
                            else:
                                return {
                                    "success": True,
                                    "image_data": image_data,
                                    "mime_type": "image/png",
                                    "prompt": prompt,
                                    "api": "gemini"
                                }
            
            return {"success": False, "error": "响应中未找到图片数据", "prompt": prompt}
    
    finally:
        if close_session:
            await session.close()


# ============================================================
# 即梦 API 实现 (火山引擎签名)
# ============================================================

def sign_request_v4(ak: str, sk: str, method: str, host: str, path: str, 
                    query_params: dict, headers: dict, body: str) -> dict:
    """火山引擎 API V4 签名"""
    
    # 当前时间
    now = datetime.now(timezone.utc)
    date_str = now.strftime('%Y%m%d')
    datetime_str = now.strftime('%Y%m%dT%H%M%SZ')
    
    # 更新 headers
    headers['X-Date'] = datetime_str
    headers['Host'] = host
    
    # 1. 创建规范请求
    canonical_uri = path
    canonical_querystring = urlencode(sorted(query_params.items()))
    
    signed_headers = ['host', 'x-date', 'x-content-sha256', 'content-type']
    
    # 计算 body hash
    body_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()
    headers['X-Content-Sha256'] = body_hash
    
    canonical_headers = '\n'.join([f"{h}:{headers.get(h.title().replace('X-', 'X-'), headers.get(h, ''))}" 
                                   for h in signed_headers]) + '\n'
    signed_headers_str = ';'.join(signed_headers)
    
    canonical_request = f"{method}\n{canonical_uri}\n{canonical_querystring}\n{canonical_headers}\n{signed_headers_str}\n{body_hash}"
    
    # 2. 创建待签名字符串
    algorithm = 'HMAC-SHA256'
    credential_scope = f"{date_str}/{JIMENG_REGION}/{JIMENG_SERVICE}/request"
    hashed_canonical_request = hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()
    
    string_to_sign = f"{algorithm}\n{datetime_str}\n{credential_scope}\n{hashed_canonical_request}"
    
    # 3. 计算签名
    def hmac_sha256(key: bytes, msg: str) -> bytes:
        return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()
    
    k_date = hmac_sha256(sk.encode('utf-8'), date_str)
    k_region = hmac_sha256(k_date, JIMENG_REGION)
    k_service = hmac_sha256(k_region, JIMENG_SERVICE)
    k_signing = hmac_sha256(k_service, "request")
    
    signature = hmac.new(k_signing, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()
    
    # 4. 构建 Authorization header
    authorization = f"{algorithm} Credential={ak}/{credential_scope}, SignedHeaders={signed_headers_str}, Signature={signature}"
    headers['Authorization'] = authorization
    
    return headers


async def generate_image_jimeng(
    prompt: str,
    ak: str,
    sk: str,
    reference_image: Optional[Dict] = None,
    aspect_ratio: str = "1:1",
    output_path: Optional[str] = None,
    session: Optional[aiohttp.ClientSession] = None,
    resize_to: Optional[int] = None,
    image_type: str = "sticker",
    model_version: str = "general_v2.1_L"
) -> Dict:
    """使用即梦 API 生成图片"""
    
    # 宽高比映射
    ratio_map = {
        "1:1": (1024, 1024),
        "16:9": (1280, 720),
        "9:16": (720, 1280),
        "4:3": (1024, 768),
        "3:4": (768, 1024)
    }
    width, height = ratio_map.get(aspect_ratio, (1024, 1024))
    
    # 构建请求
    path = "/"
    query_params = {
        "Action": "CVSync2AsyncSubmitTask",
        "Version": "2022-08-31"
    }
    
    # 请求体
    body_dict = {
        "req_key": "jimeng_high_aes_general_v21_L",
        "prompt": prompt,
        "model_version": model_version,
        "width": width,
        "height": height,
        "use_sr": True,
        "return_url": True
    }
    
    # 如果有参考图片，使用图生图
    if reference_image:
        body_dict["req_key"] = "jimeng_high_aes_general_v21_L"
        body_dict["binary_data_base64"] = [reference_image["data"]]
    
    body = json.dumps(body_dict)
    
    headers = {
        "Content-Type": "application/json"
    }
    
    # 签名
    signed_headers = sign_request_v4(ak, sk, "POST", JIMENG_API_HOST, path, query_params, headers, body)
    
    url = f"{JIMENG_API_BASE}{path}?{urlencode(query_params)}"
    
    close_session = False
    if session is None:
        timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
        session = aiohttp.ClientSession(timeout=timeout)
        close_session = True
    
    try:
        # 提交任务
        async with session.post(url, data=body, headers=signed_headers) as response:
            if response.status != 200:
                error_text = await response.text()
                return {"success": False, "error": f"提交任务失败 ({response.status}): {error_text}", "prompt": prompt}
            
            result = await response.json()
            
            if result.get("code") != 10000:
                return {"success": False, "error": f"API 错误: {result.get('message', '未知错误')}", "prompt": prompt}
            
            task_id = result.get("data", {}).get("task_id")
            if not task_id:
                # 同步返回结果
                data = result.get("data", {})
                image_urls = data.get("image_urls", [])
                binary_data = data.get("binary_data_base64", [])
                
                if image_urls:
                    # 下载图片
                    async with session.get(image_urls[0]) as img_response:
                        if img_response.status == 200:
                            image_bytes = await img_response.read()
                        else:
                            return {"success": False, "error": "下载图片失败", "prompt": prompt}
                elif binary_data:
                    image_bytes = base64.b64decode(binary_data[0])
                else:
                    return {"success": False, "error": "响应中未找到图片数据", "prompt": prompt}
            else:
                # 异步任务，需要轮询
                query_params_get = {
                    "Action": "CVSync2AsyncGetResult",
                    "Version": "2022-08-31"
                }
                get_body = json.dumps({"req_key": body_dict["req_key"], "task_id": task_id})
                
                for _ in range(60):  # 最多等待 60 次
                    await asyncio.sleep(2)
                    
                    get_headers = {"Content-Type": "application/json"}
                    signed_get_headers = sign_request_v4(ak, sk, "POST", JIMENG_API_HOST, path, 
                                                         query_params_get, get_headers, get_body)
                    get_url = f"{JIMENG_API_BASE}{path}?{urlencode(query_params_get)}"
                    
                    async with session.post(get_url, data=get_body, headers=signed_get_headers) as get_response:
                        if get_response.status == 200:
                            get_result = await get_response.json()
                            status = get_result.get("data", {}).get("status")
                            
                            if status == "done":
                                data = get_result.get("data", {})
                                image_urls = data.get("image_urls", [])
                                binary_data = data.get("binary_data_base64", [])
                                
                                if image_urls:
                                    async with session.get(image_urls[0]) as img_response:
                                        if img_response.status == 200:
                                            image_bytes = await img_response.read()
                                            break
                                elif binary_data:
                                    image_bytes = base64.b64decode(binary_data[0])
                                    break
                            elif status == "failed":
                                return {"success": False, "error": "任务执行失败", "prompt": prompt}
                else:
                    return {"success": False, "error": "任务超时", "prompt": prompt}
            
            # 处理图片
            final_size_info = "原始尺寸"
            processed_bytes = image_bytes
            
            if resize_to is not None and PIL_AVAILABLE:
                if isinstance(resize_to, int):
                    processed_bytes = process_image_for_wechat(image_bytes, target_size=resize_to)
                    final_size_info = f"{resize_to}x{resize_to}"
            elif PIL_AVAILABLE:
                try:
                    img = Image.open(io.BytesIO(image_bytes))
                    final_size_info = f"{img.width}x{img.height} (原始)"
                except:
                    pass
            
            if output_path:
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(processed_bytes)
                    f.flush()
                    os.fsync(f.fileno())
                
                return {
                    "success": True,
                    "output_path": output_path,
                    "mime_type": "image/png",
                    "file_size": os.path.getsize(output_path),
                    "final_size": final_size_info,
                    "prompt": prompt,
                    "api": "jimeng"
                }
            else:
                return {
                    "success": True,
                    "image_data": base64.b64encode(processed_bytes).decode(),
                    "mime_type": "image/png",
                    "prompt": prompt,
                    "api": "jimeng"
                }
    
    except Exception as e:
        return {"success": False, "error": f"请求异常: {str(e)}", "prompt": prompt}
    
    finally:
        if close_session:
            await session.close()


# ============================================================
# 统一生成接口
# ============================================================

async def generate_image(
    prompt: str,
    api: str,
    output_path: Optional[str] = None,
    reference_image: Optional[Dict] = None,
    aspect_ratio: str = "1:1",
    resize_to: Optional[int] = None,
    image_type: str = "sticker",
    session: Optional[aiohttp.ClientSession] = None,
    # API 凭证
    gemini_api_key: Optional[str] = None,
    jimeng_ak: Optional[str] = None,
    jimeng_sk: Optional[str] = None,
    **kwargs
) -> Dict:
    """
    统一的图片生成接口
    
    Args:
        prompt: 生成提示词
        api: API 类型 ("gemini" 或 "jimeng")
        output_path: 输出文件路径（自动添加唯一标识）
        reference_image: 参考图片
        aspect_ratio: 宽高比
        resize_to: 目标尺寸
        image_type: 图片类型
        session: aiohttp session
        gemini_api_key: Gemini API Key
        jimeng_ak: 即梦 AK
        jimeng_sk: 即梦 SK
    
    Returns:
        生成结果字典
    """
    
    # 处理输出路径，确保唯一性
    if output_path:
        path = Path(output_path)
        # 检查文件是否已存在，如果存在则添加时间戳
        if path.exists():
            base_name = path.stem
            extension = path.suffix
            output_path = str(path.parent / make_unique_filename(base_name, extension, include_uuid=True))
    
    if api == "gemini":
        api_key = get_gemini_api_key(gemini_api_key)
        return await generate_image_gemini(
            prompt=prompt,
            api_key=api_key,
            reference_image=reference_image,
            aspect_ratio=aspect_ratio,
            output_path=output_path,
            session=session,
            resize_to=resize_to,
            image_type=image_type
        )
    
    elif api == "jimeng":
        ak, sk = get_jimeng_credentials(jimeng_ak, jimeng_sk)
        return await generate_image_jimeng(
            prompt=prompt,
            ak=ak,
            sk=sk,
            reference_image=reference_image,
            aspect_ratio=aspect_ratio,
            output_path=output_path,
            session=session,
            resize_to=resize_to,
            image_type=image_type,
            **kwargs
        )
    
    else:
        return {"success": False, "error": f"不支持的 API: {api}", "prompt": prompt}


async def batch_generate(
    prompts: List[Dict],
    api: str,
    output_dir: str,
    reference_image: Optional[Dict] = None,
    max_concurrent: int = 1,
    skip_existing: bool = True,
    resize_to: Optional[int] = None,
    image_type: str = "sticker",
    # Character DNA 相关
    character_dna: Optional[Dict] = None,
    background_style: str = "sticker",
    reference_mode: str = "strict",
    # API 凭证
    gemini_api_key: Optional[str] = None,
    jimeng_ak: Optional[str] = None,
    jimeng_sk: Optional[str] = None,
    **kwargs
) -> List[Dict]:
    """
    批量生成图片，支持 Character DNA 注入以保持一致性
    
    Args:
        prompts: 生成任务列表，每个任务包含:
            - name/id: 任务名称
            - prompt: 表情动作描述 (如 "waving hello")
            - text: 可选配文 (如 "你好")
            - aspect_ratio: 可选宽高比
            - image_type: 可选图片类型
        api: API 类型
        output_dir: 输出目录
        reference_image: 参考图片
        max_concurrent: 最大并发数
        skip_existing: 是否跳过已存在文件
        resize_to: 目标尺寸
        image_type: 默认图片类型
        character_dna: 角色 DNA 配置（用于保持一致性）
        background_style: 背景风格
        reference_mode: 参考图使用模式
        gemini_api_key: Gemini API Key
        jimeng_ak: 即梦 AK
        jimeng_sk: 即梦 SK
    
    Returns:
        生成结果列表
    """
    results = []
    total = len(prompts)
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"🔌 使用 API: {SUPPORTED_APIS[api]['name']}")
    if character_dna:
        role_name = character_dna.get("role_name", "未命名角色")
        print(f"🎭 角色 DNA: {role_name}")
        print(f"🖼️  背景风格: {background_style}")
        print(f"📋 参考模式: {'严格还原' if reference_mode == 'strict' else '灵感衍生'}")
    if resize_to:
        print(f"📐 输出规格: {resize_to}x{resize_to} PNG")
    else:
        print(f"🖼️  保持原始尺寸模式")
    
    # 生成本批次的时间戳
    batch_timestamp = get_timestamp_str()
    
    timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
    
    async with aiohttp.ClientSession(timeout=timeout) as session:
        for i, item in enumerate(prompts):
            name = item.get("name") or item.get("id") or f"image_{i}"
            
            # 获取表情动作描述
            action_prompt = item.get("prompt") or item.get("action", "")
            text_overlay = item.get("text") or item.get("caption")
            item_bg_style = item.get("background_style", background_style)
            item_type = item.get("image_type", image_type)
            aspect_ratio = item.get("aspect_ratio", "1:1")
            
            # 构建完整 Prompt（整合 Character DNA）
            if character_dna:
                # 根据图片类型选择不同的 Prompt 构建方式
                if item_type == "banner":
                    full_prompt = build_banner_prompt(
                        character_dna=character_dna,
                        scene_description=action_prompt or "playful poses showcasing different emotions"
                    )
                elif item_type == "cover":
                    full_prompt = build_cover_prompt(
                        character_dna=character_dna,
                        pose_description=action_prompt or "signature cheerful pose"
                    )
                elif item_type == "icon":
                    full_prompt = build_icon_prompt(
                        character_dna=character_dna,
                        expression=action_prompt or "happy smiling face"
                    )
                else:
                    # 普通表情贴图
                    full_prompt = build_full_prompt(
                        action_prompt=action_prompt,
                        character_dna=character_dna,
                        background_style=item_bg_style,
                        text_overlay=text_overlay,
                        reference_mode=reference_mode
                    )
            else:
                # 没有 Character DNA，使用原始 prompt
                full_prompt = action_prompt
            
            # 生成带时间戳的文件名
            base_filename = item.get("filename") or item.get("output")
            if base_filename:
                path = Path(base_filename)
                output_filename = f"{path.stem}_{batch_timestamp}{path.suffix}"
            else:
                output_filename = f"{name}_{batch_timestamp}.png"
            
            output_path = os.path.join(output_dir, output_filename)
            
            # 检查是否跳过（基于 name 前缀匹配）
            if skip_existing:
                existing_files = list(Path(output_dir).glob(f"{name}_*.png"))
                if existing_files:
                    latest_file = max(existing_files, key=lambda p: p.stat().st_mtime)
                    file_size = latest_file.stat().st_size
                    if file_size >= 1000:
                        print(f"⏭️  [{i+1}/{total}] 跳过: {name} (已存在: {latest_file.name})")
                        results.append({
                            "success": True,
                            "output_path": str(latest_file),
                            "name": name,
                            "skipped": True,
                            "file_size": file_size,
                            "prompt": full_prompt
                        })
                        continue
            
            print(f"🎨 [{i+1}/{total}] 生成中: {name}...")
            if text_overlay:
                print(f"   📝 配文: {text_overlay}")
            start_time = asyncio.get_event_loop().time()
            
            result = await generate_image(
                prompt=full_prompt,
                api=api,
                output_path=output_path,
                reference_image=reference_image,
                aspect_ratio=aspect_ratio,
                resize_to=resize_to,
                image_type=item_type,
                session=session,
                gemini_api_key=gemini_api_key,
                jimeng_ak=jimeng_ak,
                jimeng_sk=jimeng_sk,
                **kwargs
            )
            
            elapsed_time = asyncio.get_event_loop().time() - start_time
            
            if result["success"]:
                size_info = result.get("final_size", "")
                actual_filename = Path(result.get("output_path", "")).name
                print(f"✅ [{i+1}/{total}] 完成: {actual_filename} ({size_info}, {elapsed_time:.1f}s)")
            else:
                print(f"❌ [{i+1}/{total}] 失败: {name} - {result.get('error', '未知错误')}")
            
            result["name"] = name
            result["elapsed_time"] = elapsed_time
            result["action_prompt"] = action_prompt
            result["text_overlay"] = text_overlay
            results.append(result)
            
            if max_concurrent == 1 and i < total - 1:
                await asyncio.sleep(2)
    
    return results


# ============================================================
# 命令行入口
# ============================================================

def print_api_info():
    """打印 API 信息"""
    print("\n" + "=" * 60)
    print("🎨 通用表情包生成器 - 支持的 API 服务")
    print("=" * 60)
    
    config = load_local_config()
    default_api = config.get("default_api")
    
    for api_id, info in SUPPORTED_APIS.items():
        is_default = " [默认]" if api_id == default_api else ""
        is_configured = " ✓" if config.get(api_id) else ""
        print(f"\n📌 {info['name']} ({api_id}){is_default}{is_configured}")
        print(f"   {info['description']}")
        print(f"   环境变量: {', '.join(info['env_keys'])}")
    
    print(f"\n📁 配置文件: {LOCAL_CONFIG_FILE}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="通用表情包图片生成工具 - 支持多 API 服务",
        epilog="""
示例:
  # 首次使用：配置 API
  python universal_sticker_generator.py --setup
  
  # 查看当前配置
  python universal_sticker_generator.py --show-config
  
  # 生成图片（自动使用已配置的默认 API）
  python universal_sticker_generator.py --prompt "cute cat" --output "cat.png"
  
  # 临时指定 API（不修改配置）
  python universal_sticker_generator.py --api jimeng --prompt "可爱的猫咪"
  
  # 批量生成
  python universal_sticker_generator.py --config stickers.json
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # API 配置与选择
    parser.add_argument("--setup", action="store_true",
                        help="配置 API 服务（交互式，配置会保存到本地）")
    parser.add_argument("--show-config", action="store_true",
                        help="显示当前 API 配置状态")
    parser.add_argument("--api", "-a", type=str, choices=["gemini", "jimeng"],
                        help="临时指定 API 服务（不修改已保存的配置）")
    parser.add_argument("--list-apis", action="store_true",
                        help="列出支持的 API 服务")
    
    # 生成参数
    parser.add_argument("--prompt", "-p", type=str, help="图片生成提示词")
    parser.add_argument("--reference", "-r", type=str, help="参考图片路径")
    parser.add_argument("--output", "-o", type=str, help="输出文件路径")
    parser.add_argument("--aspect-ratio", "-ar", type=str, default="1:1",
                        help="宽高比 (1:1, 16:9, 9:16, 4:3, 3:4)")
    parser.add_argument("--config", "-c", type=str, help="批量生成配置文件 (JSON)")
    parser.add_argument("--output-dir", "-d", type=str, help="批量生成输出目录")
    parser.add_argument("--max-concurrent", "-m", type=int, default=1,
                        help="最大并发数（默认 1）")
    parser.add_argument("--skip-existing", "-s", action="store_true", default=True,
                        help="跳过已存在的文件")
    parser.add_argument("--force", "-f", action="store_true",
                        help="强制重新生成")
    
    # 尺寸参数
    parser.add_argument("--resize", type=int, help="输出尺寸")
    parser.add_argument("--auto-resize", action="store_true",
                        help="自动调整为微信规范尺寸")
    parser.add_argument("--image-type", "-t", type=str, default="sticker",
                        choices=["sticker", "banner", "cover", "icon"],
                        help="图片类型")
    
    # API 凭证（临时覆盖）
    parser.add_argument("--api-key", "-k", type=str, help="Gemini API Key（临时使用）")
    parser.add_argument("--jimeng-ak", type=str, help="即梦 Access Key（临时使用）")
    parser.add_argument("--jimeng-sk", type=str, help="即梦 Secret Key（临时使用）")
    
    args = parser.parse_args()
    
    # 显示配置状态
    if args.show_config:
        show_current_config()
        return
    
    # 列出 API
    if args.list_apis:
        print_api_info()
        return
    
    # 配置向导
    if args.setup:
        api_choice, success = interactive_api_setup()
        if not success:
            sys.exit(1)
        
        # 配置完成后，询问是否继续生成
        if not args.prompt and not args.config:
            print("\n配置完成！您可以：")
            print("  1. 继续生成图片（输入提示词）")
            print("  2. 退出（直接回车）")
            prompt = input("\n请输入提示词 > ").strip()
            if prompt:
                args.prompt = prompt
                args.api = api_choice
            else:
                print("\n✅ 配置已保存，下次运行时将自动使用。")
                return
        else:
            args.api = api_choice
    
    # 确定使用的 API（优先级：命令行参数 > 本地配置）
    if not args.api:
        default_api = get_default_api_from_config()
        if default_api:
            args.api = default_api
            print(f"📌 使用已配置的默认 API: {SUPPORTED_APIS[args.api]['name']}")
        else:
            # 没有配置，提示用户先配置
            print("❌ 尚未配置 API 服务！")
            print("\n请先运行配置向导：")
            print("  python universal_sticker_generator.py --setup")
            print("\n或临时指定 API：")
            print("  python universal_sticker_generator.py --api gemini --prompt \"...\"")
            sys.exit(1)
    
    # 如果没有指定任何生成任务，显示帮助
    if not args.prompt and not args.config:
        print_api_info()
        parser.print_help()
        return
    
    # 确保工作目录存在
    REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
    BASE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 确定输出目录
    output_dir = args.output_dir or str(get_session_output_dir())
    
    # 确定尺寸调整
    resize_to = None
    if args.auto_resize:
        if args.image_type == "banner":
            resize_to = "banner"
        elif args.image_type == "icon":
            resize_to = WECHAT_ICON_SIZE
        else:
            resize_to = WECHAT_STICKER_SIZE
    elif args.resize:
        resize_to = args.resize
    
    # 加载参考图片
    reference_image = None
    if args.reference:
        ref_path = args.reference
        if not os.path.isabs(ref_path) and not os.path.exists(ref_path):
            alt_path = REFERENCE_DIR / ref_path
            if alt_path.exists():
                ref_path = str(alt_path)
        reference_image = load_reference_image(ref_path)
        print(f"📷 已加载参考图片: {ref_path}")
    
    print(f"\n🔌 使用 API: {SUPPORTED_APIS[args.api]['name']}")
    
    # 批量生成
    if args.config:
        with open(args.config, "r", encoding="utf-8") as f:
            config = json.load(f)
        prompts = config.get("prompts", [])
        
        config_output_dir = config.get("output_dir")
        if config_output_dir and os.path.isabs(config_output_dir):
            output_dir = config_output_dir
        
        print(f"📁 输出目录: {output_dir}")
        print(f"📋 共 {len(prompts)} 个任务")
        
        skip_existing = args.skip_existing and not args.force
        
        # 从配置文件读取 Character DNA 和风格设置
        character_dna = config.get("character_dna")
        background_style = config.get("background_style", "sticker")
        reference_mode = config.get("reference_mode", "strict")
        
        if character_dna:
            print(f"\n🎭 已加载角色 DNA 配置:")
            print(f"   角色名称: {character_dna.get('role_name', '未命名')}")
            print(f"   角色定位: {character_dna.get('role_type', '未设置')}")
            if character_dna.get("style_positioning", {}).get("art_style"):
                print(f"   画风定位: {character_dna['style_positioning']['art_style']}")
        
        results = asyncio.run(batch_generate(
            prompts=prompts,
            api=args.api,
            output_dir=output_dir,
            reference_image=reference_image,
            max_concurrent=args.max_concurrent,
            skip_existing=skip_existing,
            resize_to=resize_to,
            image_type=args.image_type,
            character_dna=character_dna,
            background_style=background_style,
            reference_mode=reference_mode,
            gemini_api_key=args.api_key,
            jimeng_ak=args.jimeng_ak,
            jimeng_sk=args.jimeng_sk
        ))
        
        # 保存报告（包含 Character DNA 信息）
        report = {
            "timestamp": get_timestamp_str(),
            "api": args.api,
            "character_dna": character_dna,
            "background_style": background_style,
            "reference_mode": reference_mode,
            "results": results
        }
        report_path = os.path.join(output_dir, f"generation_report_{get_timestamp_str()}.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"📄 报告已保存: {report_path}")
        
        # 统计
        success_count = sum(1 for r in results if r.get("success"))
        skip_count = sum(1 for r in results if r.get("skipped"))
        fail_count = len(results) - success_count
        print(f"\n🎉 完成! 成功: {success_count} (跳过: {skip_count}), 失败: {fail_count}")
    
    # 单张生成
    elif args.prompt:
        if args.output:
            output_path = args.output
            if not os.path.isabs(output_path) and os.path.dirname(output_path) == "":
                output_path = os.path.join(output_dir, output_path)
        else:
            output_path = os.path.join(output_dir, make_unique_filename("output", ".png"))
        
        print(f"📁 输出路径: {output_path}")
        
        result = asyncio.run(generate_image(
            prompt=args.prompt,
            api=args.api,
            output_path=output_path,
            reference_image=reference_image,
            aspect_ratio=args.aspect_ratio,
            resize_to=resize_to,
            image_type=args.image_type,
            gemini_api_key=args.api_key,
            jimeng_ak=args.jimeng_ak,
            jimeng_sk=args.jimeng_sk
        ))
        
        if result["success"]:
            size_info = result.get("final_size", "")
            print(f"✅ 生成成功: {result['output_path']} ({size_info})")
        else:
            print(f"❌ 生成失败: {result.get('error', '未知错误')}")
            sys.exit(1)
    
    else:
        print_api_info()
        parser.print_help()


if __name__ == "__main__":
    main()
