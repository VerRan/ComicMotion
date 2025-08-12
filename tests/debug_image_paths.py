#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug Image Paths - Diagnose and fix image path issues in ComicMotion
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Any

def diagnose_project_structure(project_name: str = None):
    """Diagnose project structure and image paths"""
    
    print("🔍 ComicMotion Project Structure Diagnosis")
    print("=" * 50)
    
    projects_dir = Path("comic_projects")
    
    if not projects_dir.exists():
        print("❌ No comic_projects directory found")
        return
    
    if project_name:
        project_dirs = [projects_dir / project_name] if (projects_dir / project_name).exists() else []
    else:
        project_dirs = [d for d in projects_dir.iterdir() if d.is_dir()]
    
    if not project_dirs:
        print(f"❌ No projects found" + (f" (looking for '{project_name}')" if project_name else ""))
        return
    
    for project_dir in project_dirs:
        diagnose_single_project(project_dir)

def diagnose_single_project(project_dir: Path):
    """Diagnose a single project"""
    
    project_name = project_dir.name
    print(f"\n📁 Project: {project_name}")
    print("-" * 30)
    
    # Check directory structure
    images_dir = project_dir / "images"
    story_dir = project_dir / "story_output"
    config_file = story_dir / "video_maker_config.json"
    
    print(f"📂 Project structure:")
    print(f"   {'✅' if images_dir.exists() else '❌'} images/ directory")
    print(f"   {'✅' if story_dir.exists() else '❌'} story_output/ directory")
    print(f"   {'✅' if config_file.exists() else '❌'} video_maker_config.json")
    
    # Check images
    if images_dir.exists():
        image_files = list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg"))
        print(f"\n🖼️ Found {len(image_files)} image files:")
        for img in sorted(image_files)[:5]:  # Show first 5
            print(f"   • {img.name}")
        if len(image_files) > 5:
            print(f"   ... and {len(image_files) - 5} more")
    
    # Check config file
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            
            print(f"\n⚙️ Video config has {len(config_data)} scenes:")
            
            path_issues = []
            for i, scene in enumerate(config_data):
                scene_image = scene.get("image", "")
                image_filename = Path(scene_image).name
                actual_path = images_dir / image_filename
                
                exists = actual_path.exists()
                status = "✅" if exists else "❌"
                print(f"   {status} Scene {i+1}: {image_filename}")
                
                if not exists:
                    path_issues.append({
                        "scene": i+1,
                        "config_path": scene_image,
                        "expected_path": str(actual_path),
                        "filename": image_filename
                    })
            
            if path_issues:
                print(f"\n🔧 Path Issues Found ({len(path_issues)}):")
                for issue in path_issues:
                    print(f"   Scene {issue['scene']}: {issue['filename']} not found")
                    print(f"      Config: {issue['config_path']}")
                    print(f"      Expected: {issue['expected_path']}")
                
                # Suggest fixes
                print(f"\n💡 Suggested Fixes:")
                print(f"   1. Check if images were extracted properly")
                print(f"   2. Verify image file names match config")
                print(f"   3. Run fix_image_paths() function")
            else:
                print(f"\n✅ All image paths are valid!")
                
        except Exception as e:
            print(f"\n❌ Error reading config file: {e}")

