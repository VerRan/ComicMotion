# ComicMotion - Usage Examples

## 🚀 Quick Start Examples

### Example 1: Complete Workflow (Recommended)

```bash
# Assuming you have comic analysis results
python create_video_from_analysis.py analysis_results/comic_full_analysis.txt story_output mobile
```

**What this does:**
1. Reads your comic analysis file
2. Generates story understanding and video configuration
3. Creates a mobile-format video (1080x1920)
4. Saves video to `videos/comic_motion_mobile.mp4`

### Example 2: Step-by-Step Process

#### Step 1: Convert PDF to Images
```python
from pdf_to_images import pdf_to_images

# Convert your comic PDF
images = pdf_to_images("my_comic.pdf", "comic_pages", dpi=300)
print(f"✅ Extracted {len(images)} pages")
```

#### Step 2: Analyze with AI
```python
from image_analyzer import ComicImageAnalyzer

analyzer = ComicImageAnalyzer(region_name='us-west-2')
analyzer.batch_analyze_images("comic_pages", "analysis_results/my_comic_analysis.txt")
print("✅ AI analysis complete")
```

#### Step 3: Generate Story Scripts
```python
from story_analyzer import StoryAnalyzer

story_analyzer = StoryAnalyzer()
results = story_analyzer.analyze_full_story(
    "analysis_results/my_comic_analysis.txt", 
    "story_output"
)
print("✅ Story scripts generated")
```

#### Step 4: Create Video
```python
from auto_video_maker import ComicVideoMaker

maker = ComicVideoMaker("story_output/video_maker_config.json")
success = maker.create_video("my_comic_mobile.mp4", (1080, 1920))
print(f"✅ Video created: {'Success' if success else 'Failed'}")
```

## 🎥 Video Creation Examples

### Create Single Video Format

```python
from auto_video_maker import ComicVideoMaker

# Initialize with configuration
maker = ComicVideoMaker("story_output/video_maker_config.json")

# Create mobile video (TikTok/Instagram Stories)
maker.create_video("my_comic_mobile.mp4", (1080, 1920))

# Create standard video (YouTube/Desktop)
maker.create_video("my_comic_standard.mp4", (1920, 1080))

# Create square video (Instagram Posts)
maker.create_video("my_comic_square.mp4", (1080, 1080))
```

### Create All Formats at Once

```python
from auto_video_maker import ComicVideoMaker

maker = ComicVideoMaker("story_output/video_maker_config.json")
results = maker.create_multiple_versions()

# Check results
for result in results:
    status = "✅ Success" if result["success"] else "❌ Failed"
    print(f"{result['version']}: {status} - {result['file']}")
```

## ⚙️ Configuration Examples

### Custom Scene Configuration

Create your own `custom_config.json`:

```json
[
  {
    "image": "comic_pages/page_001.png",
    "duration": 4,
    "narration": "Our story begins in a peaceful village",
    "effect": "dream_fade"
  },
  {
    "image": "comic_pages/page_005.png",
    "duration": 3,
    "narration": "Suddenly, danger appears!",
    "effect": "shake_zoom"
  },
  {
    "image": "comic_pages/page_012.png",
    "duration": 5,
    "narration": "The hero must make a choice",
    "effect": "urgent_flash"
  },
  {
    "image": "comic_pages/page_018.png",
    "duration": 4,
    "narration": "A transformation begins",
    "effect": "transform_rotate"
  },
  {
    "image": "comic_pages/page_025.png",
    "duration": 6,
    "narration": "The final battle decides everything",
    "effect": "climax_zoom"
  }
]
```

Then use it:
```python
maker = ComicVideoMaker("custom_config.json")
maker.create_video("custom_video.mp4", (1080, 1920))
```

### Using Default Scenes

```python
# No configuration file - uses built-in scenes
maker = ComicVideoMaker()
maker.create_video("default_video.mp4", (1080, 1920))
```

## 🎨 Effect Examples

### Understanding Effects

```python
from auto_video_maker import ComicVideoMaker

# Each effect is designed for specific story moments:

scenes = [
    {
        "image": "comic_pages/opening.png",
        "duration": 4,
        "narration": "Once upon a time...",
        "effect": "dream_fade"  # Gentle, peaceful opening
    },
    {
        "image": "comic_pages/action.png", 
        "duration": 3,
        "narration": "Crash! Bang!",
        "effect": "shake_zoom"  # Dynamic action scene
    },
    {
        "image": "comic_pages/crisis.png",
        "duration": 4,
        "narration": "This is urgent!",
        "effect": "urgent_flash"  # High tension moment
    },
    {
        "image": "comic_pages/change.png",
        "duration": 5,
        "narration": "Everything changes now",
        "effect": "transform_rotate"  # Character transformation
    },
    {
        "image": "comic_pages/finale.png",
        "duration": 6,
        "narration": "The final showdown",
        "effect": "climax_zoom"  # Epic conclusion
    }
]
```

## 🎵 Audio Integration Examples

### Automatic Audio Detection

