#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Complete Workflow
End-to-end processing: PDF → Images → AI Analysis → Story Scripts → Video Generation
"""

import os
import sys
from pathlib import Path
from pdf_to_images import pdf_to_images
from image_analyzer import ComicImageAnalyzer
from story_analyzer import StoryAnalyzer
from auto_video_maker import ComicVideoMaker


class ComicMotionWorkflow:
    def __init__(self, aws_region='us-west-2'):
        """
        Initialize complete workflow
        
        Args:
            aws_region (str): AWS region
        """
        self.image_analyzer = ComicImageAnalyzer(region_name=aws_region)
        self.story_analyzer = StoryAnalyzer(region_name=aws_region)
        self.aws_region = aws_region
    
    def process_comic_to_video(self, pdf_path, output_base_dir="comic_motion_output", 
                              dpi=300, video_mode="mobile", create_video=True):
        """
        Complete workflow: PDF → Images → AI Analysis → Story Scripts → Video Generation
        
        Args:
            pdf_path (str): PDF file path
            output_base_dir (str): Output base directory
            dpi (int): Image resolution
            video_mode (str): Video format - "standard", "mobile", "square", or "all"
            create_video (bool): Whether to create video (False for script-only)
            
        Returns:
            dict: Processing result information
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Create output directory structure
        comic_name = Path(pdf_path).stem
        base_dir = Path(output_base_dir) / comic_name
        images_dir = base_dir / "images"
        story_dir = base_dir / "story_output"
        videos_dir = Path("videos")  # Videos go to global videos directory
        
        # Create directories
        for dir_path in [images_dir, story_dir, videos_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        print(f"🚀 Starting ComicMotion Complete Workflow")
        print(f"📖 Comic Name: {comic_name}")
        print(f"📁 Output Directory: {base_dir}")
        print(f"🎥 Video Mode: {video_mode}")
        print(f"🎬 Create Video: {'Yes' if create_video else 'Scripts Only'}")
        print("=" * 60)
        
        # Step 1: PDF to Images
        print("\n📄 Step 1: PDF to Images")
        try:
            image_paths = pdf_to_images(pdf_path, str(images_dir), dpi)
            print(f"✅ Successfully generated {len(image_paths)} images")
        except Exception as e:
            print(f"❌ PDF conversion failed: {str(e)}")
            return {"success": False, "error": str(e), "step": "pdf_conversion"}
        
        # Step 2: AI Image Analysis
        print("\n🔍 Step 2: AI Image Content Analysis")
        try:
            # Multi-image batch analysis
            analysis_file = base_dir / f"{comic_name}_full_analysis.txt"
            self.image_analyzer.batch_analyze_images_multi(
                str(images_dir), 
                str(analysis_file), 
                batch_size=4
            )
            print(f"✅ Image analysis completed")
        except Exception as e:
            print(f"❌ Image analysis failed: {str(e)}")
            return {
                "success": False, 
                "error": str(e),
                "step": "image_analysis",
                "images_generated": len(image_paths)
            }
        
        # Step 3: Story Understanding and Video Script Generation
        print("\n📚 Step 3: Story Understanding and Video Script Generation")
        try:
            story_results = self.story_analyzer.analyze_full_story(
                str(analysis_file), 
                str(story_dir)
            )
            print(f"✅ Story analysis and script generation completed")
        except Exception as e:
            print(f"❌ Story analysis failed: {str(e)}")
            return {
                "success": False, 
                "error": str(e),
                "step": "story_analysis",
                "images_generated": len(image_paths),
                "analysis_completed": True
            }
        
        # Step 4: Video Generation (if requested)
        video_results = None
        if create_video:
            print("\n🎥 Step 4: Video Generation")
            try:
                config_file = story_results.get("config_file")
                if not config_file or not os.path.exists(config_file):
                    raise FileNotFoundError("Video configuration file not found")
                
                # Initialize video maker with generated configuration
                video_maker = ComicVideoMaker(config_file)
                
                # Check image availability
                missing_images = []
                for scene in video_maker.scenes:
                    scene_image_path = Path(scene["image"])
                    # Try to find image in our images directory
                    if not scene_image_path.exists():
                        # Try relative to images directory
                        alt_path = images_dir / scene_image_path.name
                        if alt_path.exists():
                            scene["image"] = str(alt_path)
                        else:
                            missing_images.append(str(scene_image_path))
                
                if missing_images:
                    print(f"⚠️ Warning: {len(missing_images)} images not found, will use available images")
                
                # Create video(s) based on mode
                if video_mode == "all":
                    video_results = video_maker.create_multiple_versions()
                    print("\n📊 Video Generation Results:")
                    for result in video_results:
                        status = "✅ Success" if result["success"] else "❌ Failed"
                        print(f"  {result['version']}: {status} - {result['file']}")
                else:
                    # Single video mode
                    resolutions = {
                        "standard": (1920, 1080),
                        "mobile": (1080, 1920),
                        "square": (1080, 1080)
                    }
                    
                    if video_mode not in resolutions:
                        video_mode = "mobile"  # Default fallback
                    
                    output_filename = f"{comic_name}_{video_mode}.mp4"
                    success = video_maker.create_video(output_filename, resolutions[video_mode])
                    
                    video_results = [{
                        "version": video_mode,
                        "file": f"videos/{output_filename}",
                        "success": success
                    }]
                    
                    status = "✅ Success" if success else "❌ Failed"
                    print(f"✅ Video generation: {status} - videos/{output_filename}")
                
            except Exception as e:
                print(f"❌ Video generation failed: {str(e)}")
                video_results = {"error": str(e)}
        else:
            print("\n⏭️ Step 4: Video Generation - Skipped (scripts only mode)")
        
        # Generate final report
        final_report = self._generate_final_report(
            comic_name, len(image_paths), base_dir, story_results, video_results, create_video
        )
        
        return {
            "success": True,
            "comic_name": comic_name,
            "images_count": len(image_paths),
            "output_dir": str(base_dir),
            "images_dir": str(images_dir),
            "analysis_file": str(analysis_file),
            "story_dir": str(story_dir),
            "story_results": story_results,
            "video_results": video_results,
            "video_created": create_video,
            "video_mode": video_mode,
            "final_report": final_report
        }
    
    def _generate_final_report(self, comic_name, image_count, base_dir, story_results, video_results, video_created):
        """Generate final processing report"""
        report_file = base_dir / f"{comic_name}_FINAL_REPORT.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"# {comic_name} - ComicMotion Processing Report\n\n")
            f.write(f"**Processing Time**: {self._get_current_time()}\n")
            f.write(f"**Total Images**: {image_count}\n")
            f.write(f"**Processing Status**: ✅ Complete\n")
            f.write(f"**Video Created**: {'✅ Yes' if video_created else '⏭️ Scripts Only'}\n\n")
            
            f.write("## 🎯 Project Overview\n\n")
            f.write("This project has completed the full AI processing pipeline from PDF comic to ")
            if video_created:
                f.write("dynamic video generation.\n\n")
            else:
                f.write("video production scripts.\n\n")
            
            f.write("## 📁 File Structure\n\n")
            f.write("```\n")
            f.write(f"{comic_name}/\n")
            f.write("├── images/                    # Extracted image files\n")
            f.write("├── story_output/              # Story analysis and scripts\n")
            f.write("│   ├── story_synopsis.txt     # 📖 Story synopsis\n")
            f.write("│   ├── key_images.txt         # 🎯 Key image identification\n")
            f.write("│   ├── video_script.txt       # 🎬 Video production script\n")
            f.write("│   ├── character_analysis.txt # 👥 Character analysis\n")
            f.write("│   ├── production_guide.txt   # 📋 Production guide\n")
            f.write("│   └── video_maker_config.json # ⚙️ Video configuration\n")
            f.write(f"├── {comic_name}_full_analysis.txt  # Complete image analysis\n")
            f.write(f"└── {comic_name}_FINAL_REPORT.md    # This report\n")
            f.write("```\n\n")
            
            if video_created and video_results:
                f.write("## 🎥 Generated Videos\n\n")
                f.write("```\n")
                f.write("videos/\n")
                if isinstance(video_results, list):
                    for result in video_results:
                        if result.get("success"):
                            f.write(f"├── {result['file'].split('/')[-1]}  # {result['version'].title()} format\n")
                f.write("```\n\n")
            
            if video_created:
                f.write("## 🎥 Video Generation Results\n\n")
                if isinstance(video_results, list):
                    for result in video_results:
                        status = "✅ Success" if result.get("success") else "❌ Failed"
                        f.write(f"- **{result['version'].title()} Format**: {status}\n")
                        if result.get("success"):
                            f.write(f"  - File: `{result['file']}`\n")
                    f.write("\n")
                elif isinstance(video_results, dict) and "error" in video_results:
                    f.write(f"❌ Video generation failed: {video_results['error']}\n\n")
            
            f.write("## 🎬 Core Files (Must Read)\n\n")
            f.write("1. **📖 Story Synopsis** (`story_synopsis.txt`)\n")
            f.write("   - Complete story outline and character introductions\n")
            f.write("   - Core themes and emotional storylines\n\n")
            
            f.write("2. **🎯 Key Images** (`key_images.txt`)\n")
            f.write("   - A-level must-use images (5-8 images)\n")
            f.write("   - B-level important images (8-12 images)\n")
            f.write("   - Usage priority guidance\n\n")
            
            f.write("3. **🎬 Video Script** (`video_script.txt`)\n")
            f.write("   - Detailed storyboard script\n")
            f.write("   - Animation effect suggestions\n")
            f.write("   - Audio design proposals\n\n")
            
            f.write("4. **⚙️ Video Configuration** (`video_maker_config.json`)\n")
            f.write("   - Ready-to-use video generation settings\n")
            f.write("   - Scene timing and effects\n")
            f.write("   - Subtitle content\n\n")
            
            f.write("5. **📋 Production Guide** (`production_guide.txt`)\n")
            f.write("   - Complete production workflow\n")
            f.write("   - Technical requirements and notes\n")
            f.write("   - Quality control checklist\n\n")
            
            f.write("## 🚀 Next Steps\n\n")
            if video_created:
                f.write("### Video Already Created! 🎉\n")
                f.write("- [ ] Review generated videos in `videos/` directory\n")
                f.write("- [ ] Test videos on target platforms\n")
                f.write("- [ ] Add custom background music if needed\n")
                f.write("- [ ] Share and distribute your videos\n\n")
                f.write("### Optional Enhancements\n")
                f.write("- [ ] Create additional video formats\n")
                f.write("- [ ] Customize subtitle styling\n")
                f.write("- [ ] Add voice narration\n")
                f.write("- [ ] Create video series from multiple comics\n\n")
            else:
                f.write("### Manual Video Production\n")
                f.write("- [ ] Review all generated documents\n")
                f.write("- [ ] Choose video production software and tools\n")
                f.write("- [ ] Prepare audio materials (BGM, sound effects)\n")
                f.write("- [ ] Start storyboard production\n")
                f.write("- [ ] Test animation effects\n")
                f.write("- [ ] Complete video production\n\n")
                f.write("### Or Use Automated Video Generation\n")
                f.write("- [ ] Run: `python auto_video_maker.py story_output/video_maker_config.json`\n")
                f.write("- [ ] Or run complete workflow with video: `python complete_workflow.py your_comic.pdf output_dir --video`\n\n")
            
            f.write("---\n")
            f.write("*Generated by ComicMotion AI*\n")
        
        return str(report_file)
    
    def _get_current_time(self):
        """Get current time string"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("🎬 ComicMotion - AI-Powered Comic to Video Platform")
        print("=" * 60)
        print("Usage: python complete_workflow.py <PDF_path> [output_dir] [options]")
        print("Example: python complete_workflow.py my_comic.pdf comic_motion_output --video mobile")
        print("\nOptions:")
        print("  --video [mode]    Create video (standard/mobile/square/all)")
        print("  --scripts-only    Generate scripts only (no video)")
        print("\nWorkflow:")
        print("📄 PDF → Images → 🔍 AI Analysis → 📚 Story Understanding → 🎬 Video Generation")
        return
    
    pdf_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "comic_motion_output"
    
    # Parse options
    create_video = True
    video_mode = "mobile"  # Default
    
    if "--scripts-only" in sys.argv:
        create_video = False
    elif "--video" in sys.argv:
        video_idx = sys.argv.index("--video")
        if video_idx + 1 < len(sys.argv) and not sys.argv[video_idx + 1].startswith("--"):
            video_mode = sys.argv[video_idx + 1]
            if video_mode not in ["standard", "mobile", "square", "all"]:
                print(f"⚠️ Invalid video mode '{video_mode}', using 'mobile'")
                video_mode = "mobile"
    
    # Check AWS credentials
    try:
        import boto3
        boto3.client('bedrock-runtime', region_name='us-west-2')
        print("✅ AWS credentials check passed")
    except Exception as e:
        print(f"❌ AWS credentials configuration issue: {str(e)}")
        print("Please ensure AWS credentials are configured (aws configure or environment variables)")
        return
    
    # Start complete workflow
    workflow = ComicMotionWorkflow()
    
    try:
        print(f"🎬 Starting ComicMotion complete processing workflow...")
        result = workflow.process_comic_to_video(pdf_path, output_dir, 
                                                video_mode=video_mode, 
                                                create_video=create_video)
        
        if result["success"]:
            print(f"\n🎉 Processing completed!")
            print(f"📖 Comic Name: {result['comic_name']}")
            print(f"📊 Image Count: {result['images_count']}")
            print(f"📁 Output Directory: {result['output_dir']}")
            print(f"📋 Final Report: {result['final_report']}")
            
            if result.get("video_created") and result.get("video_results"):
                print(f"\n🎥 Video Generation Results:")
                video_results = result["video_results"]
                if isinstance(video_results, list):
                    for video_result in video_results:
                        status = "✅ Success" if video_result.get("success") else "❌ Failed"
                        print(f"  {video_result['version'].title()}: {status} - {video_result['file']}")
                print(f"\n🎬 Videos are ready! Check the videos/ directory.")
            else:
                print(f"\n📝 Scripts generated! Now you can create videos:")
                print(f"💡 Run: python auto_video_maker.py {result['story_dir']}/video_maker_config.json")
            
            print(f"\n💡 Read the final report for complete project overview")
        else:
            print(f"\n❌ Processing failed: {result['error']}")
            print(f"Failed step: {result.get('step', 'unknown')}")
            
    except Exception as e:
        print(f"\n❌ Error occurred during processing: {str(e)}")


if __name__ == "__main__":
    main()