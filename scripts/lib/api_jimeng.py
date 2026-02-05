"""
即梦 API 实现模块
Jimeng (Volcengine) API Implementation

使用字节跳动火山引擎即梦 AI 生成图片
"""

import os
import io
import json
import base64
import hmac
import hashlib
import asyncio
import aiohttp
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Optional
from urllib.parse import urlencode

from .config import JIMENG_API_HOST, JIMENG_API_BASE, JIMENG_REGION, JIMENG_SERVICE
from .image_utils import process_image_for_wechat, PIL_AVAILABLE

# 尝试导入 PIL
try:
    from PIL import Image
except ImportError:
    pass


def sign_request_v4(ak: str, sk: str, method: str, host: str, path: str, 
                    query_params: dict, headers: dict, body: str) -> dict:
    """火山引擎 API V4 签名"""
    
    now = datetime.now(timezone.utc)
    date_str = now.strftime('%Y%m%d')
    datetime_str = now.strftime('%Y%m%dT%H%M%SZ')
    
    headers['X-Date'] = datetime_str
    headers['Host'] = host
    
    canonical_uri = path
    canonical_querystring = urlencode(sorted(query_params.items()))
    
    signed_headers = ['host', 'x-date', 'x-content-sha256', 'content-type']
    
    body_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()
    headers['X-Content-Sha256'] = body_hash
    
    canonical_headers = '\n'.join([f"{h}:{headers.get(h.title().replace('X-', 'X-'), headers.get(h, ''))}" 
                                   for h in signed_headers]) + '\n'
    signed_headers_str = ';'.join(signed_headers)
    
    canonical_request = f"{method}\n{canonical_uri}\n{canonical_querystring}\n{canonical_headers}\n{signed_headers_str}\n{body_hash}"
    
    algorithm = 'HMAC-SHA256'
    credential_scope = f"{date_str}/{JIMENG_REGION}/{JIMENG_SERVICE}/request"
    hashed_canonical_request = hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()
    
    string_to_sign = f"{algorithm}\n{datetime_str}\n{credential_scope}\n{hashed_canonical_request}"
    
    def hmac_sha256(key: bytes, msg: str) -> bytes:
        return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()
    
    k_date = hmac_sha256(sk.encode('utf-8'), date_str)
    k_region = hmac_sha256(k_date, JIMENG_REGION)
    k_service = hmac_sha256(k_region, JIMENG_SERVICE)
    k_signing = hmac_sha256(k_service, "request")
    
    signature = hmac.new(k_signing, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()
    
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
    """
    使用即梦 API 生成图片
    
    Args:
        prompt: 生成提示词
        ak: 火山引擎 Access Key
        sk: 火山引擎 Secret Key
        reference_image: 参考图片
        aspect_ratio: 宽高比
        output_path: 输出路径
        session: aiohttp session
        resize_to: 目标尺寸
        image_type: 图片类型
        model_version: 模型版本
    
    Returns:
        生成结果字典
    """
    
    ratio_map = {
        "1:1": (1024, 1024),
        "16:9": (1280, 720),
        "9:16": (720, 1280),
        "4:3": (1024, 768),
        "3:4": (768, 1024),
        "15:8": (1280, 683)
    }
    width, height = ratio_map.get(aspect_ratio, (1024, 1024))
    
    path = "/"
    query_params = {
        "Action": "CVSync2AsyncSubmitTask",
        "Version": "2022-08-31"
    }
    
    body_dict = {
        "req_key": "jimeng_high_aes_general_v21_L",
        "prompt": prompt,
        "model_version": model_version,
        "width": width,
        "height": height,
        "use_sr": True,
        "return_url": True
    }
    
    if reference_image:
        body_dict["req_key"] = "jimeng_high_aes_general_v21_L"
        body_dict["binary_data_base64"] = [reference_image["data"]]
    
    body = json.dumps(body_dict)
    
    headers = {"Content-Type": "application/json"}
    signed_headers = sign_request_v4(ak, sk, "POST", JIMENG_API_HOST, path, query_params, headers, body)
    
    url = f"{JIMENG_API_BASE}{path}?{urlencode(query_params)}"
    
    close_session = False
    if session is None:
        timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
        session = aiohttp.ClientSession(timeout=timeout)
        close_session = True
    
    try:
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
                
                for _ in range(60):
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
