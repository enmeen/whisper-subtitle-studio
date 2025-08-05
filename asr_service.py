#!/usr/bin/env python3
"""
基于 Whisper 的本地 ASR 服务
支持从 source 目录读取视频文件，转换为文本并保存到 output 目录
"""

import os           # 操作系统接口模块，用于文件路径操作和环境变量访问
import sys          # 系统特定的参数和功能，用于访问解释器相关的变量和函数
import warnings     # 警告控制模块，用于过滤不必要的警告信息
import time         # 时间处理模块，用于计算处理时间和显示进度
import click        # 命令行界面创建工具，用于构建用户友好的命令行应用程序
import whisper      # OpenAI 的 Whisper 语音识别模型库，核心的语音转文本功能
from pathlib import Path  # 面向对象的文件系统路径处理库，提供跨平台的路径操作
from tqdm import tqdm     # 进度条显示库，用于在长时间运行的循环中显示处理进度
import ffmpeg       # FFmpeg 的 Python 绑定，用于音视频文件的处理和格式转换

# 过滤掉不必要的警告信息
warnings.filterwarnings("ignore", message="pkg_resources is deprecated")
warnings.filterwarnings("ignore", message="FP16 is not supported on CPU")

import zhconv       # 中文繁简转换库，用于将繁体中文转换为简体中文


