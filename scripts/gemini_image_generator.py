#!/usr/bin/env python3
"""
Gemini 图片生成脚本 (支持参考图片)
用于调用 Google Gemini API 生成表情包图片

使用方法:
    # 单张生成（带参考图）
    python gemini_image_generator.py --prompt "your prompt" --reference "ref.png" --output "output.png"
    
    # 批量生成（带参考图）
    python gemini_image_generator.py --config config.json --reference "ref.png"
    
    # 指定输出尺寸（微信表情包规范）
    python gemini_image_generator.py --prompt "..." --output "out.png" --resize 240
    
环境变量:
    GEMINI_API_KEY: your-api-key

工作目录:
    参考图片: {项目根目录}/sticker_workspace/reference/
    输出图片: {项目根目录}/sticker_workspace/output/

微信表情包规范:
    - 表情图片: 240x240 像素, PNG 格式, 透明背景
    - 横幅: 750x400 像素 (15:8)
    - 封面: 240x240 像素
    - 图标: 50x50 像素
"""

import os
import sys
import json
import base64
import argparse
import asyncio
import aiohttp
import io
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Tuple

# 尝试导入 PIL，用于图片后处理
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️  警告: 未安装 Pillow，无法进行图片尺寸调整。")
    print("   微信平台规范要求：表情 240x240，横幅 750x400，图标 50x50")
    print("   请安装 Pillow: pip install Pillow")
    print("   否则输出的图片将不符合微信规范，无法上传！")

# Gemini API 配置
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_MODEL = "nano-banana-pro-preview"  # nanobanana pro 图片生成模型

# 工作目录配置（相对于脚本位置）
SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent.parent.parent.parent  # 从 .codebuddy/skills/emoji-sticker-designer/scripts 回到项目根目录
WORKSPACE_DIR = PROJECT_ROOT / "sticker_workspace"
REFERENCE_DIR = WORKSPACE_DIR / "reference"

# 默认基础输出目录
BASE_OUTPUT_DIR = WORKSPACE_DIR / "output"

# 微信表情包规范尺寸
WECHAT_STICKER_SIZE = 240  # 表情图片: 240x240
WECHAT_BANNER_SIZE = (750, 400)  # 横幅: 750x400
WECHAT_COVER_SIZE = 240  # 封面: 240x240
WECHAT_ICON_SIZE = 50  # 图标: 50x50

