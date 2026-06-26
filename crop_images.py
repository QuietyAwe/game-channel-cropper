import os
import io
import sys
import json
import argparse
from PIL import Image, ImageOps

# Windows 控制台 UTF-8 支持（解决 emoji 输出报错）
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------- 配置区 ----------------
INPUT_DIR = "input"
OUTPUT_DIR = "output"
LOGO_DIR = "logo"
CONFIG_FILE = "config.json"


def load_config():
    """从 config.json 加载配置，文件不存在时使用默认值"""
    default = {
        "channels": {
            "小米渠道_游戏banner图": [1080, 608],
            "233渠道_新版本宣传图": [640, 320],
            "4399_宣传图": [984, 552],
            "vivo_视频封面": [984, 554],
            "好游快爆_1280x720": [1280, 720],
            "TapTap与iOS_通用横图": [1920, 1080],
            "TapTap_品牌专区图": [1920, 768],
            "iOS与九游_通用竖图": [1080, 1920],
            "B站_回流礼包封面": [750, 420],
            "好游快爆_ICON": [256, 256],
            "好游快爆_宣传图": [1020, 840],
            "IOS_五图": [2736, 1260],
            "九游_banner": [720, 405],
        },
        "logo": {
            "ref_bg_width": 1900,
            "ref_logo_width": 502,
            "ref_logo_height": 98,
            "ref_margin": 39,
            "min_img_width": 500,
            "min_img_height": 250,
        },
        "output": {
            "default_max_kb": 500,
            "jpeg_quality_start": 95,
            "jpeg_quality_min": 30,
            "jpeg_quality_step": 5,
        },
    }
    if not os.path.exists(CONFIG_FILE):
        print(f"⚠️ 未找到 {CONFIG_FILE}，使用内置默认配置")
        return default
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        # 合并：用户配置覆盖默认值
        for key in default:
            if key not in cfg:
                cfg[key] = default[key]
        return cfg
    except Exception as e:
        print(f"⚠️ 读取 {CONFIG_FILE} 失败: {e}，使用内置默认配置")
        return default


CONFIG = load_config()
DEFAULT_MAX_KB = CONFIG["output"]["default_max_kb"]

def load_logo(logo_dir=LOGO_DIR):
    """
    预加载 Logo 原图，不再强制缩放，保留高精度以便后续动态调整
    """
    if not os.path.exists(logo_dir):
        return None
        
    valid_extensions = ('.png', '.jpg', '.jpeg', '.webp')
    logo_files = [f for f in os.listdir(logo_dir) if f.lower().endswith(valid_extensions)]
    
    if not logo_files:
        return None
        
    try:
        logo_path = os.path.join(logo_dir, logo_files[0])
        # 仅读取并转为 RGBA，不改变尺寸
        return Image.open(logo_path).convert("RGBA")
    except Exception as e:
        print(f"❌ 读取 Logo 失败: {e}")
        return None

def apply_logo(bg_image, base_logo):
    """
    根据背景图尺寸，按配置中的基准宽度比例动态缩放 Logo 并贴上
    """
    if not base_logo:
        return bg_image

    logo_cfg = CONFIG["logo"]
    bg_w, bg_h = bg_image.size

    # 图片太小，不加 Logo
    if bg_w < logo_cfg["min_img_width"] or bg_h < logo_cfg["min_img_height"]:
        return bg_image

    try:
        # 1. 计算当前图片相对于基准宽度的缩放系数
        scale_ratio = bg_w / logo_cfg["ref_bg_width"]

        # 2. 计算当前图片应该使用的 Logo 尺寸和边距
        target_logo_w = max(1, int(logo_cfg["ref_logo_width"] * scale_ratio))
        target_logo_h = max(1, int(logo_cfg["ref_logo_height"] * scale_ratio))
        current_margin = int(logo_cfg["ref_margin"] * scale_ratio)
        
        # 3. 对原图 Logo 进行动态高质量缩放
        resized_logo = base_logo.resize((target_logo_w, target_logo_h), Image.Resampling.LANCZOS)
        
        # 4. 合成图片
        result_img = bg_image.convert("RGBA")
        result_img.paste(resized_logo, (current_margin, current_margin), resized_logo)
        
        return result_img.convert("RGB")
    except Exception as e:
        print(f"❌ 添加 Logo 时出错: {e}")
        return bg_image

def resize_and_crop(img, target_width, target_height):
    """等比缩放并居中裁剪"""
    img_w, img_h = img.size
    target_ratio = target_width / target_height
    img_ratio = img_w / img_h

    if img_ratio > target_ratio:
        new_h = target_height
        new_w = int(new_h * img_ratio)
        img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        left = (new_w - target_width) / 2
        right = left + target_width
        return img_resized.crop((left, 0, right, target_height))
    else:
        new_w = target_width
        new_h = int(new_w / img_ratio)
        img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        top = (new_h - target_height) / 2
        bottom = top + target_height
        return img_resized.crop((0, top, target_width, bottom))

