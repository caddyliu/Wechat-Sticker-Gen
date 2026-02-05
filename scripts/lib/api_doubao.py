"""
豆包 Seedream API 实现模块
Doubao Seedream API Implementation

使用字节跳动火山方舟 Seedream 4.5 模型生成图片
"""

import os
import io
import json
import base64
import aiohttp
from pathlib import Path
from typing import Dict, Optional

from .config import DOUBAO_API_BASE, DOUBAO_MODEL
from .image_utils import process_image_for_wechat, PIL_AVAILABLE

# 尝试导入 PIL
try:
    from PIL import Image
except ImportError:
    pass


async def generate_image_doubao(
    prompt: str,
    api_key: str,
    reference_image: Optional[Dict] = None,
    aspect_ratio: str = "1:1",
    output_path: Optional[str] = None,
    session: Optional[aiohttp.ClientSession] = None,
    resize_to: Optional[int] = None,
    image_type: str = "sticker",
    size: str = None,
    model: str = None
) -> Dict:
    """
    使用豆包 Seedream API 生成图片（支持图生图/垫图功能）
    
    Args:
        prompt: 生成提示词
        api_key: Bearer Token API Key
        reference_image: 参考图片（支持 Seedream 4.5 图生图功能）
        aspect_ratio: 宽高比
        output_path: 输出路径
        session: aiohttp session
        resize_to: 目标尺寸
        image_type: 图片类型
        size: 图片尺寸，如 "1024x1024"
        model: 模型名称
    
    Returns:
        生成结果字典
    """
    
    url = f"{DOUBAO_API_BASE}/images/generations"
    
    # Seedream 4.5 要求最小像素数为 3686400
    size_map = {
        "1:1": "2048x2048",
        "15:8": "2880x1536",
        "3:4": "1792x2304",
        "4:3": "2304x1792",
        "16:9": "2688x1536",
        "9:16": "1536x2688",
    }
    
    # 根据图片类型自动选择宽高比
    if image_type == "banner":
        target_ratio = "15:8"
    elif image_type in ["cover", "icon"]:
        target_ratio = "1:1"
    elif image_type == "sticker" and aspect_ratio != "1:1":
        # 如果是 sticker 但指定了特殊比例，遵从指定比例
        target_ratio = aspect_ratio
    elif image_type == "sticker":
        target_ratio = "1:1"
    else:
        target_ratio = aspect_ratio
    
    if size and "x" in size:
        final_size = size
    else:
        final_size = size_map.get(target_ratio, "2048x2048")
    
    model_name = model or DOUBAO_MODEL
    
    payload = {
        "model": model_name,
        "prompt": prompt,
        "response_format": "url",
        "size": final_size,
        "stream": False,
        "watermark": False,
        "sequential_image_generation": "disabled"
    }
    
    # 添加参考图（垫图）支持
    if reference_image and reference_image.get("data"):
        mime_type = reference_image.get("mimeType", "image/png")
        data_uri = f"data:{mime_type};base64,{reference_image['data']}"
        payload["image"] = data_uri
        print("   📷 已添加参考图（垫图）")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    close_session = False
    if session is None:
        timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
        session = aiohttp.ClientSession(timeout=timeout)
        close_session = True
    
    try:
        async with session.post(url, json=payload, headers=headers) as response:
            response_text = await response.text()
            
            if response.status != 200:
                return {
                    "success": False, 
                    "error": f"API 错误 ({response.status}): {response_text}", 
                    "prompt": prompt
                }
            
            try:
                result = json.loads(response_text)
            except json.JSONDecodeError:
                return {
                    "success": False, 
                    "error": f"JSON 解析失败: {response_text[:200]}", 
                    "prompt": prompt
                }
            
            if "error" in result:
                error_msg = result["error"].get("message", str(result["error"]))
                return {"success": False, "error": f"API 错误: {error_msg}", "prompt": prompt}
            
            data = result.get("data", [])
            if not data:
                return {"success": False, "error": "响应中未找到图片数据", "prompt": prompt}
            
            image_info = data[0]
            image_url = image_info.get("url")
            
            if not image_url:
                b64_data = image_info.get("b64_json")
                if b64_data:
                    image_bytes = base64.b64decode(b64_data)
                else:
                    return {"success": False, "error": "响应中未找到图片 URL 或 base64 数据", "prompt": prompt}
            else:
                async with session.get(image_url) as img_response:
                    if img_response.status != 200:
                        return {"success": False, "error": f"下载图片失败: {img_response.status}", "prompt": prompt}
                    image_bytes = await img_response.read()
            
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
                    "api": "doubao",
                    "model": model_name
                }
            else:
                return {
                    "success": True,
                    "image_data": base64.b64encode(processed_bytes).decode(),
                    "mime_type": "image/png",
                    "prompt": prompt,
                    "api": "doubao",
                    "model": model_name
                }
    
    except Exception as e:
        return {"success": False, "error": f"请求异常: {str(e)}", "prompt": prompt}
    
    finally:
        if close_session:
            await session.close()
