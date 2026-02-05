"""
Gemini API 实现模块
Gemini API Implementation

使用 Google Gemini (banana pro) 模型生成图片
"""

import os
import io
import base64
import aiohttp
from pathlib import Path
from typing import Dict, Optional

from .config import GEMINI_API_BASE, GEMINI_MODEL
from .image_utils import process_image_for_wechat, PIL_AVAILABLE

# 尝试导入 PIL
try:
    from PIL import Image
except ImportError:
    pass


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
    """
    使用 Gemini API 生成图片
    
    Args:
        prompt: 生成提示词
        api_key: Gemini API Key
        reference_image: 参考图片（base64）
        aspect_ratio: 宽高比
        output_path: 输出路径
        session: aiohttp session
        resize_to: 目标尺寸
        image_type: 图片类型
    
    Returns:
        生成结果字典
    """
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
        "3:4": "portrait 3:4 aspect ratio",
        "15:8": "wide banner format, 15:8 aspect ratio"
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
