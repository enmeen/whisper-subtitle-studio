# Whisper Subtitle Studio

基于 OpenAI Whisper 的本地语音识别服务，支持视频文件转文本，自动繁简转换。

## 功能特点

- 🎯 **高精度语音识别**：基于 OpenAI Whisper 模型，支持中文语音转文本
- 🔄 **繁简自动转换**：自动将识别结果从繁体转换为简体中文
- 📹 **多格式支持**：支持 MP4、AVI、MOV、MKV 等主流视频格式
- ⚡ **实时进度显示**：提供详细的处理进度和时间统计
- 🎛️ **多模型选择**：支持 tiny、base、small、medium、large 等不同大小的模型
- 📁 **批量处理**：支持批量处理整个目录的视频文件
- � **命令行友好**：简洁易用的命令行界面
- 🌐 支持中文语音识别
- ⚙️ 可选择不同大小的模型（tiny, base, small, medium, large）

## 安装和设置

### 1. 自动安装

运行安装脚本：

```bash
chmod +x setup.sh
./setup.sh
```

### 2. 手动安装

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 安装 FFmpeg

在 macOS 上使用 Homebrew：
```bash
brew install ffmpeg
```

## 使用方法

### 1. 激活虚拟环境

```bash
source venv/bin/activate
```

### 2. 批量处理视频文件

将视频文件放入 `source` 目录，然后运行：

```bash
python asr_service.py
```

### 3. 处理单个文件

```bash
python asr_service.py --file /path/to/your/video.mp4
```

### 4. 使用不同的模型

```bash
# 使用更准确但更慢的大模型
python asr_service.py --model large

# 使用更快但准确率较低的小模型
python asr_service.py --model tiny
```

### 5. 自定义目录

```bash
python asr_service.py --source-dir /path/to/videos --output-dir /path/to/output
```

## 命令行选项

```bash
python asr_service.py --help
```

- `--model`: 选择 Whisper 模型大小 (tiny, base, small, medium, large)
- `--file`: 处理单个文件
- `--source-dir`: 指定源文件目录 (默认: source)
- `--output-dir`: 指定输出目录 (默认: output)

## 输出格式

每个处理的视频文件会生成两个文本文件：

1. `filename.txt` - 纯文本版本
2. `filename_detailed.txt` - 包含时间戳的详细版本

### 详细版本示例：

```
文件: example.mp4
语言: zh
==================================================

完整文本:
这是一段示例语音转录的文本内容。

==================================================

分段文本:
[00:00:00 - 00:00:05] 这是一段示例
[00:00:05 - 00:00:10] 语音转录的文本内容。
```

## 支持的文件格式

- MP4
- AVI
- MOV
- MKV
- WMV
- FLV
- WebM
- M4V

## 模型说明

| 模型 | 大小 | 速度 | 准确率 | 内存占用 |
|------|------|------|--------|----------|
| tiny | 39 MB | 最快 | 较低 | 最小 |
| base | 74 MB | 快 | 中等 | 小 |
| small | 244 MB | 中等 | 好 | 中等 |
| medium | 769 MB | 慢 | 很好 | 大 |
| large | 1550 MB | 最慢 | 最好 | 最大 |

## 注意事项

1. 首次运行时会自动下载对应的 Whisper 模型
2. 处理长视频文件可能需要较长时间
3. 确保有足够的磁盘空间存储模型和临时文件
4. 建议从 base 模型开始，根据需要调整

## 故障排除

### 1. FFmpeg 相关错误
确保 FFmpeg 已正确安装：
```bash
ffmpeg -version
```

### 2. 内存不足
尝试使用较小的模型：
```bash
python asr_service.py --model tiny
```

### 3. 虚拟环境问题
重新创建虚拟环境：
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
