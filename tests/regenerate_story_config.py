#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regenerate Story Configuration with Improved Narration
"""

import os
import json
from pathlib import Path
from story_analyzer import StoryAnalyzer

def regenerate_video_config(project_name: str):
    """Regenerate video configuration with improved narration"""
    
    print(f"🔄 Regenerating video config for: {project_name}")
    print("=" * 50)
    
    # Check if project exists
    project_dir = Path("comic_projects") / project_name
    if not project_dir.exists():
        print(f"❌ Project not found: {project_name}")
        return False
    
    # Check if analysis file exists
    analysis_file = project_dir / f"{project_name}_analysis.txt"
    if not analysis_file.exists():
        print(f"❌ Analysis file not found: {analysis_file}")
        return False
    
    # Initialize story analyzer
    analyzer = StoryAnalyzer(region_name='us-west-2')
    
    try:
        print("🤖 Generating new story configuration with improved narration...")
        
        # Generate new configuration
        story_dir = project_dir / "story_output"
        results = analyzer.analyze_full_story(str(analysis_file), str(story_dir))
        
        # Check the new config
        config_file = story_dir / "video_maker_config.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            
            print(f"✅ Generated new configuration with {len(config_data)} scenes")
            print("\n📝 New Narrative Flow:")
            
            for i, scene in enumerate(config_data, 1):
                duration = scene.get('duration', 0)
                narration = scene.get('narration', '')
                effect = scene.get('effect', '')
                
                print(f"  {i}. [{duration}s] {narration}")
                print(f"     Effect: {effect}")
                print()
            
            # Test narrative flow
            print("🔗 Testing Story Continuity:")
            full_story = " → ".join([scene.get('narration', '') for scene in config_data])
            print(f"   {full_story}")
            
            return True
        else:
            print("❌ Failed to generate configuration file")
            return False
            
    except Exception as e:
        print(f"❌ Error regenerating config: {e}")
        return False

def compare_old_vs_new(project_name: str):
    """Compare old and new configurations"""
    
    print(f"\n📊 Comparing Old vs New Configuration")
    print("=" * 50)
    
    project_dir = Path("comic_projects") / project_name
    config_file = project_dir / "story_output" / "video_maker_config.json"
    backup_file = config_file.with_suffix('.json.backup')
    
    if backup_file.exists():
        print("📜 OLD Configuration:")
        with open(backup_file, 'r') as f:
            old_config = json.load(f)
        
        for i, scene in enumerate(old_config, 1):
            print(f"  {i}. {scene.get('narration', '')}")
        
        print("\n✨ NEW Configuration:")
        with open(config_file, 'r') as f:
            new_config = json.load(f)
        
        for i, scene in enumerate(new_config, 1):
            print(f"  {i}. {scene.get('narration', '')}")
        
        print("\n🔗 Story Flow Comparison:")
        old_flow = " → ".join([scene.get('narration', '') for scene in old_config])
        new_flow = " → ".join([scene.get('narration', '') for scene in new_config])
        
        print(f"OLD: {old_flow}")
        print(f"NEW: {new_flow}")
        
    else:
        print("⚠️ No backup file found for comparison")

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) < 2:
        print("🔄 Regenerate Story Configuration")
        print("=" * 40)
        print("Usage: python regenerate_story_config.py <project_name>")
        print("Example: python regenerate_story_config.py chapter1")
        return
    
    project_name = sys.argv[1]
    
    # Regenerate configuration
    success = regenerate_video_config(project_name)
    
    if success:
        # Compare old vs new
        compare_old_vs_new(project_name)
        
        print(f"\n🎬 Next Steps:")
        print(f"1. Review the new narrative flow above")
        print(f"2. Test video generation: python debug_image_paths.py test {project_name} mobile")
        print(f"3. Or resume workflow: python resume_workflow.py resume {project_name} mobile")
    else:
        print(f"\n❌ Failed to regenerate configuration for {project_name}")

if __name__ == "__main__":
    main()