"""
图片处理工具模块
Image Utilities Module

包含：
- 唯一 ID 和时间戳生成
- 文件名生成
- 图片加载和处理
- 微信规范转换
"""

import os
import io
import uuid
import base64
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

from .config import BASE_OUTPUT_DIR, WECHAT_STICKER_SIZE

# 尝试导入 PIL
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️  警告: 未安装 Pillow，无法进行图片尺寸调整。")
    print("   请安装 Pillow: pip install Pillow")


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


def process_image_for_wechat(
    image_bytes: bytes,
    target_size: int = WECHAT_STICKER_SIZE,
    output_format: str = "PNG"
) -> bytes:
    """
    将图片处理为微信表情包规范格式
    
    Args:
        image_bytes: 原始图片字节
        target_size: 目标尺寸
        output_format: 输出格式
    
    Returns:
        处理后的图片字节
    """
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
    """
    加载参考图片并转换为 base64
    
    Args:
        image_path: 图片路径
    
    Returns:
        包含 data 和 mimeType 的字典
    """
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