def fix_image_paths(project_name: str):
    """Fix image paths in video config"""
    
    print(f"🔧 Fixing Image Paths for Project: {project_name}")
    print("=" * 50)
    
    project_dir = Path("comic_projects") / project_name
    if not project_dir.exists():
        print(f"❌ Project not found: {project_name}")
        return False
    
    images_dir = project_dir / "images"
    config_file = project_dir / "story_output" / "video_maker_config.json"
    
    if not config_file.exists():
        print(f"❌ Config file not found: {config_file}")
        return False
    
    if not images_dir.exists():
        print(f"❌ Images directory not found: {images_dir}")
        return False
    
    # Get available images
    available_images = {}
    for img_file in images_dir.glob("*.png"):
        available_images[img_file.name] = str(img_file)
    for img_file in images_dir.glob("*.jpg"):
        available_images[img_file.name] = str(img_file)
    
    print(f"📂 Found {len(available_images)} available images")
    
    # Load and fix config
    try:
        with open(config_file, 'r') as f:
            config_data = json.load(f)
        
        fixes_made = 0
        for scene in config_data:
            original_path = scene.get("image", "")
            filename = Path(original_path).name
            
            if filename in available_images:
                new_path = available_images[filename]
                if scene["image"] != new_path:
                    print(f"🔧 Fixing: {filename}")
                    print(f"   From: {scene['image']}")
                    print(f"   To:   {new_path}")
                    scene["image"] = new_path
                    fixes_made += 1
            else:
                print(f"⚠️ Image not found: {filename}")
        
        if fixes_made > 0:
            # Backup original
            backup_file = config_file.with_suffix('.json.backup')
            with open(backup_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            print(f"💾 Backup saved: {backup_file}")
            
            # Save fixed config
            with open(config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            print(f"✅ Fixed {fixes_made} image paths")
            return True
        else:
            print(f"ℹ️ No fixes needed - all paths are correct")
            return True
            
    except Exception as e:
        print(f"❌ Error fixing paths: {e}")
        return False

def create_test_video(project_name: str, video_mode: str = "mobile"):
    """Test video creation with fixed paths"""
    
    print(f"🎬 Testing Video Creation: {project_name}")
    print("=" * 50)
    
    project_dir = Path("comic_projects") / project_name
    config_file = project_dir / "story_output" / "video_maker_config.json"
    
    if not config_file.exists():
        print(f"❌ Config file not found: {config_file}")
        return False
    
    try:
        from auto_video_maker import ComicVideoMaker
        
        print(f"🔧 Initializing video maker...")
        video_maker = ComicVideoMaker(str(config_file))
        
        print(f"📊 Loaded {len(video_maker.scenes)} scenes")
        
        # Check image availability
        missing_images = []
        for i, scene in enumerate(video_maker.scenes):
            if not Path(scene["image"]).exists():
                missing_images.append(f"Scene {i+1}: {Path(scene['image']).name}")
        
        if missing_images:
            print(f"❌ Missing images:")
            for missing in missing_images:
                print(f"   • {missing}")
            return False
        
        print(f"✅ All images found!")
        
        # Create video
        resolutions = {
            "standard": (1920, 1080),
            "mobile": (1080, 1920),
            "square": (1080, 1080)
        }
        
        output_filename = f"{project_name}_{video_mode}_test.mp4"
        print(f"🎥 Creating {video_mode} video: {output_filename}")
        
        success = video_maker.create_video(output_filename, resolutions[video_mode])
        
        if success:
            print(f"✅ Video created successfully: videos/{output_filename}")
            return True
        else:
            print(f"❌ Video creation failed")
            return False
            
    except Exception as e:
        print(f"❌ Error creating video: {e}")
        return False

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) < 2:
        print("🔍 ComicMotion Image Path Debugger")
        print("=" * 40)
        print("Usage:")
        print("  python debug_image_paths.py diagnose [project_name]")
        print("  python debug_image_paths.py fix <project_name>")
        print("  python debug_image_paths.py test <project_name> [video_mode]")
        print("\nExamples:")
        print("  python debug_image_paths.py diagnose")
        print("  python debug_image_paths.py diagnose chapter1")
        print("  python debug_image_paths.py fix chapter1")
        print("  python debug_image_paths.py test chapter1 mobile")
        return
    
    command = sys.argv[1]
    
    if command == "diagnose":
        project_name = sys.argv[2] if len(sys.argv) > 2 else None
        diagnose_project_structure(project_name)
    
    elif command == "fix":
        if len(sys.argv) < 3:
            print("❌ Please specify project name")
            return
        project_name = sys.argv[2]
        fix_image_paths(project_name)
    
    elif command == "test":
        if len(sys.argv) < 3:
            print("❌ Please specify project name")
            return
        project_name = sys.argv[2]
        video_mode = sys.argv[3] if len(sys.argv) > 3 else "mobile"
        create_test_video(project_name, video_mode)
    
    else:
        print(f"❌ Unknown command: {command}")

if __name__ == "__main__":
    main()