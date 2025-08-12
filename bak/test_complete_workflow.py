#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test the complete ComicMotion workflow
"""

import os
import sys
from pathlib import Path

def test_workflow_components():
    """Test if all workflow components are available"""
    
    print("🧪 Testing ComicMotion Workflow Components")
    print("=" * 50)
    
    # Test imports
    components = [
        ("PDF to Images", "pdf_to_images"),
        ("Image Analyzer", "image_analyzer"),
        ("Story Analyzer", "story_analyzer"),
        ("Video Maker", "auto_video_maker"),
        ("Complete Workflow", "complete_workflow")
    ]
    
    all_good = True
    
    for name, module in components:
        try:
            __import__(module)
            print(f"✅ {name}: Available")
        except ImportError as e:
            print(f"❌ {name}: Missing - {e}")
            all_good = False
    
    # Test AWS connection
    print(f"\n🔗 Testing AWS Connection...")
    try:
        import boto3
        client = boto3.client('bedrock-runtime', region_name='us-west-2')
        print("✅ AWS Connection: Available")
    except Exception as e:
        print(f"❌ AWS Connection: Failed - {e}")
        all_good = False
    
    # Test MoviePy
    print(f"\n🎥 Testing Video Processing...")
    try:
        import moviepy
        print("✅ MoviePy: Available")
    except ImportError as e:
        print(f"❌ MoviePy: Missing - {e}")
        all_good = False
    
    # Check directories
    print(f"\n📁 Checking Directories...")
    required_dirs = ["input", "comic_pages", "analysis_results", "story_output", "videos"]
    
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"✅ {dir_name}/: Exists")
        else:
            print(f"⚠️ {dir_name}/: Will be created when needed")
    
    print(f"\n📊 Component Test Results:")
    if all_good:
        print("🎉 All components are ready!")
        print("\n💡 Usage Examples:")
        print("  # Scripts only:")
        print("  python complete_workflow.py your_comic.pdf output_dir --scripts-only")
        print("  # With mobile video:")
        print("  python complete_workflow.py your_comic.pdf output_dir --video mobile")
        print("  # All video formats:")
        print("  python complete_workflow.py your_comic.pdf output_dir --video all")
    else:
        print("⚠️ Some components are missing. Please check the errors above.")
    
    return all_good

def show_workflow_help():
    """Show workflow usage help"""
    
    print("🎬 ComicMotion Complete Workflow Help")
    print("=" * 50)
    
    print("\n📋 Workflow Steps:")
    print("1. 📄 PDF → Images: Extract high-quality images from PDF")
    print("2. 🔍 AI Analysis: Understand comic content with Claude 3.5 Sonnet")
    print("3. 📚 Story Scripts: Generate story understanding and video scripts")
    print("4. 🎥 Video Creation: Produce dynamic videos with effects")
    
    print("\n⚙️ Usage Options:")
    print("python complete_workflow.py <PDF_file> [output_dir] [options]")
    
    print("\n🎯 Examples:")
    print("# Generate scripts only (no video)")
    print("python complete_workflow.py my_comic.pdf output --scripts-only")
    
    print("\n# Generate scripts + mobile video (1080x1920)")
    print("python complete_workflow.py my_comic.pdf output --video mobile")
    
    print("\n# Generate scripts + all video formats")
    print("python complete_workflow.py my_comic.pdf output --video all")
    
    print("\n📱 Video Formats:")
    print("- standard: 1920x1080 (YouTube, Desktop)")
    print("- mobile: 1080x1920 (TikTok, Instagram Stories)")
    print("- square: 1080x1080 (Instagram Posts)")
    print("- all: Generate all three formats")
    
    print("\n📁 Output Structure:")
    print("output_dir/")
    print("└── your_comic/")
    print("    ├── images/                    # Extracted images")
    print("    ├── story_output/              # Scripts and configs")
    print("    │   ├── story_synopsis.txt")
    print("    │   ├── video_script.txt")
    print("    │   └── video_maker_config.json")
    print("    └── your_comic_FINAL_REPORT.md")
    print("videos/                            # Generated videos")
    print("├── your_comic_mobile.mp4")
    print("└── ...")

def main():
    """Main function"""
    
    if len(sys.argv) > 1 and sys.argv[1] == "--help":
        show_workflow_help()
        return
    
    # Test components
    components_ready = test_workflow_components()
    
    if components_ready:
        print(f"\n🚀 Ready to process comics!")
        
        # Check for sample files
        sample_files = list(Path("input").glob("*.pdf")) if Path("input").exists() else []
        
        if sample_files:
            print(f"\n📄 Found {len(sample_files)} PDF files in input/ directory:")
            for pdf_file in sample_files[:3]:  # Show first 3
                print(f"  - {pdf_file.name}")
            
            if len(sample_files) > 3:
                print(f"  ... and {len(sample_files) - 3} more")
            
            print(f"\n💡 Try processing one:")
            print(f"python complete_workflow.py input/{sample_files[0].name} test_output --video mobile")
        else:
            print(f"\n📄 No PDF files found in input/ directory")
            print(f"💡 Add your comic PDF to input/ directory and run:")
            print(f"python complete_workflow.py input/your_comic.pdf test_output --video mobile")
    
    print(f"\n📚 For detailed help: python test_complete_workflow.py --help")

if __name__ == "__main__":
    main()