def save_with_size_limit(img, save_path, max_kb):
    """
    动态调整画质，确保文件大小不超过 max_kb
    """
    out_cfg = CONFIG["output"]
    max_bytes = max_kb * 1024
    quality = out_cfg["jpeg_quality_start"]
    min_quality = out_cfg["jpeg_quality_min"]
    step = out_cfg["jpeg_quality_step"]

    while quality >= min_quality:
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality)
        size_in_bytes = buffer.tell()

        if size_in_bytes <= max_bytes:
            with open(save_path, 'wb') as f:
                f.write(buffer.getvalue())
            return quality, size_in_bytes / 1024
        
        quality -= step
    
    with open(save_path, 'wb') as f:
        f.write(buffer.getvalue())
    return quality, size_in_bytes / 1024

def batch_process_images(input_folder, output_root, max_kb, is_add_logo):
    # 从配置文件读取渠道尺寸
    channel_sizes = {name: tuple(size) for name, size in CONFIG["channels"].items()}

    valid_extensions = ('.jpg', '.jpeg', '.png', '.webp', '.bmp')

    if not os.path.exists(input_folder):
        print(f"❌ 错误：找不到输入文件夹 '{input_folder}'")
        return

    image_files = [f for f in os.listdir(input_folder) if f.lower().endswith(valid_extensions)]
    
    if not image_files:
        print(f"❓ '{input_folder}' 文件夹中没有发现图片。")
        return

    # 预加载 Logo 原图
    base_logo = None
    if is_add_logo:
        base_logo = load_logo()
        if not base_logo:
            print("⚠️ 开启了带 Logo 模式，但在 logo 文件夹中未发现图片！将按正常切图执行。")
        else:
            print("✅ 已成功预加载 Logo，将根据不同分辨率动态等比缩放")

    print(f"📂 找到 {len(image_files)} 张待处理图片，严格控制在 {max_kb}KB 以下...")

    for image_name in image_files:
        input_path = os.path.join(input_folder, image_name)
        file_base_name = os.path.splitext(image_name)[0]
        
        folder_suffix = "_logo" if is_add_logo and base_logo else ""
        specific_output_dir = os.path.join(output_root, f"output_{file_base_name}{folder_suffix}")

        if not os.path.exists(specific_output_dir):
            os.makedirs(specific_output_dir)

        try:
            with Image.open(input_path) as img:
                # 修正 EXIF 方向信息（手机竖拍照片不会被旋转）
                img = ImageOps.exif_transpose(img)
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                print(f"\n🖼️ 正在处理: {image_name}")
                
                for channel_name, size in channel_sizes.items():
                    width, height = size
                    
                    # 1. 切图缩放
                    result_img = resize_and_crop(img, width, height)
                    
                    # 2. 贴 Logo (带动态缩放)
                    if is_add_logo and base_logo:
                        result_img = apply_logo(result_img, base_logo)
                    
                    # ==================== 主要修改点 ====================
                    # 修改前：save_name = f"{channel_name}_{width}x{height}.jpg"
                    # 修改后：分辨率_原始文件名_渠道用途.jpg
                    save_name = f"{width}x{height}_{file_base_name}_{channel_name}.jpg"
                    # ====================================================
                    
                    save_path = os.path.join(specific_output_dir, save_name)
                    
                    # 3. 限制大小并保存
                    final_q, final_kb = save_with_size_limit(result_img, save_path, max_kb)
                    
                    if final_kb > max_kb:
                        print(f"   ⚠️ [超标警告] {save_name} -> {final_kb:.1f}KB (画质已降至最低{final_q})")
                    else:
                        print(f"   └─ ✅ {save_name} -> {final_kb:.1f}KB (画质:{final_q})")

        except Exception as e:
            print(f"❌ 处理图片 {image_name} 时出错: {e}")

    print(f"\n✨ 所有任务处理完成！请查看目录: {os.path.abspath(output_root)}")
    
    try:
        os.system(f'start "" "{os.path.abspath(output_root)}"')
    except:
        pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="批量切图工具")
    parser.add_argument("--max-size", type=int, default=DEFAULT_MAX_KB, help="限制导出的最大体积(KB)")
    parser.add_argument("--add-logo", action="store_true", help="在左上角添加Logo")
    
    args = parser.parse_args()

    batch_process_images(INPUT_DIR, OUTPUT_DIR, max_kb=args.max_size, is_add_logo=args.add_logo)