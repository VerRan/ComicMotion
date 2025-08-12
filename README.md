# ComicMotion - AI-Powered Comic to Video Pipeline

🎬 **Transform comics into dynamic videos with AI-powered analysis and automated video generation**

ComicMotion is a complete pipeline that converts PDF comics into engaging videos through intelligent story analysis and automated video production.

## 🌟 Features

### 📄 PDF Processing
- Convert PDF comics to high-quality PNG images
- Automatic page extraction and optimization
- Support for various PDF formats

### 🤖 AI-Powered Analysis
- **Multi-image Story Understanding**: Uses AWS Bedrock Claude 3.5 Sonnet to analyze entire comic narratives
- **Character Analysis**: Deep understanding of character development and relationships
- **Scene Recognition**: Identifies key story moments and emotional beats
- **Dialogue Extraction**: Extracts and contextualizes text content

### 🎥 Video Generation
- **Automated Video Creation**: Converts analyzed comics into dynamic videos
- **Multiple Output Formats**: Standard (1920x1080), Mobile (1080x1920), Square (1080x1080)
- **Dynamic Effects**: Dream fade, shake zoom, urgent flash, transform rotate, climax zoom
- **Smart Subtitles**: Adaptive subtitle positioning and sizing
- **Background Music**: Automatic audio integration

### 📊 Story Intelligence
- **Story Synopsis**: Complete narrative understanding
- **Key Scene Identification**: A-level and B-level scene prioritization
- **Video Script Generation**: Detailed production scripts
- **Production Guides**: Complete workflow documentation

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **AWS Account** with Bedrock access
3. **MoviePy dependencies** (automatically installed)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/ComicMotion.git
cd ComicMotion

# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials
aws configure
# OR set environment variables:
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

### Complete Workflow (Recommended)

```bash
# Complete pipeline: PDF → Images → Analysis → Story → Video
python create_video_from_analysis.py analysis_results/comic_full_analysis.txt story_output mobile
```

## 📁 Project Structure

```
ComicMotion/
├── 📄 Core Scripts
│   ├── pdf_to_images.py          # PDF to image conversion
│   ├── image_analyzer.py         # AI image analysis
│   ├── story_analyzer.py         # Story understanding & script generation
│   └── auto_video_maker.py       # Video production engine
│
├── 🔧 Workflow Scripts
│   ├── create_video_from_analysis.py  # Complete workflow automation
│   └── test_workflow.py              # Testing and validation
│
├── 📂 Directories
│   ├── input/                    # Input PDF files
│   ├── comic_pages/             # Extracted images
│   ├── analysis_results/        # AI analysis outputs
│   ├── story_output/           # Story scripts and configs
│   ├── videos/                 # Generated videos
│   └── tests/                  # Test scripts and utilities
│
└── 📋 Configuration
    ├── config.py               # Configuration settings
    ├── requirements.txt        # Python dependencies
    └── README.md              # This file
```

## 🎯 Usage Examples

### 1. Step-by-Step Workflow

#### Step 1: Convert PDF to Images
```python
from pdf_to_images import pdf_to_images

# Convert PDF to images
images = pdf_to_images("your_comic.pdf", "comic_pages", dpi=300)
print(f"Extracted {len(images)} pages")
```

#### Step 2: Analyze Images with AI
```python
from image_analyzer import ComicImageAnalyzer

# Initialize analyzer
analyzer = ComicImageAnalyzer(region_name='us-west-2')

# Batch analyze all images
analyzer.batch_analyze_images("comic_pages", "analysis_results/comic_analysis.txt")
```

#### Step 3: Generate Story and Video Config
```python
from story_analyzer import StoryAnalyzer

# Analyze story and generate video configuration
analyzer = StoryAnalyzer()
results = analyzer.analyze_full_story("analysis_results/comic_analysis.txt", "story_output")
```

#### Step 4: Create Video
```python
from auto_video_maker import ComicVideoMaker

# Create video from generated configuration
maker = ComicVideoMaker("story_output/video_maker_config.json")
maker.create_video("my_comic_mobile.mp4", (1080, 1920))
```

### 2. Direct Video Creation

```bash
# Using generated configuration
python auto_video_maker.py story_output/video_maker_config.json

# Using default scenes
python auto_video_maker.py
```

### 3. Multiple Video Formats

