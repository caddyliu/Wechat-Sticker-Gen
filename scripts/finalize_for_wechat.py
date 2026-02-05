#!/usr/bin/env python3
"""
微信表情包素材规范化脚本 - 最后一步转换工具

此脚本用于将高质量原始图片批量转换为微信平台规范尺寸，并支持去除白色背景。
这是表情包制作流程的最后一步。

工作流程:
    1. 使用 gemini_image_generator.py 生成高质量原始图片（保持原始尺寸）
    2. 预览和调整完成后，使用此脚本批量转换为微信规范尺寸

使用方法:
    # 将整个输出目录转换为微信规范尺寸 (Rich 风格，保留背景)
    python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final

    # 自动去除白色背景 (Sticker 风格专用)
    python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --remove-bg

    # 如果去背效果不好（漏色），可以调低容差（默认 10）
    python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --remove-bg --tolerance 5

    # 指定图片类型（自动识别文件名中的类型）
    python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --auto-detect

    # 仅转换表情图片
    python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --type sticker

    # 转换单个文件
    python finalize_for_wechat.py --input ./banner.png --output ./banner_final.png --type banner

微信规范尺寸:
    - 表情图片 (sticker): 240 x 240 像素 (需透明背景)
    - 横幅 (banner):      750 x 400 像素
    - 封面 (cover):       240 x 240 像素 (需透明背景)
    - 图标 (icon):        50 x 50 像素 (需透明背景)
"""

import os
import sys
import argparse
from pathlib import Path
from typing import Tuple, Optional
import re

try:
    from PIL import Image, ImageDraw, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("❌ 错误: 必须安装 Pillow 才能使用此脚本！")
    print("   请运行: pip install Pillow")
    sys.exit(1)

# 微信表情包规范尺寸
WECHAT_SPECS = {
    "sticker": {"size": (240, 240), "desc": "表情图片"},
    "cover": {"size": (240, 240), "desc": "封面"},
    "icon": {"size": (50, 50), "desc": "图标"},
    "banner": {"size": (750, 400), "desc": "横幅"},
}

# 文件名模式匹配
FILENAME_PATTERNS = {
    "banner": re.compile(r'banner', re.IGNORECASE),
    "cover": re.compile(r'cover', re.IGNORECASE),
    "icon": re.compile(r'icon', re.IGNORECASE),
}


def detect_image_type(filename: str) -> str:
    """根据文件名自动检测图片类型"""
    for img_type, pattern in FILENAME_PATTERNS.items():
        if pattern.search(filename):
            return img_type
    return "sticker"  # 默认为表情图片


def remove_background(img: Image.Image, tolerance: int = 10, mode: str = "smart") -> Image.Image:
    """
    去除背景白色。支持三种模式：
    - "connected": 仅去除与边缘连通的白色（保护所有内部白色，如眼睛、字母孔）。
    - "global": 全局去除所有白色（处理最干净，但会误伤眼睛、牙齿）。
    - "smart": [推荐] 智能模式。利用扩张算法跳过细小的深色轮廓（如文字描边）去进入字母中心，
               但由于距离较远，通常不会误伤角色内部的眼睛。
    """
    if img.mode != 'RGBA':
        img = img.convert('RGBA')

    width, height = img.size
    
    if mode == "global":
        # 全局去色模式
        datas = img.getdata()
        new_data = []
        for item in datas:
            if item[0] >= 255 - tolerance and item[1] >= 255 - tolerance and item[2] >= 255 - tolerance:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        img.putdata(new_data)
        return img

    # ==========================================================================
    # 基础连通域识别 (Connected Base)
    # ==========================================================================
    try:
        # 创建带边框的临时画布以便漫水填充能包围整图
        temp_img = Image.new('RGBA', (width + 2, height + 2), (255, 255, 255, 255))
        temp_img.paste(img, (1, 1))
        
        # 1. 第一次漫水填充：获取外部背景
        ImageDraw.floodfill(temp_img, xy=(0, 0), value=(255, 255, 255, 0), thresh=tolerance)
        
        if mode == "smart":
            # 2. 智能桥接逻辑 (Smart Bridge)
            # 我们提取当前的 Alpha 通道（0=背景，255=前景）
            r, g, b, a = temp_img.split()
            
            # 反转 Alpha：现在 255=背景，0=前景
            from PIL import ImageOps
            bg_mask = ImageOps.invert(a)
            
            # 扩张背景掩码 (Dilation)
            # 通过扩张，背景掩码会“跨过”细小的黑色线条（如文字大纲）
            # Filter 尺寸必须是奇数 (如 3, 5, 7)
            bg_mask_expanded = bg_mask.filter(ImageFilter.MaxFilter(5))
            
            # 现在的 bg_mask_expanded 已经延伸到了字母内部的白色区域
            # 我们在 temp_img 上寻找：(处于扩张掩码内) 且 (颜色依然是白色) 的点作为新种子
            px_mask = bg_mask_expanded.load()
            px_img = temp_img.load()
            
            seeds = []
            # 抽样检测新种子点，没必要全量扫描
            step = 4
            for y in range(0, height + 2, step):
                for x in range(0, width + 2, step):
                    # 如果该点在扩张掩码内，但在原图 Alpha 中是前景(不透明)，且颜色是白色的
                    if px_mask[x, y] == 255 and px_img[x, y][3] == 255:
                        r_v, g_v, b_v, a_v = px_img[x, y]
                        if r_v >= 255 - tolerance and g_v >= 255 - tolerance and b_v >= 255 - tolerance:
                            seeds.append((x, y))
            
            # 从这些新种子点开始第二次漫水填充
            for sx, sy in seeds[:100]:
                if px_img[sx, sy][3] == 255:
                    ImageDraw.floodfill(temp_img, xy=(sx, sy), value=(255, 255, 255, 0), thresh=tolerance)

        # 3. 边缘美化
        r, g, b, a = temp_img.split()
        # 再次确保这里的 MinFilter 使用奇数尺寸
        a = a.filter(ImageFilter.MinFilter(3))
        temp_img = Image.merge('RGBA', (r, g, b, a))
        
        # 4. 裁剪回原图
        img = temp_img.crop((1, 1, width + 1, height + 1))
        
    except Exception as e:
        print(f"⚠️  去背景处理时发生警告: {e}")
        
    return img