class ASRService:
    def __init__(self, model_size="base"):
        """
        初始化 ASR 服务
        
        Args:
            model_size (str): Whisper 模型大小 (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        self.source_dir = Path("source")
        self.output_dir = Path("output")
        
        # 支持的视频格式
        self.supported_formats = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
        
        # 确保输出目录存在
        self.output_dir.mkdir(exist_ok=True)
        
        # 进度追踪变量
        self.current_segment = 0
        self.total_segments = 0
        self.start_time = None
    
    def create_progress_hook(self, file_name):
        """创建进度回调钩子"""
        def progress_hook(chunk):
            # 简单的进度指示
            if chunk.get('progress'):
                progress = chunk['progress']
                if progress > 0:
                    print(f"  ├─ 转录进度: {progress:.1%}", end='\r')
        
        return progress_hook
    
    def load_model(self):
        """加载 Whisper 模型"""
        if self.model is None:
            print(f"正在加载 Whisper 模型: {self.model_size}")
            self.model = whisper.load_model(self.model_size)
            print("模型加载完成")
    
    def extract_audio(self, video_path):
        """
        从视频文件中提取音频
        
        Args:
            video_path (Path): 视频文件路径
            
        Returns:
            str: 临时音频文件路径
        """
        temp_audio = video_path.with_suffix('.wav')
        
        try:
            # 使用 ffmpeg 提取音频
            (
                ffmpeg
                .input(str(video_path))
                .output(str(temp_audio), acodec='pcm_s16le', ac=1, ar='16000')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )
            return str(temp_audio)
        except ffmpeg.Error as e:
            print(f"  └─ 音频提取失败: {e}")
            return None
    
    def transcribe_file(self, file_path):
        """
        转录单个文件
        
        Args:
            file_path (Path): 文件路径
            
        Returns:
            dict: 转录结果
        """
        self.start_time = time.time()
        
        # 如果是视频文件，先提取音频
        if file_path.suffix.lower() in self.supported_formats:
            print("  ├─ 提取音频中...")
            audio_start = time.time()
            audio_path = self.extract_audio(file_path)
            if audio_path is None:
                return None
            audio_time = time.time() - audio_start
            print(f"  ├─ 音频提取完成 ({audio_time:.1f}s)")
        else:
            audio_path = str(file_path)
        
        try:
            print("  ├─ 开始语音识别...")
            transcribe_start = time.time()
            
            # 进行语音识别，启用详细输出以获得更好的反馈
            result = self.model.transcribe(
                audio_path, 
                language='zh',
                verbose=False,  # 关闭whisper自带的详细输出，我们自己控制
                word_timestamps=True  # 启用词级时间戳
            )
            
            transcribe_time = time.time() - transcribe_start
            print(f"  ├─ 语音识别完成 ({transcribe_time:.1f}s)")
            
            # 显示识别的文本长度统计
            if result and 'text' in result:
                text_length = len(result['text'])
                segments_count = len(result.get('segments', []))
                print(f"  ├─ 识别文本长度: {text_length} 字符, {segments_count} 个片段")
            
            print("  ├─ 转换繁体字为简体字...")
            convert_start = time.time()
            
            # 将繁体字转换为简体字
            if result and 'text' in result:
                result['text'] = zhconv.convert(result['text'], 'zh-cn')
            
            # 处理分段文本中的繁体字
            if result and 'segments' in result:
                for segment in result['segments']:
                    if 'text' in segment:
                        segment['text'] = zhconv.convert(segment['text'], 'zh-cn')
            
            convert_time = time.time() - convert_start
            print(f"  ├─ 繁简转换完成 ({convert_time:.1f}s)")
            
            # 如果创建了临时音频文件，删除它
            if audio_path != str(file_path) and os.path.exists(audio_path):
                os.remove(audio_path)
            
            total_time = time.time() - self.start_time
            print(f"  ├─ 转录总耗时: {total_time:.1f}s")
            
            return result
        
        except Exception as e:
            print(f"  └─ 转录失败: {e}")
            # 清理临时文件
            if audio_path != str(file_path) and os.path.exists(audio_path):
                os.remove(audio_path)
            return None
    
    def save_transcription(self, result, original_file_path):
        """
        保存转录结果
        
        Args:
            result (dict): Whisper 转录结果
            original_file_path (Path): 原始文件路径
        """
        if result is None:
            return
        
        print(f"  ├─ 保存转录结果...")
        
        # 生成输出文件名
        output_file = self.output_dir / f"{original_file_path.stem}.txt"
        
        # 保存完整文本
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result['text'].strip())
        
        # 保存带时间戳的详细信息
        detail_file = self.output_dir / f"{original_file_path.stem}_detailed.txt"
        with open(detail_file, 'w', encoding='utf-8') as f:
            f.write(f"文件: {original_file_path.name}\n")
            f.write(f"语言: {result.get('language', 'unknown')}\n")
            f.write("=" * 50 + "\n\n")
            
            # 写入完整文本
            f.write("完整文本:\n")
            f.write(result['text'].strip())
            f.write("\n\n" + "=" * 50 + "\n\n")
            
            # 写入分段文本（带时间戳）
            f.write("分段文本:\n")
            for segment in result['segments']:
                start_time = self.format_time(segment['start'])
                end_time = self.format_time(segment['end'])
                f.write(f"[{start_time} - {end_time}] {segment['text'].strip()}\n")
        
        print(f"  ├─ 转录结果已保存到: {output_file.name}")
        print(f"  └─ 详细信息已保存到: {detail_file.name}")
        print(f"✅ {original_file_path.name} 处理完成\n")
    
    def format_time(self, seconds):
        """格式化时间戳"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def process_directory(self):
        """处理 source 目录中的所有支持的文件"""
        if not self.source_dir.exists():
            print(f"❌ 源目录 {self.source_dir} 不存在")
            return
        
        # 查找所有支持的文件
        files = []
        for file_path in self.source_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                files.append(file_path)
        
        if not files:
            print(f"❌ 在 {self.source_dir} 目录中未找到支持的视频文件")
            print(f"支持的格式: {', '.join(self.supported_formats)}")
            return
        
        print(f"📁 找到 {len(files)} 个文件待处理")
        print(f"🤖 使用模型: {self.model_size}")
        print("=" * 60)
        
        # 加载模型
        self.load_model()
        print("=" * 60)
        
        # 处理每个文件
        for i, file_path in enumerate(files, 1):
            print(f"📹 [{i}/{len(files)}] 开始处理: {file_path.name}")
            print(f"📊 文件大小: {file_path.stat().st_size / (1024*1024):.1f} MB")
            
            result = self.transcribe_file(file_path)
            self.save_transcription(result, file_path)
        
        print("=" * 60)
        print(f"🎉 所有文件处理完成！共处理 {len(files)} 个文件")
        print(f"📂 结果保存在: {self.output_dir}")
        print("=" * 60)
    
    def process_single_file(self, file_path):
        """处理单个文件"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            print(f"❌ 文件不存在: {file_path}")
            return
        
        if file_path.suffix.lower() not in self.supported_formats:
            print(f"❌ 不支持的文件格式: {file_path.suffix}")
            print(f"支持的格式: {', '.join(self.supported_formats)}")
            return
        
        print(f"🤖 使用模型: {self.model_size}")
        print(f"📊 文件大小: {file_path.stat().st_size / (1024*1024):.1f} MB")
        print("=" * 60)
        
        # 加载模型
        self.load_model()
        print("=" * 60)
        
        print(f"📹 开始处理: {file_path.name}")
        
        # 处理文件
        result = self.transcribe_file(file_path)
        self.save_transcription(result, file_path)
        
        print("=" * 60)
        print(f"🎉 文件处理完成！")
        print("=" * 60)


@click.command()
@click.option('--model', default='base', 
              type=click.Choice(['tiny', 'base', 'small', 'medium', 'large']),
              help='Whisper 模型大小 (默认: base)')
@click.option('--file', type=click.Path(exists=True), 
              help='处理单个文件')
@click.option('--source-dir', default='source',
              help='源文件目录 (默认: source)')
@click.option('--output-dir', default='output',
              help='输出目录 (默认: output)')
def main(model, file, source_dir, output_dir):
    """
    基于 Whisper 的本地 ASR 服务
    
    使用示例:
    \b
    # 处理 source 目录中的所有视频文件
    python asr_service.py
    
    \b
    # 使用更大的模型
    python asr_service.py --model large
    
    \b
    # 处理单个文件
    python asr_service.py --file /path/to/video.mp4
    
    \b
    # 指定自定义目录
    python asr_service.py --source-dir /path/to/videos --output-dir /path/to/output
    """
    
    # 创建 ASR 服务实例
    asr = ASRService(model_size=model)
    asr.source_dir = Path(source_dir)
    asr.output_dir = Path(output_dir)
    asr.output_dir.mkdir(exist_ok=True)
    
    if file:
        # 处理单个文件
        asr.process_single_file(file)
    else:
        # 处理目录中的所有文件
        asr.process_directory()


if __name__ == "__main__":
    main()
