#!/bin/bash

# 快速运行脚本 - 激活虚拟环境并运行 ASR 服务

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "虚拟环境不存在，请先运行 ./setup.sh"
    exit 1
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 检查 source 目录是否有文件
if [ ! "$(ls -A source 2>/dev/null)" ]; then
    echo "source 目录为空，请先将视频文件放入 source 目录"
    echo "支持的格式: MP4, AVI, MOV, MKV, WMV, FLV, WebM, M4V"
    exit 1
fi

# 运行 ASR 服务
echo "开始处理视频文件..."
python asr_service.py "$@"

echo "处理完成！检查 output 目录获取结果。"
