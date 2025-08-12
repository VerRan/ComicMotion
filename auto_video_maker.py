#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Automatic Video Generator
Generate videos automatically based on images and scripts
"""

from moviepy.editor import *
import numpy as np
from pathlib import Path
import os

class ComicVideoMaker:
    def __init__(self, config_file=None):
        """
        Initialize ComicVideoMaker
        
        Args:
            config_file (str): Path to JSON config file with scenes data
        """
        if config_file and os.path.exists(config_file):
            self.scenes = self.load_scenes_from_config(config_file)
            print(f"✅ Loaded {len(self.scenes)} scenes from config: {config_file}")
        else:
            # Default scenes as fallback
            self.scenes = [
                {
                    "image": "comic_pages/page_007.png",
                    "duration": 4,
                    "narration": "Dream begins, reality blurs",
                    "effect": "dream_fade"
                },
                {
                    "image": "comic_pages/page_010.png", 
                    "duration": 4,
                    "narration": "Wolves appear, danger comes",
                    "effect": "shake_zoom"
                },
                {
                    "image": "comic_pages/page_020.png",
                    "duration": 5, 
                    "narration": "Desperate cry for help",
                    "effect": "urgent_flash"
                },
                {
                    "image": "comic_pages/page_036.png",
                    "duration": 5,
                    "narration": "Identity transforms, truth emerges", 
                    "effect": "transform_rotate"
                },
                {
                    "image": "comic_pages/page_065.png",
                    "duration": 6,
                    "narration": "Final showdown, fate decides",
                    "effect": "climax_zoom"
                }
            ]
            if config_file:
                print(f"⚠️ Config file not found: {config_file}, using default scenes")
            else:
                print("ℹ️ Using default scenes")
    
    def load_scenes_from_config(self, config_file):
        """Load scenes from JSON config file"""
        import json
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                scenes = json.load(f)
            
            # Validate scene format
            for i, scene in enumerate(scenes):
                required_keys = ['image', 'duration', 'narration', 'effect']
                for key in required_keys:
                    if key not in scene:
                        raise ValueError(f"Scene {i+1} missing required key: {key}")
                
                # Validate effect name
                valid_effects = ['dream_fade', 'shake_zoom', 'urgent_flash', 'transform_rotate', 'climax_zoom']
                if scene['effect'] not in valid_effects:
                    print(f"⚠️ Unknown effect '{scene['effect']}' in scene {i+1}, using 'dream_fade'")
                    scene['effect'] = 'dream_fade'
            
            return scenes
            
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON format in config file: {e}")
            raise
        except Exception as e:
            print(f"❌ Error loading config file: {e}")
            raise
    
    def apply_dream_fade(self, clip):
        """Dream fade-in effect"""
        return clip.fadein(1.0).resize(lambda t: 1 + 0.05*t/clip.duration)
    
    def apply_shake_zoom(self, clip):
        """Shake zoom effect"""
        # Simplified shake effect
        return clip.resize(lambda t: 1 + 0.02*np.sin(t*20))
    
    def apply_urgent_flash(self, clip):
        """Urgent flash effect - using color adjustment"""
        return clip.fx(lambda gf, t: gf(t) * 1.2)  # Increase brightness
    
    def apply_transform_rotate(self, clip):
        """Transform effect - slight rotation"""
        return clip.rotate(lambda t: 5*np.sin(t*2))
    
    def apply_climax_zoom(self, clip):
        """Climax zoom effect"""
        return clip.resize(lambda t: 1 + 0.1*t/clip.duration)
    
    def get_subtitle_settings(self, resolution):
        """Get subtitle settings based on resolution"""
        width, height = resolution
        
        # Adjust font size based on resolution
        if width >= 1920:  # Standard version
            fontsize = 80
            margin = 100
        elif width >= 1080:  # Mobile or square version
            fontsize = 60
            margin = 80
        else:
            fontsize = 40
            margin = 50
        
        # Subtitle position: safe distance from bottom
        bottom_margin = height * 0.15  # Use relative position, 15% from bottom
        y_position = height - bottom_margin
        
        return {
            'fontsize': fontsize,
            'margin': margin,
            'y_position': int(y_position),
            'max_width': width - (margin * 2)
        }
    
    def add_subtitles_to_video(self, video, resolution):
        """Add subtitles to the complete video"""
        subtitle_clips = []
        current_time = 0
        settings = self.get_subtitle_settings(resolution)
        
        for scene in self.scenes:
            if scene.get("narration"):
                try:
                    # 创建字幕，支持自动换行
                    subtitle = TextClip(scene["narration"], 
                                      fontsize=settings['fontsize'], 
                                      color='white',
                                      stroke_color='black',
                                      stroke_width=3,
                                      font='Helvetica',  # 更好的字体支持
                                      size=(settings['max_width'], None),  # 宽度限制，高度自适应
                                      method='caption')  # 使用caption方法支持自动换行
                    
                    subtitle = subtitle.set_position(('center', settings['y_position'])).set_duration(scene["duration"]).set_start(current_time)
                    subtitle_clips.append(subtitle)
                    print(f"  ✅ 字幕时间 {current_time}s-{current_time+scene['duration']}s: {scene['narration']}")
                    print(f"     位置: center, {settings['y_position']} | 字体大小: {settings['fontsize']}")
                except Exception as e:
                    print(f"  ⚠️  字幕创建失败: {e}")
                    # 备用方案：简化字幕
                    try:
                        subtitle = TextClip(scene["narration"], 
                                          fontsize=settings['fontsize'], 
                                          color='white',
                                          stroke_color='black',
                                          stroke_width=2)
                        subtitle = subtitle.set_position(('center', settings['y_position'])).set_duration(scene["duration"]).set_start(current_time)
                        subtitle_clips.append(subtitle)
                        print(f"  ✅ 使用备用字幕方案")
                    except Exception as e2:
                        print(f"  ❌ 备用字幕方案也失败: {e2}")
            
            current_time += scene["duration"]
        
        if subtitle_clips:
            return CompositeVideoClip([video] + subtitle_clips)
        else:
            return video
    
    def create_video(self, output_file="comic_motion_video.mp4", resolution=(1920, 1080)):
        """Create video"""
        # Ensure videos directory exists
        videos_dir = Path("videos")
        videos_dir.mkdir(exist_ok=True)
        
        # Update output file path to include videos directory if not already specified
        if not output_file.startswith("videos/") and "/" not in output_file:
            output_file = f"videos/{output_file}"
        
        clips = []
        
        print("🎬 Processing images...")
        
        for i, scene in enumerate(self.scenes, 1):
            print(f"Processing image {i}/{len(self.scenes)}: {scene['image']}")
            
            if not Path(scene["image"]).exists():
                print(f"⚠️ Image not found, skipping: {scene['image']}")
                continue
                
            # Create image clip
            clip = ImageClip(scene["image"], duration=scene["duration"])
            
            # Resize to fit target resolution
            clip = clip.resize(resolution)
            
            # Apply effects
            effect_name = scene["effect"]
            if hasattr(self, f"apply_{effect_name}"):
                try:
                    effect_func = getattr(self, f"apply_{effect_name}")
                    clip = effect_func(clip)
                    print(f"  ✅ Applied effect: {effect_name}")
                except Exception as e:
                    print(f"  ⚠️ Effect application failed: {e}")
            
            # Add fade in/out (before subtitles)
            if i == 1:  # First segment
                clip = clip.fadein(0.5)
            if i == len(self.scenes):  # Last segment
                clip = clip.fadeout(0.5)
            
            # Note: Subtitles will be added uniformly at the end
            
            clips.append(clip)
        
        if not clips:
            print("❌ No valid image files found")
            return False
        
        print("🔗 Composing video clips...")
        # Compose video
        final_video = concatenate_videoclips(clips, method="compose")
        
        print("📝 Adding subtitles...")
        # Add subtitles uniformly
        final_video = self.add_subtitles_to_video(final_video, resolution)
        
        # 添加背景音乐（如果存在）
        audio_files = ["background_music.mp3", "bgm.mp3", "music.mp3"]
        audio_added = False
        
        for audio_file in audio_files:
            if Path(audio_file).exists():
                print(f"🎵 添加背景音乐: {audio_file}")
                try:
                    audio = AudioFileClip(audio_file).subclip(0, final_video.duration)
                    # 降低音量，为旁白留空间
                    audio = audio.volumex(0.3)
                    final_video = final_video.set_audio(audio)
                    audio_added = True
                    break
                except Exception as e:
                    print(f"⚠️  音频添加失败: {e}")
        
        if not audio_added:
            print("ℹ️  未找到背景音乐文件，将生成无声视频")
        
        print(f"📤 导出视频: {output_file}")
        # 导出视频
        try:
            final_video.write_videofile(
                output_file,
                fps=30,
                codec='libx264',
                audio_codec='aac' if audio_added else None,
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            print(f"✅ 视频生成完成: {output_file}")
            return True
        except Exception as e:
            print(f"❌ 视频导出失败: {e}")
            return False
    
    def create_multiple_versions(self):
        """Create multiple versions of the video"""
        versions = [
            {
                "name": "standard",
                "resolution": (1920, 1080),
                "filename": "comic_motion_standard.mp4"
            },
            {
                "name": "mobile", 
                "resolution": (1080, 1920),
                "filename": "comic_motion_mobile.mp4"
            },
            {
                "name": "square",
                "resolution": (1080, 1080), 
                "filename": "comic_motion_square.mp4"
            }
        ]
        
        results = []
        for version in versions:
            print(f"\n🎬 Creating {version['name']} version...")
            success = self.create_video(version["filename"], version["resolution"])
            # Update the file path to include videos directory for the result
            file_path = f"videos/{version['filename']}" if not version['filename'].startswith("videos/") else version['filename']
            results.append({
                "version": version["name"],
                "file": file_path,
                "success": success
            })
        
        return results


def check_dependencies():
    """Check dependencies"""
    try:
        import moviepy
        print("✅ MoviePy installed")
        return True
    except ImportError:
        print("❌ MoviePy not installed")
        print("Please run: pip install moviepy")
        return False


def main():
    """Main function"""
    import sys
    
    print("🎬 ComicMotion Automatic Video Generator")
    print("=" * 40)
    
    # Parse command line arguments
    config_file = None
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
        print(f"📄 Using config file: {config_file}")
    else:
        print("💡 Usage: python auto_video_maker.py [config_file.json]")
        print("   Example: python auto_video_maker.py story_output/video_maker_config.json")
        print("   Or run without arguments to use default scenes")
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Initialize video maker with config file
    try:
        maker = ComicVideoMaker(config_file)
    except Exception as e:
        print(f"❌ Failed to initialize video maker: {e}")
        return
    
    # Check image files
    print(f"\n🔍 Checking image files for {len(maker.scenes)} scenes...")
    missing_files = []
    existing_files = []
    
    for scene in maker.scenes:
        if Path(scene["image"]).exists():
            existing_files.append(scene["image"])
            print(f"  ✅ {scene['image']}")
        else:
            missing_files.append(scene["image"])
            print(f"  ❌ {scene['image']}")
    
    if not existing_files:
        print("\n❌ No image files found!")
        print("Please ensure the following images exist:")
        for scene in maker.scenes:
            print(f"  - {scene['image']}")
        return
    
    if missing_files:
        print(f"\n⚠️ Missing {len(missing_files)} image files, will skip these scenes")
    
    print(f"\n✅ Found {len(existing_files)} valid image files")
    
    # Ask user for choice
    print("\n🎯 Choose production mode:")
    print("1. Standard (1920x1080)")
    print("2. Mobile (1080x1920)")  
    print("3. Square (1080x1080)")
    print("4. All versions")
    
    try:
        choice = input("\nPlease choose (1-4): ").strip()
        
        if choice == "1":
            maker.create_video("comic_motion_standard.mp4", (1920, 1080))
        elif choice == "2":
            maker.create_video("comic_motion_mobile.mp4", (1080, 1920))
        elif choice == "3":
            maker.create_video("comic_motion_square.mp4", (1080, 1080))
        elif choice == "4":
            results = maker.create_multiple_versions()
            print("\n📊 Production results:")
            for result in results:
                status = "✅ Success" if result["success"] else "❌ Failed"
                print(f"  {result['version']}: {status} - {result['file']}")
        else:
            print("Invalid choice, creating standard version...")
            maker.create_video("comic_motion_standard.mp4", (1920, 1080))
            
    except KeyboardInterrupt:
        print("\n\n👋 Production cancelled")
    except Exception as e:
        print(f"\n❌ 制作过程中出现错误: {e}")


if __name__ == "__main__":
    main()