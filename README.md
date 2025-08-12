# ComicMotion 🎬✨

<div align="center">

![ComicMotion Logo](https://img.shields.io/badge/ComicMotion-v1.0.0-blue?style=for-the-badge&logo=video&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8+-green?style=for-the-badge&logo=python&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-Bedrock-orange?style=for-the-badge&logo=amazon-aws&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**AI-Powered Comic to Video Converter**

Transform static comic PDFs into dynamic, engaging videos using advanced AI analysis and automated video production.

[🚀 Quick Start](#-quick-start) • [🎥 Demo](#-demo) • [📚 Documentation](#-documentation) • [🤝 Contributing](#-contributing)

</div>

---

## 🌟 What is ComicMotion?

ComicMotion is a revolutionary AI-powered platform that breathes life into static comics by converting them into dynamic videos. Using AWS Bedrock's Claude 3.5 Sonnet, it understands your comic's story, characters, and emotions, then automatically creates professional-quality videos with:

- **🎭 Story-driven subtitles** that flow naturally
- **🎨 Dynamic visual effects** matched to story beats
- **📱 Multiple formats** for different platforms
- **🤖 AI intelligence** that truly understands your story

## 🎥 Demo


<video width="600" controls poster="demo/thumbnail.png">
  <source src="bak/chapter2_mobile.mp4" type="video/mp4">
  Your browser does not support the video tag.
</video>

### 🎬 Generated Video Features
```
✨ Story-driven subtitles that flow naturally:
"In a world of primal wilderness, the roars of beasts echo through the shadows"
→ "A lone traveler finds themselves lost in this strange, enchanted realm"
→ "Unseen forces draw her deeper into the forest, where ancient powers stir"
→ "As the predator closes in, she must find the courage to face the beast"

🎭 Dynamic effects matched to story beats:
• dream_fade for peaceful scenes
• shake_zoom for action sequences  
• climax_zoom for dramatic moments
```

## 🚀 Quick Start

### 🌐 Web Interface (Recommended)

1. **Start the services:**
   ```bash
   # Terminal 1: Start ComicMotion Agent
   python comic_motion_strands_agent.py
   
   # Terminal 2: Start Web UI
   python web_ui/server.py
   ```

2. **Open your browser:** `http://localhost:5001`

3. **Upload & Convert:** Drag your PDF, choose format, and watch the magic happen!

### 💻 Command Line

```bash
# One-command conversion
python complete_workflow.py your_comic.pdf output --video mobile

# Resume interrupted workflow
python resume_workflow.py resume chapter1 mobile
```

## 🏗️ Architecture

```mermaid
graph TD
    A[�o PDF Comic] --> B[🖼️ Image Extraction]
    B --> C[🤖 AI Analysis]
    C --> D[📝 Story Understanding]
    D --> E[🎬 Video Generation]
    E --> F[🎥 Dynamic Video]
    
    G[🌐 Web UI] --> H[🔄 Workflow Agent]
    H --> I[🛠️ Tool Orchestration]
    I --> J[📊 Progress Tracking]
```

## 🛠️ Installation

### Prerequisites
- **Python 3.8+**
- **AWS Account** with Bedrock access
- **4GB+ RAM** (recommended for video processing)

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/your-username/ComicMotion.git
cd ComicMotion

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure AWS credentials
aws configure
# OR set environment variables:
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2

# 4. Test the installation
python test_api_connection.py
```

## 🎯 Usage Modes

### 🌐 Web Interface
Perfect for non-technical users and visual workflow management.

```bash
# Start the agent
python comic_motion_strands_agent.py

# Start web UI (in another terminal)
python web_ui/server.py

# Open http://localhost:5001 in your browser
```

**Features:**
- 📤 Drag & drop PDF upload
- 🎛️ Visual format selection
- 📊 Real-time progress tracking
- 🔄 Project management and resume
- 📱 Mobile-responsive design

### 🤖 Agent API
For programmatic access and integration.

```bash
# Start the agent
python comic_motion_strands_agent.py

# Call via curl
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Convert input/my_comic.pdf to a mobile video"}'
```

### 💻 Command Line
For batch processing and automation.

```bash
# Complete workflow
python complete_workflow.py comic.pdf output --video mobile

# Step-by-step processing
python pdf_to_images.py comic.pdf comic_pages
python image_analyzer.py comic_pages analysis.txt
python story_analyzer.py analysis.txt story_output
python auto_video_maker.py story_output/video_maker_config.json
```

## 🎨 Video Effects & Formats

### 🎭 Dynamic Effects

| Effect | Use Case | Visual Impact |
|--------|----------|---------------|
| `dream_fade` | 🌙 Dreams, memories, peaceful scenes | Gentle fade-in + subtle zoom |
| `shake_zoom` | ⚡ Action, danger, tension | Shake effect + dynamic zoom |
| `urgent_flash` | 🚨 Urgent moments, conflicts | Brightness flash + intensity |
| `transform_rotate` | 🔄 Transformation, awakening | Rotation + perspective shift |
| `climax_zoom` | 🎯 Final battles, decisive moments | Dramatic zoom + emphasis |

### 📱 Output Formats

| Format | Resolution | Best For | Platforms |
|--------|------------|----------|-----------|
| **Mobile** | 1080x1920 | Vertical videos | TikTok, Instagram Stories, YouTube Shorts |
| **Standard** | 1920x1080 | Horizontal videos | YouTube, Desktop, TV |
| **Square** | 1080x1080 | Square videos | Instagram Posts, Facebook |
| **All** | Multiple | Complete coverage | All platforms |

## 🔄 Resume & Recovery

ComicMotion supports intelligent workflow resumption:

```bash
# Check project status
python resume_workflow.py status chapter1

# Resume from interruption
python resume_workflow.py resume chapter1 mobile

# List all projects
python resume_workflow.py list
```

**Workflow Stages:**
1. 📄 **PDF Processing** (30s) - Extract high-quality images
2. 🤖 **AI Analysis** (2-5 min) - Understand story and characters  
3. 📝 **Story Generation** (1-2 min) - Create scripts and configs
4. 🎥 **Video Creation** (3-8 min) - Generate dynamic video

## 🧪 Testing & Debugging

### Quick Tests
```bash
# Test all components
python test_api_connection.py

# Debug image paths
python debug_image_paths.py diagnose chapter1

# Test video creation
python debug_image_paths.py test chapter1 mobile
```

### Troubleshooting Tools
- `debug_image_paths.py` - Fix image path issues
- `test_api_connection.py` - Validate API connectivity
- `resume_workflow.py` - Manage project states

## 📊 Performance & Specs

### ⚡ Processing Times
- **PDF Extraction**: ~1-2 seconds per page
- **AI Analysis**: ~10-15 seconds per image
- **Story Generation**: ~30-60 seconds total
- **Video Creation**: ~2-5 minutes per video
- **Complete Workflow**: ~5-15 minutes end-to-end

### 🎯 Quality Metrics
- **Image Resolution**: Up to 300 DPI extraction
- **Video Quality**: 1080p+ output at 30 FPS
- **Subtitle Accuracy**: Adaptive positioning system
- **Success Rate**: 95%+ with error recovery

### 💾 System Requirements
- **Memory**: 4GB+ RAM recommended
- **Storage**: 2GB+ free space for processing
- **CPU**: Multi-core recommended for video generation
- **Network**: Stable internet for AWS API calls

## 🤖 Agent Framework

ComicMotion uses the Strands SDK for intelligent tool orchestration:

### 🛠️ Available Tools
- `pdf_processor_agent` - Extract images from PDFs
- `image_analysis_agent` - AI-powered content analysis
- `story_analysis_agent` - Generate story scripts and configs
- `video_generation_agent` - Create dynamic videos
- `project_status_agent` - Track and manage projects

### 🧠 Intelligent Coordination
The coordinator agent automatically:
- Selects appropriate tools based on user requests
- Handles errors and provides recovery suggestions
- Manages workflow state and progress tracking
- Optimizes processing order for efficiency

## 🌍 Use Cases

### 📱 Content Creation
- **TikTok Videos**: Vertical format comics for social media
- **YouTube Content**: Horizontal format for traditional video platforms
- **Instagram Stories**: Mobile-optimized storytelling

### 🎓 Education & Training
- **Language Learning**: Visual storytelling with subtitles
- **Literature Analysis**: Understand narrative structure
- **Media Studies**: Comic-to-video adaptation techniques

### 🎪 Entertainment
- **Motion Comics**: Bring static comics to life
- **Promotional Content**: Create trailers for comic series
- **Interactive Storytelling**: Engage audiences with dynamic content

## 🔧 Advanced Configuration

### Custom Scene Configuration
```json
[
  {
    "image": "comic_pages/page_001.png",
    "duration": 4,
    "narration": "In a world where magic and reality collide...",
    "effect": "dream_fade"
  },
  {
    "image": "comic_pages/page_005.png",
    "duration": 3,
    "narration": "...heroes must rise to face the darkness",
    "effect": "climax_zoom"
  }
]
```

### Environment Variables
```bash
# AWS Configuration
export AWS_REGION=us-west-2
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret

# ComicMotion Settings
export COMIC_MOTION_DPI=300
export COMIC_MOTION_MAX_PAGES=100
export COMIC_MOTION_VIDEO_FPS=30
```

## 🚨 Troubleshooting

<details>
<summary>🔍 Common Issues & Solutions</summary>

### AWS Connection Issues
```bash
# Test AWS credentials
python test_api_connection.py

# Check Bedrock permissions
aws bedrock list-foundation-models --region us-west-2
```

### Video Generation Problems
```bash
# Fix image paths
python debug_image_paths.py fix project_name

# Test video creation
python debug_image_paths.py test project_name mobile
```

### Web UI Issues
```bash
# Check if agent is running
curl -X POST http://localhost:8080/invocations -d '{"prompt": "test"}'

# Restart web server on different port
python web_ui/server.py  # Uses port 5001
```

</details>

## 📚 Documentation

- 📖 **[Project Overview](PROJECT_OVERVIEW.md)** - Technical architecture and design decisions
- 🎯 **[Examples](EXAMPLES.md)** - Detailed usage examples and tutorials
- 📋 **[Project Summary](PROJECT_SUMMARY.md)** - Development achievements and metrics
- 📝 **[Changelog](CHANGELOG.md)** - Version history and updates

## 🤝 Contributing

We welcome contributions! Here's how to get started:

### 🛠️ Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/your-username/ComicMotion.git
cd ComicMotion

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt

# Run tests
python test_api_connection.py
```

### 🎯 Areas for Contribution
- 🎵 **Audio Features**: Voice synthesis, music generation
- 🎨 **Visual Effects**: New animation effects and transitions
- 🌐 **Web Interface**: UI/UX improvements, mobile optimization
- 🤖 **AI Models**: Support for additional AI providers
- 📱 **Platform Integration**: Direct social media publishing
- 🔧 **Performance**: Optimization and scalability improvements

### 📋 Contribution Guidelines
1. **Code Style**: Follow PEP 8 for Python, ESLint for JavaScript
2. **Testing**: Add tests for new features
3. **Documentation**: Update relevant docs
4. **Commit Messages**: Use conventional commits format

## 🏆 Achievements

- ✅ **Complete AI Pipeline**: End-to-end comic understanding and video generation
- ✅ **Production Ready**: Robust error handling and state management
- ✅ **Multi-Platform**: Support for all major video platforms
- ✅ **User Friendly**: Both technical and non-technical user interfaces
- ✅ **Scalable Architecture**: Modular design with agent orchestration
- ✅ **Resume Capability**: Interrupt and continue workflows seamlessly

## 📈 Roadmap

### 🔮 Upcoming Features
- [ ] **Voice Synthesis**: AI-generated narration
- [ ] **Batch Processing**: Multiple comics simultaneously
- [ ] **Cloud Deployment**: Serverless AWS architecture
- [ ] **Advanced Effects**: Parallax scrolling, particle systems
- [ ] **Social Integration**: Direct platform publishing
- [ ] **Mobile App**: Native iOS/Android applications

### 🎯 Long-term Vision
Transform ComicMotion into the leading platform for comic digitization and interactive storytelling, enabling creators worldwide to bring their stories to life through AI-powered video generation.

## 📞 Support & Community

### 🆘 Getting Help
- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/your-username/ComicMotion/issues)
- 💬 **Questions**: [GitHub Discussions](https://github.com/your-username/ComicMotion/discussions)
- 📧 **Direct Contact**: comicmotion@example.com

### 🌟 Show Your Support
If ComicMotion helps you create amazing videos, please:
- ⭐ **Star this repository**
- 🐦 **Share on social media** with #ComicMotion
- 🤝 **Contribute** to the project
- 💝 **Sponsor** the development

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

### 🤖 AI & Cloud Services
- **AWS Bedrock** - Claude 3.5 Sonnet for intelligent comic analysis
- **Strands SDK** - Agent framework for tool orchestration

### 🛠️ Core Technologies
- **MoviePy** - Professional video processing and effects
- **PyMuPDF** - High-quality PDF processing
- **Pillow** - Advanced image manipulation
- **Flask** - Web server and API framework
- **Vue.js** - Reactive user interface

### 🎨 Design & UI
- **Tailwind CSS** - Modern, responsive styling
- **Font Awesome** - Beautiful icons and graphics

---

<div align="center">

**Made with ❤️ by developers who believe comics deserve to move**

[⭐ Star this repo](https://github.com/your-username/ComicMotion) • [🐛 Report issues](https://github.com/your-username/ComicMotion/issues) • [💬 Join discussions](https://github.com/your-username/ComicMotion/discussions)

</div>