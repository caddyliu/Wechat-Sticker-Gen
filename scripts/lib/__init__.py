"""
表情包生成器核心库
Universal Sticker Generator Core Library

将大型脚本拆分为模块化结构：
- config.py: 配置管理、常量定义
- prompt_builder.py: Prompt 构建（Character DNA、背景风格等）
- api_gemini.py: Gemini API 实现
- api_jimeng.py: 即梦 API 实现
- api_doubao.py: 豆包 API 实现
- image_utils.py: 图片处理工具
"""

from .config import (
    # 常量
    SUPPORTED_APIS,
    BACKGROUND_STYLE_SUFFIX,
    CONSISTENCY_LOCK_KEYWORDS,
    WECHAT_STICKER_SIZE,
    WECHAT_BANNER_SIZE,
    WECHAT_COVER_SIZE,
    WECHAT_ICON_SIZE,
    # 路径
    WORKSPACE_DIR,
    REFERENCE_DIR,
    BASE_OUTPUT_DIR,
    LOCAL_CONFIG_FILE,
    # 配置函数
    load_local_config,
    save_local_config,
    get_default_api_from_config,
    get_gemini_api_key,
    get_jimeng_credentials,
    get_doubao_api_key,
    interactive_api_setup,
    show_current_config,
)

from .prompt_builder import (
    build_character_dna_prompt,
    build_full_prompt,
    build_banner_prompt,
    build_cover_prompt,
    build_icon_prompt,
)

from .image_utils import (
    generate_unique_id,
    get_timestamp_str,
    make_unique_filename,
    get_session_output_dir,
    process_image_for_wechat,
    load_reference_image,
    PIL_AVAILABLE,
)

from .api_gemini import generate_image_gemini
from .api_jimeng import generate_image_jimeng
from .api_doubao import generate_image_doubao

__all__ = [
    # Config
    "SUPPORTED_APIS",
    "BACKGROUND_STYLE_SUFFIX",
    "CONSISTENCY_LOCK_KEYWORDS",
    "WECHAT_STICKER_SIZE",
    "WECHAT_BANNER_SIZE",
    "WECHAT_COVER_SIZE",
    "WECHAT_ICON_SIZE",
    "WORKSPACE_DIR",
    "REFERENCE_DIR",
    "BASE_OUTPUT_DIR",
    "LOCAL_CONFIG_FILE",
    "load_local_config",
    "save_local_config",
    "get_default_api_from_config",
    "get_gemini_api_key",
    "get_jimeng_credentials",
    "get_doubao_api_key",
    "interactive_api_setup",
    "show_current_config",
    # Prompt Builder
    "build_character_dna_prompt",
    "build_full_prompt",
    "build_banner_prompt",
    "build_cover_prompt",
    "build_icon_prompt",
    # Image Utils
    "generate_unique_id",
    "get_timestamp_str",
    "make_unique_filename",
    "get_session_output_dir",
    "process_image_for_wechat",
    "load_reference_image",
    "PIL_AVAILABLE",
    # APIs
    "generate_image_gemini",
    "generate_image_jimeng",
    "generate_image_doubao",
]