def get_session_output_dir() -> Path:
    """生成带有时间戳的新输出文件夹路径"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    session_dir = BASE_OUTPUT_DIR / f"session_{timestamp}"
    return session_dir

def process_image_for_wechat(
    image_bytes: bytes,
    target_size: int = WECHAT_STICKER_SIZE,
    output_format: str = "PNG",
    maintain_transparency: bool = True
) -> bytes:
    """
    将图片处理为微信表情包规范格式
    
    Args:
        image_bytes: 原始图片字节数据
        target_size: 目标尺寸（正方形边长），默认 240
        output_format: 输出格式，默认 PNG
        maintain_transparency: 是否保持透明背景
    
    Returns:
        处理后的图片字节数据
    """
    if not PIL_AVAILABLE:
        print("⚠️  Pillow 未安装，跳过图片尺寸调整")
        return image_bytes
    
    try:
        # 从字节数据加载图片
        img = Image.open(io.BytesIO(image_bytes))
        
        # 转换为 RGBA 以支持透明背景
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # 计算裁剪区域（居中裁剪为正方形）
        width, height = img.size
        min_dim = min(width, height)
        left = (width - min_dim) // 2
        top = (height - min_dim) // 2
        right = left + min_dim
        bottom = top + min_dim
        
        # 裁剪为正方形
        img_cropped = img.crop((left, top, right, bottom))
        
        # 缩放到目标尺寸
        img_resized = img_cropped.resize((target_size, target_size), Image.Resampling.LANCZOS)
        
        # 保存到字节流
        output_buffer = io.BytesIO()
        if output_format.upper() == "PNG":
            img_resized.save(output_buffer, format="PNG", optimize=True)
        else:
            # 如果不是 PNG，转换为 RGB（不支持透明）
            if img_resized.mode == 'RGBA':
                # 创建白色背景
                background = Image.new('RGB', img_resized.size, (255, 255, 255))
                background.paste(img_resized, mask=img_resized.split()[3])
                background.save(output_buffer, format=output_format)
            else:
                img_resized.save(output_buffer, format=output_format)
        
        return output_buffer.getvalue()
        
    except Exception as e:
        print(f"⚠️  图片处理失败: {e}，返回原始图片")
        return image_bytes

def process_banner_for_wechat(
    image_bytes: bytes,
    target_size: Tuple[int, int] = WECHAT_BANNER_SIZE
) -> bytes:
    """
    将图片处理为微信横幅规范格式 (750x400)
    
    Args:
        image_bytes: 原始图片字节数据
        target_size: 目标尺寸，默认 (750, 400)
    
    Returns:
        处理后的图片字节数据
    """
    if not PIL_AVAILABLE:
        print("⚠️  Pillow 未安装，跳过图片尺寸调整")
        return image_bytes
    
    try:
        img = Image.open(io.BytesIO(image_bytes))
        
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # 计算目标宽高比
        target_ratio = target_size[0] / target_size[1]  # 750/400 = 1.875
        current_ratio = img.width / img.height
        
        # 根据比例裁剪
        if current_ratio > target_ratio:
            # 图片太宽，裁剪两边
            new_width = int(img.height * target_ratio)
            left = (img.width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img.height))
        else:
            # 图片太高，裁剪上下
            new_height = int(img.width / target_ratio)
            top = (img.height - new_height) // 2
            img = img.crop((0, top, img.width, top + new_height))
        
        # 缩放到目标尺寸
        img_resized = img.resize(target_size, Image.Resampling.LANCZOS)
        
        output_buffer = io.BytesIO()
        img_resized.save(output_buffer, format="PNG", optimize=True)
        return output_buffer.getvalue()
        
    except Exception as e:
        print(f"⚠️  横幅处理失败: {e}，返回原始图片")
        return image_bytes


def verify_image_specs(image_path: str, expected_type: str = "sticker") -> dict:
    """
    验证图片是否符合微信规范
    
    Args:
        image_path: 图片文件路径
        expected_type: 期望的图片类型 (sticker, banner, cover, icon)
    
    Returns:
        验证结果字典
    """
    result = {
        "valid": False,
        "path": image_path,
        "expected_type": expected_type,
        "errors": [],
        "warnings": []
    }
    
    if not PIL_AVAILABLE:
        result["warnings"].append("Pillow 未安装，无法验证图片尺寸")
        return result
    
    if not os.path.exists(image_path):
        result["errors"].append(f"文件不存在: {image_path}")
        return result
    
    try:
        img = Image.open(image_path)
        width, height = img.size
        fmt = img.format
        
        result["actual_size"] = f"{width}x{height}"
        result["actual_format"] = fmt
        
        # 根据类型检查规范
        if expected_type == "sticker" or expected_type == "cover":
            expected_size = (WECHAT_STICKER_SIZE, WECHAT_STICKER_SIZE)
            if (width, height) != expected_size:
                result["errors"].append(f"尺寸不符: 期望 {expected_size[0]}x{expected_size[1]}，实际 {width}x{height}")
            if fmt != "PNG":
                result["errors"].append(f"格式不符: 期望 PNG，实际 {fmt}")
                
        elif expected_type == "banner":
            expected_size = WECHAT_BANNER_SIZE
            if (width, height) != expected_size:
                result["errors"].append(f"尺寸不符: 期望 {expected_size[0]}x{expected_size[1]}，实际 {width}x{height}")
            if fmt != "PNG":
                result["errors"].append(f"格式不符: 期望 PNG，实际 {fmt}")
                
        elif expected_type == "icon":
            expected_size = (WECHAT_ICON_SIZE, WECHAT_ICON_SIZE)
            if (width, height) != expected_size:
                result["errors"].append(f"尺寸不符: 期望 {expected_size[0]}x{expected_size[1]}，实际 {width}x{height}")
            if fmt != "PNG":
                result["errors"].append(f"格式不符: 期望 PNG，实际 {fmt}")
        
        result["valid"] = len(result["errors"]) == 0
        
    except Exception as e:
        result["errors"].append(f"无法读取图片: {e}")
    
    return result


def print_spec_summary():
    """打印微信规范摘要"""
    print("\n" + "=" * 60)
    print("📋 微信表情包规范（强制要求）")
    print("=" * 60)
    print(f"  表情图片: {WECHAT_STICKER_SIZE} x {WECHAT_STICKER_SIZE} 像素, PNG 格式")
    print(f"  横幅:     {WECHAT_BANNER_SIZE[0]} x {WECHAT_BANNER_SIZE[1]} 像素, PNG 格式, 🚫禁止文字")
    print(f"  封面:     {WECHAT_COVER_SIZE} x {WECHAT_COVER_SIZE} 像素, PNG 格式, 透明背景")
    print(f"  图标:     {WECHAT_ICON_SIZE} x {WECHAT_ICON_SIZE} 像素, PNG 格式, 透明背景")
    print("=" * 60 + "\n")


def get_api_key() -> str:
    """获取 API Key"""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        # 尝试从配置文件读取
        config_path = Path.home() / ".config" / "gemini" / "api_key"
        if config_path.exists():
            api_key = config_path.read_text().strip()
    
    if not api_key:
        raise ValueError(
            "未找到 GEMINI_API_KEY！请设置环境变量：\n"
            "  export GEMINI_API_KEY='your-api-key'\n"
            "或创建配置文件：~/.config/gemini/api_key"
        )
    return api_key


def load_reference_image(image_path: str) -> Dict:
    """
    加载参考图片并转换为 base64
    
    Args:
        image_path: 图片文件路径
    
    Returns:
        包含 base64 数据和 mime type 的字典
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"参考图片不存在: {image_path}")
    
    # 根据扩展名确定 mime type
    ext = path.suffix.lower()
    mime_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp"
    }
    mime_type = mime_types.get(ext, "image/png")
    
    # 读取并编码
    with open(path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")
    
    return {
        "data": image_data,
        "mimeType": mime_type
    }


async def generate_image(
    prompt: str,
    api_key: str,
    reference_image: Optional[Dict] = None,
    aspect_ratio: str = "1:1",
    output_path: Optional[str] = None,
    session: Optional[aiohttp.ClientSession] = None,
    resize_to: Optional[int] = None,  # 目标尺寸（正方形边长）
    image_type: str = "sticker"  # sticker, banner, cover, icon
) -> Dict:
    """
    调用 Gemini API 生成图片（支持参考图）
    
    Args:
        prompt: 图片生成提示词
        api_key: Gemini API Key
        reference_image: 参考图片数据 {"data": base64_str, "mimeType": "image/png"}
        aspect_ratio: 宽高比 ("1:1", "16:9", "9:16", "4:3", "3:4")
        output_path: 输出文件路径（可选）
        session: aiohttp session（用于批量请求复用）
        resize_to: 目标尺寸（正方形边长），默认 None 表示使用 image_type 对应的规范尺寸
        image_type: 图片类型 - sticker(240x240), banner(750x400), cover(240x240), icon(50x50)
    
    Returns:
        包含生成结果的字典
    """
    url = f"{GEMINI_API_BASE}/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    
    # 构建请求体
    parts = []
    
    # 如果有参考图片，先添加参考图
    if reference_image:
        parts.append({
            "inlineData": {
                "mimeType": reference_image["mimeType"],
                "data": reference_image["data"]
            }
        })
        # 添加带参考说明的 prompt
        generation_prompt = f"""Based on this reference image of a baby, create a cute chibi sticker illustration.
The character should closely match the baby's features from the reference photo.

Generate an image: {prompt}"""
    else:
        generation_prompt = f"Generate an image: {prompt}"
    
    parts.append({"text": generation_prompt})
    
    # 将宽高比添加到 prompt 中以增强效果
    if aspect_ratio == "1:1":
        ratio_hint = "square format, 1:1 aspect ratio"
    elif aspect_ratio == "16:9":
        ratio_hint = "wide format, 16:9 aspect ratio"
    elif aspect_ratio == "9:16":
        ratio_hint = "tall portrait format, 9:16 aspect ratio"
    elif aspect_ratio == "4:3":
        ratio_hint = "4:3 aspect ratio"
    elif aspect_ratio == "3:4":
        ratio_hint = "portrait 3:4 aspect ratio"
    else:
        ratio_hint = f"{aspect_ratio} aspect ratio"
    
    # 在 prompt 最后添加宽高比提示
    parts[-1]["text"] = parts[-1]["text"] + f"\n\nIMPORTANT: Generate this image in {ratio_hint}."
    
    payload = {
        "contents": [
            {
                "parts": parts
            }
        ],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"]
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    close_session = False
    if session is None:
        # 设置较长的超时时间，图片生成可能需要更长时间
        timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
        session = aiohttp.ClientSession(timeout=timeout)
        close_session = True
    
    try:
        # 使用较长的超时时间确保图片完全生成
        request_timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
        async with session.post(url, json=payload, headers=headers, timeout=request_timeout) as response:
            if response.status != 200:
                error_text = await response.text()
                return {
                    "success": False,
                    "error": f"API 错误 ({response.status}): {error_text}",
                    "prompt": prompt
                }
            
            # 等待完整的响应数据
            result = await response.json()
            
            # 解析响应，提取图片
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    for part in candidate["content"]["parts"]:
                        if "inlineData" in part:
                            image_data = part["inlineData"]["data"]
                            mime_type = part["inlineData"].get("mimeType", "image/png")
                            
                            # 验证 Base64 数据完整性
                            try:
                                image_bytes = base64.b64decode(image_data)
                            except Exception as e:
                                return {
                                    "success": False,
                                    "error": f"图片数据解码失败: {str(e)}",
                                    "prompt": prompt
                                }
                            
                            # 验证图片数据有效性（最小图片大小检查）
                            if len(image_bytes) < 1000:  # PNG 头部至少需要一定大小
                                return {
                                    "success": False,
                                    "error": f"图片数据不完整，大小仅 {len(image_bytes)} 字节",
                                    "prompt": prompt
                                }
                            
                            # 🔧 图片后处理：仅在明确指定时才调整尺寸
                            processed_bytes = image_bytes
                            final_size_info = "原始尺寸"
                            
                            # 只有当 resize_to 不为 None 时才进行尺寸调整
                            if resize_to is not None and PIL_AVAILABLE:
                                if resize_to == "banner" or image_type == "banner":
                                    processed_bytes = process_banner_for_wechat(image_bytes)
                                    final_size_info = f"{WECHAT_BANNER_SIZE[0]}x{WECHAT_BANNER_SIZE[1]}"
                                elif isinstance(resize_to, int):
                                    processed_bytes = process_image_for_wechat(image_bytes, target_size=resize_to)
                                    final_size_info = f"{resize_to}x{resize_to}"
                            # 如果 resize_to 为 None，保持原始尺寸，不做任何处理
                            elif resize_to is None:
                                # 获取原始图片尺寸用于显示
                                if PIL_AVAILABLE:
                                    try:
                                        from PIL import Image
                                        img = Image.open(io.BytesIO(image_bytes))
                                        final_size_info = f"{img.width}x{img.height} (原始)"
                                    except:
                                        final_size_info = "原始尺寸"
                            
                            # 保存图片
                            if output_path:
                                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                                with open(output_path, "wb") as f:
                                    f.write(processed_bytes)  # 使用处理后的图片
                                    f.flush()  # 确保数据写入磁盘
                                    os.fsync(f.fileno())  # 强制同步到磁盘
                                
                                # 验证文件已成功写入
                                if not os.path.exists(output_path):
                                    return {
                                        "success": False,
                                        "error": "文件保存失败",
                                        "prompt": prompt
                                    }
                                
                                saved_size = os.path.getsize(output_path)
                                
                                return {
                                    "success": True,
                                    "output_path": output_path,
                                    "mime_type": "image/png",  # 处理后统一为 PNG
                                    "file_size": saved_size,
                                    "final_size": final_size_info,
                                    "prompt": prompt
                                }
                            else:
                                return {
                                    "success": True,
                                    "image_data": image_data,
                                    "mime_type": mime_type,
                                    "prompt": prompt
                                }
            
            return {
                "success": False,
                "error": "响应中未找到图片数据",
                "raw_response": result,
                "prompt": prompt
            }
    
    finally:
        if close_session:
            await session.close()


async def batch_generate(
    prompts: List[Dict],
    api_key: str,
    output_dir: str,
    reference_image: Optional[Dict] = None,
    max_concurrent: int = 1,  # 默认串行，防止配额限制
    skip_existing: bool = True,  # 默认跳过已存在的文件
    resize_to: Optional[int] = None,  # 默认不调整尺寸，保持原始高质量
    image_type: str = "sticker",  # 图片类型
    **kwargs  # 接收 style_prefix, style_suffix 等
) -> List[Dict]:
    """
    批量生成图片（支持参考图，默认串行，等待每张图片完全生成后再继续下一张）
    
    Args:
        prompts: 提示词列表
        api_key: API Key
        output_dir: 输出目录
        reference_image: 参考图片
        max_concurrent: 最大并发数，默认 1（串行）
        skip_existing: 是否跳过已存在的文件
        resize_to: 目标尺寸，默认 None（保持原始尺寸），最后使用 finalize_for_wechat.py 转换
        image_type: 图片类型 - sticker, banner, cover, icon
    """
    results = []
    total = len(prompts)
    
    # 创建输出目录
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 显示规范信息
    if resize_to:
        print(f"📐 输出规格: {resize_to}x{resize_to} PNG（微信{image_type}规范）")
    else:
        print(f"🖼️  保持原始尺寸模式（推荐，最后使用 finalize_for_wechat.py 转换）")
    
    # 设置较长的超时时间，确保图片完全生成
    timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
    
    async with aiohttp.ClientSession(timeout=timeout) as session:
        for i, item in enumerate(prompts):
            name = item.get("name") or item.get("id") or f"image_{i}"
            prompt = item["prompt"]
            aspect_ratio = item.get("aspect_ratio", "1:1")
            # 支持单个 item 覆盖 image_type
            item_type = item.get("image_type", image_type)
            
            # 支持 filename 或 output 字段
            output_filename = item.get("filename") or item.get("output") or f"{name}.png"
            output_path = os.path.join(output_dir, output_filename)
            
            if skip_existing and os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                if file_size >= 1000:
                    print(f"⏭️  [{i+1}/{total}] 跳过: {name}")
                    results.append({
                        "success": True,
                        "output_path": output_path,
                        "name": name,
                        "skipped": True,
                        "file_size": file_size,
                        "prompt": prompt
                    })
                    continue
            
            # ------------------------------------------------------------------
            # Prompt 智能拼接逻辑
            # ------------------------------------------------------------------
            # 获取 Config 中的全局 Style
            style_prefix = item.get("style_prefix")  # 支持 Item 级覆盖
            style_suffix = item.get("style_suffix")
            
            # 如果没有 Item 级覆盖，使用传入的全局 Style
            if style_prefix is None and "style_prefix" in kwargs:
                style_prefix = kwargs["style_prefix"]
            if style_suffix is None and "style_suffix" in kwargs:
                # 特殊处理：Banner 通常需要不同的 Suffix (避免 centered composition 等)
                if item_type == "banner":
                    style_suffix = kwargs.get("banner_style_suffix", "")
                    # 如果没有专门的 banner suffix，我们可以选择不加 sticker suffix，
                    # 或者假设 config 里的 style_suffix 是通用的。
                    # 为了安全，这里如果检测到 "sticker" 相关的 suffix 但类型是 banner，就降级处理
                    if "sticker" in (kwargs.get("style_suffix") or "").lower():
                        print(f"⚠️  检测到 Banner 类型，自动忽略可能不适用的 Sticker Style Suffix")
                        style_suffix = "" 
                    else:
                        style_suffix = kwargs.get("style_suffix")
                else:
                    style_suffix = kwargs.get("style_suffix")

            final_prompt = prompt
            
            # 1. 拼接 Prefix (如果尚未包含)
            if style_prefix and style_prefix.strip():
                #以此开头检测不太准（因为可能有空格），这里用简单的包含检测
                # 如果 prompt 看起来很短(小于 prefix 长度的一半)，或者不包含 prefix 的前10个字符，则拼接
                p_clean = style_prefix.strip()
                if p_clean and p_clean[:20] not in prompt:
                    final_prompt = f"{p_clean} {final_prompt}"
            
            # 2. 拼接 Suffix (如果尚未包含)
            if style_suffix and style_suffix.strip():
                s_clean = style_suffix.strip()
                if s_clean[:20] not in final_prompt:
                    final_prompt = f"{final_prompt} {s_clean}"
            
            # ------------------------------------------------------------------

            print(f"🎨 [{i+1}/{total}] 生成中: {name}...")
            # print(f"   Prompt: {final_prompt[:100]}...")
            
            start_time = asyncio.get_event_loop().time()
            
            result = await generate_image(
                prompt=final_prompt,
                api_key=api_key,
                reference_image=reference_image,
                aspect_ratio=aspect_ratio,
                output_path=output_path,
                session=session,
                resize_to=resize_to,
                image_type=item_type
            )
            
            elapsed_time = asyncio.get_event_loop().time() - start_time
            if result["success"]:
                size_info = result.get("final_size", "")
                print(f"✅ [{i+1}/{total}] 完成: {name} ({size_info}, {elapsed_time:.1f}s)")
            else:
                print(f"❌ [{i+1}/{total}] 失败: {name} - {result.get('error', '未知错误')}")
            
            result["name"] = name
            result["elapsed_time"] = elapsed_time
            results.append(result)
            
            if max_concurrent == 1 and i < total - 1:
                await asyncio.sleep(3)
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Gemini 图片生成工具（支持参考图）- 两阶段工作流",
        epilog="""
两阶段工作流（推荐）:
  1. 生成阶段: 使用此脚本生成高质量原始图片（默认保持原始尺寸）
  2. 转换阶段: 使用 finalize_for_wechat.py 将图片批量转换为微信规范尺寸

示例:
  # 生成高质量原始图片（默认不调整尺寸）
  python gemini_image_generator.py --prompt "..." --output "output.png"
  
  # 最后一步：批量转换为微信规范尺寸
  python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--prompt", "-p", type=str, help="图片生成提示词")
    parser.add_argument("--reference", "-r", type=str, help="参考图片路径")
    parser.add_argument("--output", "-o", type=str, help="输出文件路径")
    parser.add_argument("--aspect-ratio", "-ar", type=str, default="1:1", 
                        help="宽高比 (1:1, 16:9, 9:16, 4:3, 3:4)")
    parser.add_argument("--config", "-c", type=str, 
                        help="批量生成配置文件 (JSON)")
    parser.add_argument("--output-dir", "-d", type=str, default=None,
                        help="批量生成输出目录")
    parser.add_argument("--max-concurrent", "-m", type=int, default=1,
                        help="最大并发数（默认 1，即串行生成）")
    parser.add_argument("--skip-existing", "-s", action="store_true", default=True,
                        help="跳过已存在的文件")
    parser.add_argument("--force", "-f", action="store_true", default=False,
                        help="强制重新生成")
    parser.add_argument("--api-key", "-k", type=str, 
                        help="Gemini API Key")
    # 尺寸调整参数（默认不调整，保持高质量原始尺寸）
    parser.add_argument("--resize", type=int, default=None,
                        help="输出尺寸（正方形边长）。默认不调整，保持原始尺寸。最后使用 finalize_for_wechat.py 转换")
    parser.add_argument("--auto-resize", action="store_true", default=False,
                        help="自动调整为微信规范尺寸（不推荐，建议使用 finalize_for_wechat.py）")
    parser.add_argument("--image-type", "-t", type=str, default="sticker",
                        choices=["sticker", "banner", "cover", "icon"],
                        help="图片类型（仅在 --auto-resize 时生效）: sticker(240x240), banner(750x400), cover(240x240), icon(50x50)")
    
    args = parser.parse_args()
    
    # 确定是否调整尺寸
    # 默认不调整，保持原始高质量；只有明确指定 --auto-resize 或 --resize 时才调整
    resize_to = None
    if args.auto_resize:
        # 自动调整模式：根据 image_type 确定目标尺寸
        if args.image_type == "banner":
            resize_to = "banner"  # 特殊处理
        elif args.image_type == "icon":
            resize_to = WECHAT_ICON_SIZE
        else:
            resize_to = WECHAT_STICKER_SIZE
        print(f"\n📐 自动调整模式: 将输出图片调整为微信规范尺寸")
    elif args.resize:
        resize_to = args.resize
        print(f"\n📐 指定尺寸调整: 将输出图片调整为 {resize_to}x{resize_to}")
    else:
        print(f"\n🖼️  保持原始尺寸模式（推荐）")
        print(f"   生成的图片将保持 API 返回的原始高质量尺寸。")
        print(f"   最后请使用 finalize_for_wechat.py 转换为微信规范尺寸。")
    
    # 确保基础工作目录存在
    REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
    BASE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 确定输出目录：如果用户没指定，则创建一个新的 session 文件夹
    if args.output_dir:
        output_dir = args.output_dir
    else:
        output_dir = str(get_session_output_dir())
    
    # 获取 API Key
    api_key = args.api_key or get_api_key()
    
    # 加载参考图片
    reference_image = None
    if args.reference:
        ref_path = args.reference
        if not os.path.isabs(ref_path) and not os.path.exists(ref_path):
            alt_path = REFERENCE_DIR / ref_path
            if alt_path.exists():
                ref_path = str(alt_path)
        reference_image = load_reference_image(ref_path)
    
    if args.config:
        with open(args.config, "r", encoding="utf-8") as f:
            config = json.load(f)
        prompts = config.get("prompts", [])
        
        # 如果配置里有 output_dir 且是绝对路径，则使用它
        config_output_dir = config.get("output_dir")
        if config_output_dir and os.path.isabs(config_output_dir):
            output_dir = config_output_dir
        
        # 提取全局 Style
        style_prefix = config.get("style_prefix")
        style_suffix = config.get("style_suffix")
        
        # 打印规范摘要
        print_spec_summary()
        print(f"📁 输出目录: {output_dir}")
        if style_prefix:
            print(f"🎨 全局 Style Prefix 已加载 (长度: {len(style_prefix)})")
        if style_suffix:
            print(f"🎨 全局 Style Suffix 已加载 (长度: {len(style_suffix)})")
            
        skip_existing = args.skip_existing and not args.force
        
        # 准备 kwargs 传递给 batch_generate
        batch_kwargs = {
            "style_prefix": style_prefix,
            "style_suffix": style_suffix,
            "banner_style_suffix": config.get("banner_style_suffix") # 支持专门的 banner suffix
        }
        
        results = asyncio.run(batch_generate(
            prompts=prompts,
            api_key=api_key,
            output_dir=output_dir,
            reference_image=reference_image,
            max_concurrent=args.max_concurrent,
            skip_existing=skip_existing,
            resize_to=resize_to,
            image_type=args.image_type,
            **batch_kwargs
        ))
        
        report_path = os.path.join(output_dir, "generation_report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"📄 报告已保存: {report_path}")
        
        # 统计结果
        success_count = sum(1 for r in results if r.get("success"))
        skip_count = sum(1 for r in results if r.get("skipped"))
        fail_count = len(results) - success_count
        print(f"\n🎉 完成! 成功: {success_count} (跳过: {skip_count}), 失败: {fail_count}")
        
        # 🔍 验证输出文件是否符合规范
        if PIL_AVAILABLE and success_count > 0:
            print("\n" + "=" * 60)
            print("🔍 验证输出文件是否符合微信规范...")
            print("=" * 60)
            
            validation_errors = []
            for r in results:
                if r.get("success") and r.get("output_path"):
                    item_type = args.image_type
                    # 从 prompts 中获取单个 item 的 image_type
                    for p in prompts:
                        if p.get("filename") == os.path.basename(r["output_path"]):
                            item_type = p.get("image_type", args.image_type)
                            break
                    
                    verify_result = verify_image_specs(r["output_path"], item_type)
                    if not verify_result["valid"]:
                        validation_errors.append(verify_result)
            
            if validation_errors:
                print(f"\n⚠️  发现 {len(validation_errors)} 个文件不符合规范：")
                for err in validation_errors:
                    print(f"  ❌ {os.path.basename(err['path'])}: {', '.join(err['errors'])}")
            else:
                print(f"\n✅ 全部 {success_count} 个文件均符合微信规范！")
        
    elif args.prompt:
        if args.output:
            output_path = args.output
            if not os.path.isabs(output_path) and os.path.dirname(output_path) == "":
                output_path = os.path.join(output_dir, output_path)
        else:
            output_path = os.path.join(output_dir, f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        # 打印规范摘要
        print_spec_summary()
        print(f"📁 输出路径: {output_path}")
        if resize_to:
            print(f"📐 输出规格: {args.image_type} -> ", end="")
            if args.image_type == "banner":
                print(f"{WECHAT_BANNER_SIZE[0]}x{WECHAT_BANNER_SIZE[1]} PNG")
            elif args.image_type == "icon":
                print(f"{WECHAT_ICON_SIZE}x{WECHAT_ICON_SIZE} PNG")
            else:
                print(f"{resize_to}x{resize_to} PNG")
        
        result = asyncio.run(generate_image(
            prompt=args.prompt,
            api_key=api_key,
            reference_image=reference_image,
            aspect_ratio=args.aspect_ratio,
            output_path=output_path,
            resize_to=resize_to,
            image_type=args.image_type
        ))
        if result["success"]:
            size_info = result.get("final_size", "")
            print(f"✅ 生成成功: {result['output_path']} ({size_info})")
            
            # 🔍 验证输出文件
            if PIL_AVAILABLE:
                verify_result = verify_image_specs(output_path, args.image_type)
                if verify_result["valid"]:
                    print(f"✅ 规范验证通过: {verify_result['actual_size']} {verify_result['actual_format']}")
                else:
                    print(f"⚠️  规范验证失败: {', '.join(verify_result['errors'])}")
        else:
            print(f"❌ 生成失败: {result.get('error', '未知错误')}")
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()
