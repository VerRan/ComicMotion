#!/usr/bin/env python3
from moviepy.editor import *

# 测试在现有视频上添加字幕
def test_subtitle_on_existing_video():
    try:
        # 读取现有视频
        video = VideoFileClip("comic_motion_mobile.mp4")
        print(f"✅ 视频加载成功，时长: {video.duration}s")
        
        # 字幕数据
        subtitles = [
            {"text": "梦境开始，现实模糊", "start": 0, "duration": 4},
            {"text": "狼群出现，危险降临", "start": 4, "duration": 4},
            {"text": "绝望求救，命悬一线", "start": 8, "duration": 5},
            {"text": "身份转变，真相浮现", "start": 13, "duration": 5},
            {"text": "最终对决，命运抉择", "start": 18, "duration": 6}
        ]
        
        # 创建字幕
        subtitle_clips = []
        for sub in subtitles:
            subtitle = TextClip(sub["text"], 
                              fontsize=60, 
                              color='red', 
                              stroke_color='black',
                              stroke_width=3)
            subtitle = subtitle.set_position(('center', video.h-100)).set_duration(sub["duration"]).set_start(sub["start"])
            subtitle_clips.append(subtitle)
            print(f"  ✅ 字幕: {sub['start']}s-{sub['start']+sub['duration']}s: {sub['text']}")
        
        # 合成视频和字幕
        final_video = CompositeVideoClip([video] + subtitle_clips)
        
        # 导出
        final_video.write_videofile("comic_motion_with_subtitles.mp4", fps=30)
        print("✅ 带字幕视频生成完成: comic_motion_with_subtitles.mp4")
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")

if __name__ == "__main__":
    test_subtitle_on_existing_video()