def resize_image_square(img: Image.Image, target_size: int) -> Image.Image:
    """
    将图片调整为正方形尺寸（居中裁剪后缩放）
    """
    # 转换为 RGBA 以支持透明背景
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    width, height = img.size
    min_dim = min(width, height)
    
    # 居中裁剪为正方形
    left = (width - min_dim) // 2
    top = (height - min_dim) // 2
    right = left + min_dim
    bottom = top + min_dim
    img_cropped = img.crop((left, top, right, bottom))
    
    # 使用高质量的 LANCZOS 算法缩放
    img_resized = img_cropped.resize((target_size, target_size), Image.Resampling.LANCZOS)
    
    return img_resized


def resize_image_rect(img: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
    """
    将图片调整为指定的矩形尺寸（保持比例裁剪后缩放）
    """
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    target_ratio = target_size[0] / target_size[1]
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
    
    # 使用高质量的 LANCZOS 算法缩放
    img_resized = img.resize(target_size, Image.Resampling.LANCZOS)
    
    return img_resized


def process_image(
    input_path: str,
    output_path: str,
    image_type: str = "sticker",
    remove_bg: bool = False,
    tolerance: int = 15,
    bg_mode: str = "smart"
) -> dict:
    """
    处理单张图片，转换为微信规范尺寸
    
    Returns:
        处理结果字典
    """
    try:
        spec = WECHAT_SPECS.get(image_type)
        if not spec:
            return {
                "success": False,
                "error": f"未知的图片类型: {image_type}",
                "input": input_path
            }
        
        target_size = spec["size"]
        
        # 打开图片
        img = Image.open(input_path)
        original_size = img.size
        
        # 1️⃣ 去除背景 (如果开启)
        # 仅对 sticker, cover, icon 去背景，banner 通常是满幅场景图不需要去背景
        if remove_bg and image_type in ["sticker", "cover", "icon"]:
            img = remove_background(img, tolerance=tolerance, mode=bg_mode)
        
        # 2️⃣ 调整尺寸
        # 根据目标尺寸选择处理方式
        if target_size[0] == target_size[1]:
            # 正方形
            img_final = resize_image_square(img, target_size[0])
        else:
            # 矩形
            img_final = resize_image_rect(img, target_size)
        
        # 确保输出目录存在
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # 保存为 PNG
        # 先尝试普通保存
        img_final.save(output_path, format="PNG", optimize=True)
        
        # 3️⃣ 检查文件大小并压缩 (微信限制: sticker < 500KB)
        file_size = os.path.getsize(output_path)
        compressed = False
        
        if image_type == "sticker" and file_size > 500 * 1024:
            print(f"⚠️  文件过大 ({file_size/1024:.1f}KB > 500KB)，尝试压缩...")
            
            # 方法1: 降低颜色深度 (Quantize) 到 256 色
            img_quant = img_final.quantize(colors=256, method=2, kmeans=1, dither=1)
            img_quant.save(output_path, format="PNG", optimize=True)
            
            new_size = os.path.getsize(output_path)
            compressed = True
            
            if new_size > 500 * 1024:
                # 方法2: 进一步减少颜色到 128 色
                 img_quant = img_final.quantize(colors=128, method=2, kmeans=1, dither=1)
                 img_quant.save(output_path, format="PNG", optimize=True)
                 new_size = os.path.getsize(output_path)
            
            if new_size > 500 * 1024:
                print(f"❌ 压缩后仍超标: {new_size/1024:.1f}KB")
            else:
                print(f"✅ 压缩成功: {file_size/1024:.1f}KB → {new_size/1024:.1f}KB")
                
        return {
            "success": True,
            "input": input_path,
            "output": output_path,
            "original_size": f"{original_size[0]}x{original_size[1]}",
            "final_size": f"{target_size[0]}x{target_size[1]}",
            "type": image_type,
            "bg_removed": remove_bg and image_type != "banner",
            "compressed": compressed
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "input": input_path
        }


def process_directory(
    input_dir: str,
    output_dir: str,
    image_type: Optional[str] = None,
    auto_detect: bool = True,
    remove_bg: bool = False,
    tolerance: int = 15,
    bg_mode: str = "smart"
) -> list:
    """
    批量处理目录中的所有图片
    """
    results = []
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.exists():
        print(f"❌ 输入目录不存在: {input_dir}")
        return results
    
    # 创建输出目录
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 支持的图片格式
    image_extensions = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}
    
    # 获取所有图片文件
    image_files = [f for f in input_path.iterdir() 
                   if f.is_file() and f.suffix.lower() in image_extensions]
    
    if not image_files:
        print(f"⚠️  输入目录中没有找到图片文件: {input_dir}")
        return results
    
    print(f"\n{'='*60}")
    print(f"📁 输入目录: {input_dir}")
    print(f"📁 输出目录: {output_dir}")
    if remove_bg:
        print(f"✨ 检测并去除白色背景 (容差: {tolerance})")
    print(f"📷 发现 {len(image_files)} 张图片")
    print(f"{'='*60}\n")
    
    for i, img_file in enumerate(sorted(image_files)):
        # 确定图片类型
        if image_type:
            img_type = image_type
        elif auto_detect:
            img_type = detect_image_type(img_file.name)
        else:
            img_type = "sticker"
        
        # 输出文件路径
        output_file = output_path / img_file.name
        
        # 处理图片
        print(f"🔄 [{i+1}/{len(image_files)}] 转换中: {img_file.name} → {WECHAT_SPECS[img_type]['desc']} ({WECHAT_SPECS[img_type]['size'][0]}x{WECHAT_SPECS[img_type]['size'][1]})")
        
        result = process_image(str(img_file), str(output_file), img_type, remove_bg, tolerance, bg_mode)
        results.append(result)
        
        info_parts = [f"✅ 完成: {result['original_size']} → {result['final_size']}"]
        if result.get("bg_removed"):
            info_parts.append("✨ 去背成功")
        
        if result["success"]:
            print(f"   {' | '.join(info_parts)}")
        else:
            print(f"   ❌ 失败: {result.get('error', '未知错误')}")
    
    # 统计结果
    success_count = sum(1 for r in results if r.get("success"))
    fail_count = len(results) - success_count
    
    print(f"\n{'='*60}")
    print(f"🎉 处理完成!")
    print(f"   ✅ 成功: {success_count} 张")
    print(f"   ❌ 失败: {fail_count} 张")
    print(f"   📁 输出目录: {output_dir}")
    print(f"{'='*60}\n")
    
    return results


