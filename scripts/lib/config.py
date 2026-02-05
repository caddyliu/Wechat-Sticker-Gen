"""
配置管理模块
Configuration Management Module

包含：
- API 配置常量
- 路径配置
- 本地配置文件管理
- API 凭证获取
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Tuple

# ============================================================
# API 配置常量
# ============================================================

# Gemini API 配置
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_MODEL = "nano-banana-pro-preview"

# 即梦/火山引擎 API 配置
JIMENG_API_HOST = "visual.volcengineapi.com"
JIMENG_API_BASE = f"https://{JIMENG_API_HOST}"
JIMENG_REGION = "cn-north-1"
JIMENG_SERVICE = "cv"

# 豆包/火山方舟 API 配置
DOUBAO_API_BASE = "https://ark.cn-beijing.volces.com/api/v3"
DOUBAO_MODEL = "doubao-seedream-4-5-251128"

# 支持的 API 列表
SUPPORTED_APIS = {
    "gemini": {
        "name": "Google Gemini",
        "description": "Google 的 AI 图片生成服务，使用 banana pro 模型",
        "env_keys": ["GEMINI_API_KEY"],
    },
    "jimeng": {
        "name": "即梦 AI (火山引擎)",
        "description": "字节跳动的 AI 图片生成服务，需要火山引擎 AK/SK",
        "env_keys": ["JIMENG_AK", "JIMENG_SK"],
    },
    "doubao": {
        "name": "豆包 Seedream (火山方舟)",
        "description": "字节跳动豆包 Seedream 4.5 文生图模型，使用 API Key 认证",
        "env_keys": ["DOUBAO_API_KEY"],
    }
}

# ============================================================
# 路径配置
# ============================================================

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent.parent.parent.parent  # lib -> scripts -> skill -> project root
WORKSPACE_DIR = PROJECT_ROOT
REFERENCE_DIR = WORKSPACE_DIR / "reference"
BASE_OUTPUT_DIR = WORKSPACE_DIR / "output"

# 本地配置文件路径
LOCAL_CONFIG_FILE = WORKSPACE_DIR / ".sticker_config.json"

# ============================================================
# 微信表情包规范
# ============================================================

WECHAT_STICKER_SIZE = 240
WECHAT_BANNER_SIZE = (750, 400)
WECHAT_COVER_SIZE = 240
WECHAT_ICON_SIZE = 50

# ============================================================
# Prompt 相关常量
# ============================================================

# 背景风格 Prompt Suffix 模板
BACKGROUND_STYLE_SUFFIX = {
    "sticker": "STRICTLY PURE WHITE BACKGROUND (#FFFFFF), SINGLE CHARACTER ONLY - absolutely no other people or figures in the scene, with a clean white contour border for die-cut sticker look, vector style, 2d, flat, isolated character design",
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
# 本地配置管理
# ============================================================

def load_local_config() -> Dict:
    """加载项目本地配置文件"""
    if LOCAL_CONFIG_FILE.exists():
        try:
            with open(LOCAL_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  读取配置文件失败: {e}")
    return {}


def save_local_config(config: Dict) -> bool:
    """保存配置到项目本地文件"""
    try:
        LOCAL_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        with open(LOCAL_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        # 添加到 .gitignore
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
# API Key 管理
# ============================================================

def get_gemini_api_key(provided_key: Optional[str] = None) -> str:
    """获取 Gemini API Key（优先级：参数 > 本地配置 > 环境变量）"""
    if provided_key:
        return provided_key
    
    config = load_local_config()
    if config.get("gemini", {}).get("api_key"):
        return config["gemini"]["api_key"]
    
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
    """获取即梦/火山引擎 AK/SK（优先级：参数 > 本地配置 > 环境变量）"""
    if provided_ak and provided_sk:
        return provided_ak, provided_sk
    
    config = load_local_config()
    jimeng_config = config.get("jimeng", {})
    ak = provided_ak or jimeng_config.get("ak")
    sk = provided_sk or jimeng_config.get("sk")
    
    if ak and sk:
        return ak, sk
    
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


def get_doubao_api_key(provided_key: Optional[str] = None) -> str:
    """获取豆包 API Key（优先级：参数 > 本地配置 > 环境变量）"""
    if provided_key:
        return provided_key
    
    config = load_local_config()
    if config.get("doubao", {}).get("api_key"):
        return config["doubao"]["api_key"]
    
    api_key = os.environ.get("DOUBAO_API_KEY")
    if api_key:
        return api_key
    
    raise ValueError(
        "未找到 DOUBAO_API_KEY！请运行以下命令配置：\n"
        "  python universal_sticker_generator.py --setup\n\n"
        "或手动设置环境变量: export DOUBAO_API_KEY='your-key'\n"
        "获取 API Key: https://console.volcengine.com/ark"
    )


# ============================================================
# 交互式配置
# ============================================================

def interactive_api_setup() -> Tuple[Optional[str], bool]:
    """交互式 API 配置引导"""
    print("\n" + "=" * 60)
    print("🎨 表情包生成器 - API 配置向导")
    print("=" * 60)
    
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
    
    api_choice = None
    if choice == "1" or choice == "gemini":
        api_choice = "gemini"
    elif choice == "2" or choice == "jimeng":
        api_choice = "jimeng"
    elif choice == "3" or choice == "doubao":
        api_choice = "doubao"
    else:
        print("❌ 无效选择，默认使用 Gemini")
        api_choice = "gemini"
    
    print(f"\n✅ 已选择: {SUPPORTED_APIS[api_choice]['name']}")
    
    # 配置各 API 的凭证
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
                return api_choice, True
        else:
            print("❌ 未提供完整凭证")
            return None, False
    
    elif api_choice == "doubao":
        existing_key = config.get("doubao", {}).get("api_key")
        if existing_key:
            print(f"🔑 已有配置 (以 {existing_key[:8]}... 开头)")
            print("是否重新配置？(y/N)")
            if input("> ").strip().lower() != 'y':
                config["default_api"] = api_choice
                save_local_config(config)
                print(f"✅ 已将默认 API 设置为 {SUPPORTED_APIS[api_choice]['name']}")
                return api_choice, True
        
        print("\n请输入您的豆包 API Key (Bearer Token)：")
        print("获取地址: https://console.volcengine.com/ark")
        key = input("> ").strip()
        
        if key:
            config["doubao"] = {"api_key": key}
            config["default_api"] = api_choice
            if save_local_config(config):
                print(f"✅ 配置已保存到: {LOCAL_CONFIG_FILE}")
                return api_choice, True
        else:
            print("❌ 未提供 API Key")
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
            elif api_id == "doubao" and api_config.get("api_key"):
                key = api_config["api_key"]
                print(f"  ✓ {info['name']}: API Key ({key[:8]}...)")
        else:
            print(f"  ✗ {info['name']}: 未配置")
