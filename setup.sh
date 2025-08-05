#!/bin/bash

# 检查 Python3 是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3"
    exit 1
fi

# 检查 ffmpeg 是否安装
if ! command -v ffmpeg &> /dev/null; then
    echo "警告: 未找到 ffmpeg，正在安装..."
    if command -v brew &> /dev/null; then
        brew install ffmpeg
    else
        echo "请手动安装 ffmpeg: https://ffmpeg.org/download.html"
        exit 1
    fi
fi

echo "正在创建 Python 虚拟环境..."
python3 -m venv venv

echo "正在激活虚拟环境..."
source venv/bin/activate

echo "正在安装依赖..."
pip install --upgrade pip
pip install -r requirements.txt

echo "安装完成！"
echo ""
echo "使用方法:"
echo "1. 激活虚拟环境: source venv/bin/activate"
echo "2. 将视频文件放入 source 目录"
echo "3. 运行转录: python asr_service.py"
echo ""
echo "更多选项:"
echo "  python asr_service.py --help"