Place audio files in your project root:
```
ComicMotion/
├── background_music.mp3  # First priority
├── bgm.mp3              # Second priority  
├── music.mp3            # Third priority
└── ...
```

ComicMotion will automatically:
- Detect the first available audio file
- Trim it to match video length
- Set volume to 30% (background level)
- Sync with video

### Custom Audio Integration

```python
from moviepy.editor import AudioFileClip
from auto_video_maker import ComicVideoMaker

# Create video first
maker = ComicVideoMaker("story_output/video_maker_config.json")
maker.create_video("my_video.mp4", (1080, 1920))

# Then add custom audio (manual process)
from moviepy.editor import VideoFileClip

video = VideoFileClip("videos/my_video.mp4")
audio = AudioFileClip("my_custom_music.mp3").subclip(0, video.duration)
final_video = video.set_audio(audio.volumex(0.4))  # 40% volume
final_video.write_videofile("videos/my_video_with_custom_audio.mp4")
```

## 🧪 Testing Examples

### Test Configuration Loading

```python
from auto_video_maker import ComicVideoMaker

try:
    maker = ComicVideoMaker("story_output/video_maker_config.json")
    print(f"✅ Loaded {len(maker.scenes)} scenes successfully")
    
    # Display loaded scenes
    for i, scene in enumerate(maker.scenes, 1):
        print(f"Scene {i}: {scene['image']} ({scene['duration']}s) - {scene['effect']}")
        
except Exception as e:
    print(f"❌ Configuration loading failed: {e}")
```

### Test Image Availability

```python
from pathlib import Path
from auto_video_maker import ComicVideoMaker

maker = ComicVideoMaker("story_output/video_maker_config.json")

missing_images = []
existing_images = []

for scene in maker.scenes:
    if Path(scene['image']).exists():
        existing_images.append(scene['image'])
    else:
        missing_images.append(scene['image'])

print(f"✅ Found: {len(existing_images)} images")
print(f"❌ Missing: {len(missing_images)} images")

if missing_images:
    print("Missing files:")
    for img in missing_images:
        print(f"  - {img}")
```

## 🔧 Troubleshooting Examples

### Debug Subtitle Issues

```python
# Test subtitle positioning for different resolutions
from auto_video_maker import ComicVideoMaker

maker = ComicVideoMaker()

resolutions = [
    ("Standard", (1920, 1080)),
    ("Mobile", (1080, 1920)),
    ("Square", (1080, 1080))
]

for name, resolution in resolutions:
    settings = maker.get_subtitle_settings(resolution)
    print(f"{name} ({resolution[0]}x{resolution[1]}):")
    print(f"  Font size: {settings['fontsize']}")
    print(f"  Y position: {settings['y_position']}")
    print(f"  Max width: {settings['max_width']}")
    print()
```

### Check AWS Configuration

```python
import boto3
from story_analyzer import StoryAnalyzer

try:
    # Test AWS connection
    client = boto3.client('bedrock-runtime', region_name='us-west-2')
    print("✅ AWS connection successful")
    
    # Test story analyzer
    analyzer = StoryAnalyzer()
    print("✅ Story analyzer initialized")
    
except Exception as e:
    print(f"❌ AWS configuration issue: {e}")
```

## 📱 Platform-Specific Examples

### TikTok/Instagram Stories (Mobile)
```python
# Optimized for mobile viewing
maker = ComicVideoMaker("story_output/video_maker_config.json")
maker.create_video("tiktok_video.mp4", (1080, 1920))
```

### YouTube (Standard)
```python
# Optimized for desktop/TV viewing
maker = ComicVideoMaker("story_output/video_maker_config.json") 
maker.create_video("youtube_video.mp4", (1920, 1080))
```

### Instagram Posts (Square)
```python
# Optimized for Instagram feed
maker = ComicVideoMaker("story_output/video_maker_config.json")
maker.create_video("instagram_video.mp4", (1080, 1080))
```

## 🎬 Advanced Examples

### Custom Effect Duration

```json
{
  "image": "comic_pages/page_010.png",
  "duration": 8,
  "narration": "A very long and dramatic scene",
  "effect": "climax_zoom"
}
```

### Short Action Sequences

```json
[
  {
    "image": "comic_pages/action_01.png",
    "duration": 2,
    "narration": "Punch!",
    "effect": "shake_zoom"
  },
  {
    "image": "comic_pages/action_02.png", 
    "duration": 2,
    "narration": "Block!",
    "effect": "urgent_flash"
  },
  {
    "image": "comic_pages/action_03.png",
    "duration": 3,
    "narration": "Victory!",
    "effect": "climax_zoom"
  }
]
```

---

## 💡 Pro Tips

1. **Scene Duration**: 3-6 seconds works best for most scenes
2. **Narration Length**: Keep under 50 characters for mobile formats
3. **Effect Selection**: Match effects to story emotions
4. **Image Quality**: Use high-resolution source images (300 DPI+)
5. **Audio Balance**: Background music at 30% volume leaves room for narration

Happy video creating! 🎬✨