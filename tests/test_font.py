#!/usr/bin/env python3
from moviepy.editor import *

def test_different_fonts():
    # 创建纯色背景
    video = ColorClip(size=(1080, 1920), color=(0, 0, 255), duration=3)
    
    # 测试不同的字体设置
    try:
        # 方法1: 不指定字体
        txt1 = TextClip("测试1-无字体", fontsize=100, color='white')
        txt1 = txt1.set_position(('center', 200)).set_duration(3)
        
        # 方法2: 使用系统字体
        txt2 = TextClip("测试2-系统字体", fontsize=100, color='yellow', font='Arial')
        txt2 = txt2.set_position(('center', 400)).set_duration(3)
        
        # 方法3: 使用中文字体
        txt3 = TextClip("测试3-中文", fontsize=100, color='red', font='Helvetica')
        txt3 = txt3.set_position(('center', 600)).set_duration(3)
        
        # 合成
        result = CompositeVideoClip([video, txt1, txt2, txt3])
        
        # 导出
        result.write_videofile("test_fonts.mp4", fps=24)
        print("字体测试完成")
        
    except Exception as e:
        print(f"字体测试失败: {e}")
        
        # 如果失败，尝试最简单的方式
        try:
            txt = TextClip("简单测试", fontsize=100, color='white')
            txt = txt.set_position('center').set_duration(3)
            result = CompositeVideoClip([video, txt])
            result.write_videofile("test_simple.mp4", fps=24)
            print("简单测试完成")
        except Exception as e2:
            print(f"简单测试也失败: {e2}")

if __name__ == "__main__":
    test_different_fonts()