def print_specs():
    """打印微信规范尺寸表"""
    print(f"\n{'='*60}")
    print("📋 微信表情包规范尺寸")
    print(f"{'='*60}")
    for img_type, spec in WECHAT_SPECS.items():
        size = spec["size"]
        print(f"   {spec['desc']:8} ({img_type:8}): {size[0]:4} x {size[1]:4} 像素")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="微信表情包素材规范化工具 - 将高质量原始图片转换为微信规范尺寸",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 批量转换整个目录，并自动去除白色背景
  python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --remove-bg
  
  # 如果去背效果不好（漏色），可以调低容差（默认 10）
  python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --remove-bg --tolerance 5
  
  # 指定所有图片为表情类型
  python finalize_for_wechat.py --input-dir ./output --output-dir ./output_final --type sticker
  
  # 转换单个横幅图片
  python finalize_for_wechat.py --input ./banner.png --output ./banner_final.png --type banner
  
  # 查看规范尺寸
  python finalize_for_wechat.py --show-specs
        """
    )
    
    # 单文件模式
    parser.add_argument("--input", "-i", type=str, help="输入图片路径（单文件模式）")
    parser.add_argument("--output", "-o", type=str, help="输出图片路径（单文件模式）")
    
    # 批量模式
    parser.add_argument("--input-dir", "-id", type=str, help="输入目录（批量模式）")
    parser.add_argument("--output-dir", "-od", type=str, help="输出目录（批量模式）")
    
    # 图片类型
    parser.add_argument("--type", "-t", type=str, 
                        choices=["sticker", "banner", "cover", "icon"],
                        help="图片类型（覆盖自动检测）")
    parser.add_argument("--auto-detect", "-a", action="store_true", default=True,
                        help="根据文件名自动检测图片类型（默认开启）")
    parser.add_argument("--no-auto-detect", action="store_true",
                        help="禁用自动检测，全部按 sticker 处理")
    
    # 配置文件
    parser.add_argument("--config", "-c", type=str, help="表情包配置文件路径 (stickers.json)，用于智能决定去背策略")

    # 新增: 去除背景选项
    parser.add_argument("--remove-bg", "-bg", action="store_true", default=None,
                        help="强制开启自动去除白色背景")
    parser.add_argument("--no-remove-bg", action="store_true", default=None,
                        help="强制关闭自动去除白色背景")
    parser.add_argument("--tolerance", type=int, default=10,
                        help="去背景颜色容差 (0-255)，默认 10")
    parser.add_argument("--bg-mode", choices=["connected", "global", "smart"], default="smart",
                        help="去背景模式")
    
    # 其他选项
    parser.add_argument("--show-specs", action="store_true",
                        help="显示微信规范尺寸表")
    
    args = parser.parse_args()
    
    # 显示规范尺寸
    if args.show_specs:
        print_specs()
        return
    
    # 智能决定去背策略
    import json
    remove_bg = False # 默认值
    
    # 策略优先级：1. 命令行强制参数  2. 配置文件智能判断  3. 默认值(False)
    
    if args.config and os.path.exists(args.config):
        try:
            with open(args.config, 'r', encoding='utf-8') as f:
                config = json.load(f)
                bg_style = config.get("background_style", "sticker")
                
                if bg_style == "rich":
                    # 丰富背景，默认不去背
                    print(f"📖 读取配置: background_style='{bg_style}' → 🚫 默认不去除背景")
                    remove_bg = False
                elif bg_style == "sticker":
                    # 贴纸风格，默认去背
                    print(f"📖 读取配置: background_style='{bg_style}' → ✨ 默认开启去背")
                    remove_bg = True
                else:
                    print(f"📖 读取配置: background_style='{bg_style}' → 默认不去背")
                    remove_bg = False
        except Exception as e:
            print(f"⚠️ 读取配置文件失败: {e}")
            
    # 命令行参数覆盖
    if args.remove_bg is not None:
        remove_bg = True
        print("⚙️  命令行强制: 开启去背")
    elif args.no_remove_bg: # 如果有这个参数
        remove_bg = False
        print("⚙️  命令行强制: 关闭去背")
        
    # 自动检测设置
    auto_detect = args.auto_detect and not args.no_auto_detect
    
    # 单文件模式
    if args.input:
        if not args.output:
            # 自动生成输出文件名
            input_path = Path(args.input)
            args.output = str(input_path.parent / f"{input_path.stem}_final{input_path.suffix}")
        
        img_type = args.type or (detect_image_type(args.input) if auto_detect else "sticker")
        
        print_specs()
        print(f"🔄 转换中: {args.input} → {args.output}")
        print(f"   类型: {WECHAT_SPECS[img_type]['desc']} ({WECHAT_SPECS[img_type]['size'][0]}x{WECHAT_SPECS[img_type]['size'][1]})")
        if remove_bg:
            print(f"   ✨ 已启用自动去背 (模式: {args.bg_mode}, 容差: {args.tolerance})")
        
        result = process_image(args.input, args.output, img_type, remove_bg, args.tolerance, args.bg_mode)
        
        if result["success"]:
            info = f"✅ 完成: {result['original_size']} → {result['final_size']}"
            if result.get("bg_removed"):
                 info += " | ✨ 去背成功"
            print(info)
            print(f"   输出: {args.output}")
        else:
            print(f"❌ 失败: {result.get('error', '未知错误')}")
            sys.exit(1)
    
    # 批量模式
    elif args.input_dir:
        if not args.output_dir:
            # 自动生成输出目录名
            args.output_dir = f"{args.input_dir}_final"
        
        print_specs()
        results = process_directory(
            args.input_dir, 
            args.output_dir, 
            image_type=args.type,
            auto_detect=auto_detect,
            remove_bg=remove_bg,
            tolerance=args.tolerance,
            bg_mode=args.bg_mode
        )
        
        # 检查是否有失败
        if any(not r.get("success") for r in results):
            sys.exit(1)
    
    else:
        parser.print_help()
        print("\n💡 提示: 使用 --show-specs 查看微信规范尺寸")
        sys.exit(1)


if __name__ == "__main__":
    main()
