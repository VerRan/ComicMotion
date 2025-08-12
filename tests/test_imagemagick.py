#!/usr/bin/env python3
import os
os.environ['IMAGEIO_FFMPEG_EXE'] = '/opt/homebrew/bin/ffmpeg'

from moviepy.editor import *
from moviepy.config import change_settings

# 设置ImageMagick路径
change_settings({"IMAGEMAGICK_BINARY": "/opt/homebrew/bin/magick"})

def test_with_config():
    # 创建纯色背景
    video = ColorClip(size=(1080, 1920), color=(0, 255, 0), duration=3)
    
    # 创建字幕
    txt = TextClip("配置测试字幕", fontsize=80, color='red', stroke_color='white', stroke_width=2)
    txt = txt.set_position('center').set_duration(3)
    
    # 合成
    result = CompositeVideoClip([video, txt])
    
    # 导出
    result.write_videofile("test_config.mp4", fps=24)
    print("配置测试完成")

if __name__ == "__main__":
    test_with_config()