```python
# Create all formats at once
maker = ComicVideoMaker("story_output/video_maker_config.json")
results = maker.create_multiple_versions()

# Results in videos/ directory:
# - videos/comic_motion_standard.mp4  (1920x1080)
# - videos/comic_motion_mobile.mp4    (1080x1920)  
# - videos/comic_motion_square.mp4    (1080x1080)
```

## 🎨 Video Effects

ComicMotion includes 5 dynamic effects optimized for different story moments:

- **`dream_fade`**: Gentle fade-in with subtle zoom for dreams, memories, peaceful scenes
- **`shake_zoom`**: Shake effect with zoom for action, danger, tension
- **`urgent_flash`**: Brightness flash for urgent moments, conflicts, climax
- **`transform_rotate`**: Rotation effect for transformation, awakening, change
- **`climax_zoom`**: Dramatic zoom for final battles, decisive moments

## 📊 Output Structure

```
story_output/
├── story_synopsis.txt           # 📖 Complete story summary
├── key_images.txt              # 🎯 Key scene identification
├── video_script.txt            # 🎬 Detailed video production script
├── character_analysis.txt      # 👥 Character development analysis
├── production_guide.txt        # 📋 Complete production workflow
├── video_maker_config.json     # ⚙️ Video generation configuration
└── video_maker_config.py       # 🐍 Python format configuration

videos/
├── comic_motion_standard.mp4   # 🖥️ Desktop/TV format
├── comic_motion_mobile.mp4     # 📱 Mobile/TikTok format
└── comic_motion_square.mp4     # ⬜ Instagram/Social format
```

## 🔧 Configuration

### AWS Settings
```python
# config.py
AWS_REGION = 'us-west-2'
MODEL_ID = 'us.anthropic.claude-3-haiku-20240307-v1:0'
```

### Video Settings
```python
# Default resolutions
RESOLUTIONS = {
    'standard': (1920, 1080),
    'mobile': (1080, 1920),
    'square': (1080, 1080)
}

# Video parameters
FPS = 30
CODEC = 'libx264'
AUDIO_CODEC = 'aac'
```

## 🧪 Testing

```bash
# Test the complete workflow
python test_workflow.py

# Test individual components
python tests/test_font.py
python tests/test_subtitle_fix.py
```

## 🎵 Audio Support

ComicMotion automatically detects and includes background music:

```
# Supported audio files (in project root):
- background_music.mp3
- bgm.mp3  
- music.mp3
```

Audio is automatically:
- Trimmed to video length
- Volume adjusted (30% for background)
- Synchronized with video

## 🚨 Troubleshooting

### AWS Issues
```bash
# Check AWS credentials
aws sts get-caller-identity

# Verify Bedrock access
aws bedrock list-foundation-models --region us-west-2

# Test Claude model access
aws bedrock-runtime invoke-model --region us-west-2 --model-id us.anthropic.claude-3-haiku-20240307-v1:0 --body '{"anthropic_version":"bedrock-2023-05-31","max_tokens":100,"messages":[{"role":"user","content":"Hello"}]}' output.json
```

### Video Generation Issues
```bash
# Check MoviePy installation
python -c "import moviepy; print('MoviePy OK')"

# Test font availability
python tests/test_font.py

# Debug subtitle positioning
python tests/test_subtitle_fix.py
```

### Common Solutions

1. **"No module named 'moviepy'"**
   ```bash
   pip install moviepy
   ```

2. **"Image not found" errors**
   - Ensure images are in `comic_pages/` directory
   - Check file permissions
   - Verify image file formats (PNG recommended)

3. **AWS permission errors**
   - Ensure Bedrock service is enabled in your region
   - Check IAM permissions for Bedrock access
   - Verify model access in AWS console

4. **Video export fails**
   - Check available disk space
   - Ensure `videos/` directory is writable
   - Try reducing video resolution

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **AWS Bedrock** for Claude 3.5 Sonnet AI capabilities
- **MoviePy** for video processing
- **Pillow** for image manipulation
- **PyPDF2** for PDF processing

## 📞 Support

- 🐛 **Issues**: [GitHub Issues](https://github.com/your-username/ComicMotion/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-username/ComicMotion/discussions)
- 📧 **Email**: your-email@example.com

---

**Made with ❤️ for comic creators and video enthusiasts**