#!/usr/bin/env python3
"""
通用表情包图片生成脚本 (支持多 API 服务)
Universal Sticker Generator - Multi-API Support

支持的 API 服务:
    - Gemini (Google): banana pro 模型
    - Jimeng (即梦/火山引擎): 文生图 3.0/3.1 模型
    - Doubao (豆包/火山方舟): Seedream 4.5 文生图模型

使用方法:
    # 首次使用：交互式配置 API
    python universal_sticker_generator.py --setup
    
    # 单张生成
    python universal_sticker_generator.py --prompt "your prompt" --output "output.png"
    
    # 批量生成
    python universal_sticker_generator.py --config stickers.json

模块化结构:
    scripts/
    ├── universal_sticker_generator.py  # 主入口
    └── lib/
        ├── config.py          # 配置管理
        ├── prompt_builder.py  # Prompt 构建
        ├── api_gemini.py      # Gemini API
        ├── api_jimeng.py      # 即梦 API
        ├── api_doubao.py      # 豆包 API
        └── image_utils.py     # 图片工具
"""

import os
import sys
import json
import argparse
import asyncio
import aiohttp
from pathlib import Path
from typing import Optional, List, Dict

# 导入模块化组件
from lib import (
    # 配置
    SUPPORTED_APIS,
    WORKSPACE_DIR,
    REFERENCE_DIR,
    BASE_OUTPUT_DIR,
    WECHAT_STICKER_SIZE,
    WECHAT_ICON_SIZE,
    load_local_config,
    get_default_api_from_config,
    get_gemini_api_key,
    get_jimeng_credentials,
    get_doubao_api_key,
    interactive_api_setup,
    show_current_config,
    # Prompt 构建
    build_full_prompt,
    build_banner_prompt,
    build_cover_prompt,
    build_icon_prompt,
    # 图片工具
    get_timestamp_str,
    make_unique_filename,
    get_session_output_dir,
    load_reference_image,
    # API
    generate_image_gemini,
    generate_image_jimeng,
    generate_image_doubao,
)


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
    gemini_api_key: Optional[str] = None,
    jimeng_ak: Optional[str] = None,
    jimeng_sk: Optional[str] = None,
    doubao_api_key: Optional[str] = None,
    **kwargs
) -> Dict:
    """统一的图片生成接口"""
    
    # 处理输出路径唯一性
    if output_path:
        path = Path(output_path)
        if path.exists():
            base_name = path.stem
            extension = path.suffix
            output_path = str(path.parent / make_unique_filename(base_name, extension, include_uuid=True))
    
    if api == "gemini":
        api_key = get_gemini_api_key(gemini_api_key)
        return await generate_image_gemini(
            prompt=prompt, api_key=api_key, reference_image=reference_image,
            aspect_ratio=aspect_ratio, output_path=output_path, session=session,
            resize_to=resize_to, image_type=image_type
        )
    
    elif api == "jimeng":
        ak, sk = get_jimeng_credentials(jimeng_ak, jimeng_sk)
        return await generate_image_jimeng(
            prompt=prompt, ak=ak, sk=sk, reference_image=reference_image,
            aspect_ratio=aspect_ratio, output_path=output_path, session=session,
            resize_to=resize_to, image_type=image_type, **kwargs
        )
    
    elif api == "doubao":
        api_key = get_doubao_api_key(doubao_api_key)
        return await generate_image_doubao(
            prompt=prompt, api_key=api_key, reference_image=reference_image,
            aspect_ratio=aspect_ratio, output_path=output_path, session=session,
            resize_to=resize_to, image_type=image_type, **kwargs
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
    character_dna: Optional[Dict] = None,
    background_style: str = "sticker",
    reference_mode: str = "strict",
    gemini_api_key: Optional[str] = None,
    jimeng_ak: Optional[str] = None,
    jimeng_sk: Optional[str] = None,
    doubao_api_key: Optional[str] = None,
    **kwargs
) -> List[Dict]:
    """批量生成图片，支持 Character DNA 注入以保持一致性"""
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
    
    batch_timestamp = get_timestamp_str()
    timeout = aiohttp.ClientTimeout(total=300, connect=30, sock_read=300)
    
    def detect_image_type_from_name(name: str) -> str:
        name_lower = name.lower()
        if "banner" in name_lower:
            return "banner"
        elif "cover" in name_lower:
            return "cover"
        elif "icon" in name_lower:
            return "icon"
        return "sticker"
    
    async with aiohttp.ClientSession(timeout=timeout) as session:
        for i, item in enumerate(prompts):
            name = item.get("name") or item.get("id") or f"image_{i}"
            action_prompt = item.get("prompt") or item.get("action", "")
            text_overlay = item.get("text") or item.get("caption")
            item_bg_style = item.get("background_style", background_style)
            item_type = item.get("image_type") or detect_image_type_from_name(name) or image_type
            
            # 根据图片类型设置宽高比
            if item_type == "banner":
                aspect_ratio = "15:8"
            elif item_type in ["cover", "icon"]:
                aspect_ratio = "1:1"
            else:
                aspect_ratio = item.get("aspect_ratio", "1:1")
            
            item_custom_suffix = item.get("custom_suffix") or kwargs.get("custom_suffix", "")
            
            # 优先使用大模型生成的完整 prompt
            item_full_prompt = item.get("full_prompt")
            
            # 构建完整 Prompt
            if item_full_prompt:
                # 模式1：直接使用大模型生成的详细 prompt
                # 同时传入 character_dna 以锁定一致性
                full_prompt = build_full_prompt(
                    action_prompt=action_prompt,
                    character_dna=character_dna,  # 注入 DNA 锁定一致性
                    background_style=item_bg_style,
                    text_overlay=text_overlay,
                    reference_mode=reference_mode,
                    full_prompt=item_full_prompt  # 直接传入完整 prompt
                )
            elif character_dna:
                # 模式2：使用模板组装
                if item_type == "banner":
                    full_prompt = build_banner_prompt(
                        character_dna=character_dna, scene_description=action_prompt,
                        custom_suffix=item_custom_suffix, background_style=item_bg_style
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
                    full_prompt = build_full_prompt(
                        action_prompt=action_prompt, character_dna=character_dna,
                        background_style=item_bg_style, text_overlay=text_overlay,
                        reference_mode=reference_mode
                    )
            else:
                full_prompt = action_prompt
            
            # 生成文件名
            base_filename = item.get("filename") or item.get("output")
            if base_filename:
                path = Path(base_filename)
                output_filename = f"{path.stem}_{batch_timestamp}{path.suffix}"
            else:
                output_filename = f"{name}_{batch_timestamp}.png"
            
            output_path = os.path.join(output_dir, output_filename)
            
            # 检查跳过
            if skip_existing:
                existing_files = list(Path(output_dir).glob(f"{name}_*.png"))
                if existing_files:
                    latest_file = max(existing_files, key=lambda p: p.stat().st_mtime)
                    file_size = latest_file.stat().st_size
                    if file_size >= 1000:
                        print(f"⏭️  [{i+1}/{total}] 跳过: {name} (已存在: {latest_file.name})")
                        results.append({
                            "success": True, "output_path": str(latest_file),
                            "name": name, "skipped": True, "file_size": file_size,
                            "prompt": full_prompt
                        })
                        continue
            
            print(f"🎨 [{i+1}/{total}] 生成中: {name}...")
            if text_overlay:
                print(f"   📝 配文: {text_overlay}")
            start_time = asyncio.get_event_loop().time()
            
            result = await generate_image(
                prompt=full_prompt, api=api, output_path=output_path,
                reference_image=reference_image, aspect_ratio=aspect_ratio,
                resize_to=resize_to, image_type=item_type, session=session,
                gemini_api_key=gemini_api_key, jimeng_ak=jimeng_ak,
                jimeng_sk=jimeng_sk, doubao_api_key=doubao_api_key, **kwargs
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
    
    print(f"\n📁 配置文件: {WORKSPACE_DIR / '.sticker_config.json'}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="通用表情包图片生成工具 - 支持多 API 服务",
        epilog="""
示例:
  # 首次使用：配置 API
  python universal_sticker_generator.py --setup
  
  # 生成图片
  python universal_sticker_generator.py --prompt "cute cat" --output "cat.png"
  
  # 批量生成
  python universal_sticker_generator.py --config stickers.json
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # API 配置
    parser.add_argument("--setup", action="store_true", help="配置 API 服务")
    parser.add_argument("--show-config", action="store_true", help="显示当前配置")
    parser.add_argument("--api", "-a", type=str, choices=["gemini", "jimeng", "doubao"], help="指定 API 服务")
    parser.add_argument("--list-apis", action="store_true", help="列出支持的 API")
    
    # 生成参数
    parser.add_argument("--prompt", "-p", type=str, help="生成提示词")
    parser.add_argument("--reference", "-r", type=str, help="参考图片路径")
    parser.add_argument("--output", "-o", type=str, help="输出文件路径")
    parser.add_argument("--aspect-ratio", "-ar", type=str, default="1:1", help="宽高比")
    parser.add_argument("--config", "-c", type=str, help="批量生成配置文件")
    parser.add_argument("--output-dir", "-d", type=str, help="输出目录")
    parser.add_argument("--max-concurrent", "-m", type=int, default=1, help="最大并发数")
    parser.add_argument("--skip-existing", "-s", action="store_true", default=True, help="跳过已存在文件")
    parser.add_argument("--force", "-f", action="store_true", help="强制重新生成")
    parser.add_argument("--generate-assets", action="store_true", help="自动生成宣传素材(Banner/Cover/Icon)")
    
    # 尺寸参数
    parser.add_argument("--resize", type=int, help="输出尺寸")
    parser.add_argument("--auto-resize", action="store_true", help="自动调整为微信规范尺寸")
    parser.add_argument("--image-type", "-t", type=str, default="sticker",
                        choices=["sticker", "banner", "cover", "icon"], help="图片类型")
    
    # API 凭证
    parser.add_argument("--api-key", "-k", type=str, help="Gemini API Key")
    parser.add_argument("--jimeng-ak", type=str, help="即梦 Access Key")
    parser.add_argument("--jimeng-sk", type=str, help="即梦 Secret Key")
    parser.add_argument("--doubao-key", type=str, help="豆包 API Key")
    
    args = parser.parse_args()
    
    # 处理配置命令
    if args.show_config:
        show_current_config()
        return
    
    if args.list_apis:
        print_api_info()
        return
    
    if args.setup:
        api_choice, success = interactive_api_setup()
        if not success:
            sys.exit(1)
        if not args.prompt and not args.config:
            print("\n配置完成！您可以继续生成图片或退出。")
            prompt = input("请输入提示词 (直接回车退出) > ").strip()
            if prompt:
                args.prompt = prompt
                args.api = api_choice
            else:
                return
        else:
            args.api = api_choice
    
    # 确定 API
    if not args.api:
        default_api = get_default_api_from_config()
        if default_api:
            args.api = default_api
            print(f"📌 使用已配置的默认 API: {SUPPORTED_APIS[args.api]['name']}")
        else:
            print("❌ 尚未配置 API！请运行: python universal_sticker_generator.py --setup")
            sys.exit(1)
    
    if not args.prompt and not args.config:
        print_api_info()
        parser.print_help()
        return
    
    # 确保目录存在
    REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
    BASE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    output_dir = args.output_dir or str(get_session_output_dir())
    
    # 确定尺寸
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
        
        character_dna = config.get("character_dna")
        background_style = config.get("background_style", "sticker")
        reference_mode = config.get("reference_mode", "strict")
        
        # 自动追加素材生成任务
        if args.generate_assets:
            if character_dna:
                print("✨ 自动追加宣传素材生成任务 (Banner, Cover, Icon)")
                asset_prompts = [
                    {
                        "name": "banner", 
                        "image_type": "banner", 
                        "filename": os.path.join(output_dir, "banner.png"), 
                        "background_style": background_style
                    },
                    {
                        "name": "cover", 
                        "image_type": "cover", 
                        "filename": os.path.join(output_dir, "cover.png"),
                        "action": "signature cheerful pose, waving hello"
                    },
                    {
                        "name": "icon", 
                        "image_type": "icon", 
                        "filename": os.path.join(output_dir, "icon.png"),
                        "action": "happy smiling face close-up" 
                    }
                ]
                prompts.extend(asset_prompts)
            else:
                print("⚠️  无法生成素材：配置文件中缺失 Character DNA")

        print(f"📋 共 {len(prompts)} 个任务")
        
        if character_dna:
            print(f"\n🎭 已加载角色 DNA: {character_dna.get('role_name', '未命名')}")
        
        results = asyncio.run(batch_generate(
            prompts=prompts, api=args.api, output_dir=output_dir,
            reference_image=reference_image, max_concurrent=args.max_concurrent,
            skip_existing=args.skip_existing and not args.force,
            resize_to=resize_to, image_type=args.image_type,
            character_dna=character_dna, background_style=background_style,
            reference_mode=reference_mode, gemini_api_key=args.api_key,
            jimeng_ak=args.jimeng_ak, jimeng_sk=args.jimeng_sk,
            doubao_api_key=args.doubao_key
        ))
        
        # 保存报告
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
            prompt=args.prompt, api=args.api, output_path=output_path,
            reference_image=reference_image, aspect_ratio=args.aspect_ratio,
            resize_to=resize_to, image_type=args.image_type,
            gemini_api_key=args.api_key, jimeng_ak=args.jimeng_ak,
            jimeng_sk=args.jimeng_sk, doubao_api_key=args.doubao_key
        ))
        
        if result["success"]:
            print(f"✅ 生成成功: {result['output_path']} ({result.get('final_size', '')})")
        else:
            print(f"❌ 生成失败: {result.get('error', '未知错误')}")
            sys.exit(1)
    
    else:
        print_api_info()
        parser.print_help()


if __name__ == "__main__":
    main()
