#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕显示修复
"""

from moviepy.editor import *
import numpy as np
from pathlib import Path

def test_subtitle_positions():
    """测试不同分辨率下的字幕位置"""
    
    # 测试分辨率
    resolutions = [
        ("标准版", (1920, 1080)),
        ("手机版", (1080, 1920)), 
        ("方形版", (1080, 1080))
    ]
    
    test_text = "This is a test subtitle to check positioning"
    
    for name, resolution in resolutions:
        print(f"\n🧪 测试 {name} ({resolution[0]}x{resolution[1]})")
        
        try:
            # 创建背景
            background = ColorClip(size=resolution, color=(50, 50, 100), duration=3)
            
            # 计算字幕设置
            width, height = resolution
            if width >= 1920:
                fontsize = 80
                margin = 100
            elif width >= 1080:
                fontsize = 60
                margin = 80
            else:
                fontsize = 40
                margin = 50
            
            bottom_margin = height * 0.15
            y_position = int(height - bottom_margin)
            max_width = width - (margin * 2)
            
            print(f"  字体大小: {fontsize}")
            print(f"  Y位置: {y_position} (距底部: {int(bottom_margin)})")
            print(f"  最大宽度: {max_width}")
            
            # 创建字幕
            subtitle = TextClip(test_text,
                              fontsize=fontsize,
                              color='white',
                              stroke_color='black', 
                              stroke_width=3,
                              font='Helvetica',
                              size=(max_width, None),
                              method='caption')
            
            subtitle = subtitle.set_position(('center', y_position)).set_duration(3)
            
            # 添加位置指示线
            # 顶部线
            top_line = ColorClip(size=(width, 5), color=(255, 0, 0), duration=3).set_position((0, 0))
            # 底部线  
            bottom_line = ColorClip(size=(width, 5), color=(255, 0, 0), duration=3).set_position((0, height-5))
            # 字幕位置线
            subtitle_line = ColorClip(size=(width, 3), color=(0, 255, 0), duration=3).set_position((0, y_position))
            
            # 合成
            video = CompositeVideoClip([background, top_line, bottom_line, subtitle_line, subtitle])
            
            # 导出
            output_file = f"test_subtitle_{name.lower().replace('版', '')}.mp4"
            video.write_videofile(output_file, fps=24, verbose=False, logger=None)
            print(f"  ✅ 测试视频已生成: {output_file}")
            
        except Exception as e:
            print(f"  ❌ 测试失败: {e}")

def test_chinese_subtitle():
    """测试中文字幕显示"""
    print("\n🧪 测试中文字幕")
    
    try:
        # 手机版分辨率
        resolution = (1080, 1920)
        background = ColorClip(size=resolution, color=(30, 30, 60), duration=3)
        
        # 中文测试文本
        chinese_text = "这是一个中文字幕测试，检查是否能正确显示"
        
        # 字幕设置
        fontsize = 60
        y_position = int(resolution[1] * 0.85)  # 85%位置
        max_width = resolution[0] - 160
        
        subtitle = TextClip(chinese_text,
                          fontsize=fontsize,
                          color='yellow',
                          stroke_color='black',
                          stroke_width=3,
                          font='Helvetica',
                          size=(max_width, None),
                          method='caption')
        
        subtitle = subtitle.set_position(('center', y_position)).set_duration(3)
        
        video = CompositeVideoClip([background, subtitle])
        video.write_videofile("test_chinese_subtitle.mp4", fps=24, verbose=False, logger=None)
        print("  ✅ 中文字幕测试完成: test_chinese_subtitle.mp4")
        
    except Exception as e:
        print(f"  ❌ 中文字幕测试失败: {e}")

if __name__ == "__main__":
    print("🧪 字幕显示测试")
    print("=" * 40)
    
    test_subtitle_positions()
    test_chinese_subtitle()
    
    print("\n✅ 测试完成！请查看生成的测试视频文件")