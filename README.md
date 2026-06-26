# 游戏渠道资源位批量切图工具

批量将素材图裁剪/缩放为多个游戏渠道要求的尺寸，支持自动贴 Logo 和文件大小压缩。

## 使用方法

### 快速开始

1. 将原始素材图放入 `input/` 文件夹
2. （可选）将 Logo 图片放入 `logo/` 文件夹
3. 双击运行 `start.bat`，按提示操作

### 命令行方式

```bash
# 纯净版（无 Logo）
python crop_images.py

# 带 Logo 版本
python crop_images.py --add-logo

# 自定义文件大小上限（单位 KB）
python crop_images.py --max-size 300

# 组合使用
python crop_images.py --add-logo --max-size 300
```

## 输出说明

- 输出目录：`output/`
- 每张原图生成一个独立文件夹：`output_{文件名}` 或 `output_{文件名}_logo`
- 文件命名格式：`{宽}x{高}_{原文件名}_{渠道名}.jpg`

## 配置文件

编辑 `config.json` 可自定义：

### 渠道尺寸（channels）

新增渠道只需在 `channels` 中添加一行，格式为 `"渠道名": [宽, 高]`：

```json
{
    "channels": {
        "小米渠道_游戏banner图": [1080, 608],
        "新渠道_宣传图": [1200, 630]
    }
}
```

### Logo 设置（logo）

| 字段 | 说明 | 默认值 |
|------|------|--------|
| ref_bg_width | 基准背景宽度（Logo 缩放参照） | 1900 |
| ref_logo_width | 基准 Logo 宽度 | 502 |
| ref_logo_height | 基准 Logo 高度 | 98 |
| ref_margin | Logo 边距 | 39 |
| min_img_width | 低于此宽度不加 Logo | 500 |
| min_img_height | 低于此高度不加 Logo | 250 |

### 输出设置（output）

| 字段 | 说明 | 默认值 |
|------|------|--------|
| default_max_kb | 默认文件大小上限 (KB) | 500 |
| jpeg_quality_start | 起始 JPEG 画质 | 95 |
| jpeg_quality_min | 最低 JPEG 画质 | 30 |
| jpeg_quality_step | 每次降低画质步长 | 5 |

## 目录结构

```
├── crop_images.py      # 主程序
├── config.json         # 配置文件（渠道尺寸、Logo 参数等）
├── requirements.txt    # Python 依赖
├── start.bat           # 交互式启动（带菜单）
├── start - LIMIT.bat   # 快速启动（双版本输出）
├── input/              # 放入原始素材图
├── logo/               # 放入 Logo 图片
└── output/             # 输出目录（自动生成）
```

## 依赖

- Python 3.7+
- Pillow (自动安装)
