@echo off
setlocal
chcp 65001 >/dev/null
title 渠道版切图（带Logo）
color 0A

echo =================================================
echo          图片批量处理工具 - 渠道版（带Logo）
echo =================================================
echo.

echo [1/3] 正在检查环境...
python --version >/dev/null 2>&1
if %errorlevel% neq 0 (
    echo 错误：未检测到 Python，请先安装 Python 并添加到系统变量 PATH 中。
    pause
    exit /b
)

echo [2/3] 正在检查依赖库 (Pillow)...
python -c "from PIL import Image" >/dev/null 2>&1
if %errorlevel% neq 0 (
    echo 未检测到 Pillow 库，正在尝试自动安装...
    pip install Pillow -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo [3/3] 正在检查 Logo 目录...
if not exist "logo\" (
    mkdir logo
    echo.
    echo 警告：未找到 logo 文件夹，已为您自动创建。
    echo 请将您的 logo 图片放入当前目录下的 logo 文件夹中，然后重新运行本程序！
    echo.
    pause
    exit /b
)

echo.
echo 正在执行批量切图（带Logo版本）...
echo -------------------------------------------------
python crop_images.py --add-logo
echo -------------------------------------------------

if %errorlevel% neq 0 (
    echo 运行过程中出现错误，请检查上方的报错信息。
) else (
    echo 任务完成！请查看 output 文件夹。
)

echo.
pause
