#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test the complete workflow
"""

import os
from auto_video_maker import ComicVideoMaker

def test_config_loading():
    """Test loading configuration from JSON file"""
    
    print("🧪 Testing configuration loading...")
    
    config_file = "story_output/video_maker_config.json"
    
    if not os.path.exists(config_file):
        print(f"❌ Config file not found: {config_file}")
        print("Please run story_analyzer.py first to generate the config file")
        return False
    
    try:
        # Test loading config
        maker = ComicVideoMaker(config_file)
        
        print(f"✅ Successfully loaded {len(maker.scenes)} scenes from config")
        
        # Display loaded scenes
        print("\n📋 Loaded scenes:")
        for i, scene in enumerate(maker.scenes, 1):
            print(f"  {i}. {scene['image']}")
            print(f"     Duration: {scene['duration']}s")
            print(f"     Narration: {scene['narration']}")
            print(f"     Effect: {scene['effect']}")
            print()
        
        # Check which images exist
        existing_images = []
        missing_images = []
        
        for scene in maker.scenes:
            if os.path.exists(scene['image']):
                existing_images.append(scene['image'])
            else:
                missing_images.append(scene['image'])
        
        print(f"📊 Image availability:")
        print(f"  ✅ Found: {len(existing_images)} images")
        print(f"  ❌ Missing: {len(missing_images)} images")
        
        if missing_images:
            print(f"\n⚠️ Missing images:")
            for img in missing_images:
                print(f"    - {img}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to load config: {e}")
        return False

def test_default_scenes():
    """Test using default scenes"""
    
    print("\n🧪 Testing default scenes...")
    
    try:
        maker = ComicVideoMaker()  # No config file
        print(f"✅ Successfully initialized with {len(maker.scenes)} default scenes")
        return True
    except Exception as e:
        print(f"❌ Failed to initialize with default scenes: {e}")
        return False

if __name__ == "__main__":
    print("🧪 ComicMotion Workflow Test")
    print("=" * 40)
    
    # Test 1: Config loading
    config_test = test_config_loading()
    
    # Test 2: Default scenes
    default_test = test_default_scenes()
    
    print("\n📊 Test Results:")
    print(f"  Config loading: {'✅ PASS' if config_test else '❌ FAIL'}")
    print(f"  Default scenes: {'✅ PASS' if default_test else '❌ FAIL'}")
    
    if config_test and default_test:
        print("\n🎉 All tests passed! The workflow is ready to use.")
        print("\n💡 Next steps:")
        print("  1. Run: python auto_video_maker.py story_output/video_maker_config.json")
        print("  2. Or run: python create_video_from_analysis.py analysis_results/comic_full_analysis.txt")
    else:
        print("\n⚠️ Some tests failed. Please check the error messages above.")