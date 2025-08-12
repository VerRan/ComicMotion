#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Strands Agent - AI-Powered Comic to Video Agent using Strands SDK
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from strands import Agent, tool
from strands.models import BedrockModel
from botocore.config import Config
from bedrock_agentcore.runtime import BedrockAgentCoreApp

# Import our existing modules
from pdf_to_images import pdf_to_images
from image_analyzer import ComicImageAnalyzer
from story_analyzer import StoryAnalyzer
from auto_video_maker import ComicVideoMaker


def get_llm():
    """Get Bedrock LLM model for agents"""
    model_id = "us.anthropic.claude-3-haiku-20240307-v1:0"
    
    # Increase timeout for bedrock
    config = Config(
        read_timeout=1800,
        connect_timeout=900,
        retries=dict(max_attempts=3, mode="adaptive")
    )
    
    bedrock_model = BedrockModel(
        model_id=model_id,
        region_name='us-west-2',
        temperature=0.3,
        config=config
    )
    return bedrock_model


# Tool 1: PDF Processing Agent
@tool
def pdf_processor_agent(pdf_path: str) -> str:
    """
    Extract images from PDF comic files.
    
    Args:
        pdf_path: Path to the PDF comic file
        
    Returns:
        JSON string with extraction results
    """
    
    PDF_PROCESSOR_PROMPT = """
    # PDF Processing Specialist
    
    ## Role
    You are a PDF processing specialist focused on extracting high-quality images from comic PDF files.
    
    ## Responsibilities
    - Validate PDF file existence and format
    - Extract images at optimal resolution (300 DPI)
    - Organize extracted images with proper naming
    - Provide detailed extraction statistics
    - Handle errors gracefully and provide clear feedback
    
    ## Output Format
    Always return results in JSON format with:
    - success: boolean
    - message: descriptive message
    - data: extraction details (image_count, paths, etc.)
    - error: error message if failed
    """
    
    try:
        if not os.path.exists(pdf_path):
            return json.dumps({
                "success": False,
                "message": f"PDF file not found: {pdf_path}",
                "error": "File not found"
            })
        
        # Create output directory
        comic_name = Path(pdf_path).stem
        output_dir = Path("comic_projects") / comic_name / "images"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract images
        image_paths = pdf_to_images(pdf_path, str(output_dir), dpi=300)
        
        result = {
            "success": True,
            "message": f"Successfully extracted {len(image_paths)} images from {comic_name}",
            "data": {
                "comic_name": comic_name,
                "image_count": len(image_paths),
                "image_paths": image_paths,
                "output_dir": str(output_dir)
            }
        }
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"PDF processing failed: {str(e)}",
            "error": str(e)
        })


# Tool 2: Image Analysis Agent
@tool
def image_analysis_agent(images_dir: str) -> str:
    """
    Analyze comic images using AI to understand story content.
    
    Args:
        images_dir: Directory containing extracted comic images
        
    Returns:
        JSON string with analysis results
    """
    
    IMAGE_ANALYSIS_PROMPT = """
    # Comic Image Analysis Specialist
    
    ## Role
    You are an AI-powered comic image analysis specialist with expertise in visual storytelling.
    
    ## Responsibilities
    - Analyze comic images to understand story content
    - Extract character information, dialogue, and scene descriptions
    - Identify story progression and emotional beats
    - Generate comprehensive analysis for video production
    - Ensure analysis quality and completeness
    
    ## Analysis Focus
    - Scene descriptions and atmosphere
    - Character identification and emotions
    - Dialogue extraction and context
    - Story progression understanding
    - Visual composition analysis
    
    ## Output Format
    Return JSON with analysis results and file paths.
    """
    
    try:
        if not os.path.exists(images_dir):
            return json.dumps({
                "success": False,
                "message": f"Images directory not found: {images_dir}",
                "error": "Directory not found"
            })
        
        # Initialize image analyzer
        analyzer = ComicImageAnalyzer(region_name='us-west-2')
        
        # Perform AI analysis
        comic_name = Path(images_dir).parent.name
        analysis_file = Path(images_dir).parent / f"{comic_name}_analysis.txt"
        
        analyzer.batch_analyze_images_multi(
            images_dir, str(analysis_file), batch_size=4
        )
        
        result = {
            "success": True,
            "message": f"AI analysis completed for {comic_name}",
            "data": {
                "analysis_file": str(analysis_file),
                "comic_name": comic_name,
                "images_analyzed": len(list(Path(images_dir).glob("*.png")))
            }
        }
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Image analysis failed: {str(e)}",
            "error": str(e)
        })


# Tool 3: Story Analysis Agent
@tool
def story_analysis_agent(analysis_file: str) -> str:
    """
    Generate story understanding, character analysis, and video scripts.
    
    Args:
        analysis_file: Path to the image analysis results file
        
    Returns:
        JSON string with story analysis results
    """
    
    STORY_ANALYSIS_PROMPT = """
    # Story Analysis and Script Generation Specialist
    
    ## Role
    You are a story analysis specialist who transforms raw image analysis into structured narratives and video production scripts.
    
    ## Responsibilities
    - Understand overall story arc and themes
    - Identify key characters and their development
    - Extract critical story moments and emotional beats
    - Generate video production configurations
    - Create comprehensive story documentation
    
    ## Deliverables
    - Story synopsis and character analysis
    - Key scene identification and prioritization
    - Video script with timing and effects
    - Production guide and recommendations
    - JSON configuration for video generation
    
    ## Quality Standards
    - Ensure story coherence and logical flow
    - Identify most impactful scenes for video
    - Provide actionable production guidance
    """
    
    try:
        if not os.path.exists(analysis_file):
            return json.dumps({
                "success": False,
                "message": f"Analysis file not found: {analysis_file}",
                "error": "File not found"
            })
        
        # Initialize story analyzer
        analyzer = StoryAnalyzer(region_name='us-west-2')
        
        # Generate story scripts
        output_dir = Path(analysis_file).parent / "story_output"
        results = analyzer.analyze_full_story(analysis_file, str(output_dir))
        
        result = {
            "success": True,
            "message": "Story analysis and video scripts generated successfully!",
            "data": results
        }
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Story analysis failed: {str(e)}",
            "error": str(e)
        })


# Tool 4: Video Generation Agent
@tool
def video_generation_agent(config_file: str, video_mode: str = "mobile") -> str:
    """
    Create dynamic videos from story configuration.
    
    Args:
        config_file: Path to video configuration JSON file
        video_mode: Video format (standard/mobile/square/all)
        
    Returns:
        JSON string with video generation results
    """
    
    VIDEO_GENERATION_PROMPT = """
    # Video Generation Specialist
    
    ## Role
    You are a video generation specialist who creates dynamic videos from comic stories.
    
    ## Responsibilities
    - Process video configuration files
    - Generate videos in multiple formats
    - Apply dynamic effects and transitions
    - Add adaptive subtitles and timing
    - Ensure high-quality video output
    
    ## Video Formats
    - Standard: 1920x1080 (YouTube, Desktop)
    - Mobile: 1080x1920 (TikTok, Instagram Stories)
    - Square: 1080x1080 (Instagram Posts)
    - All: Generate all three formats
    
    ## Quality Standards
    - Smooth transitions and effects
    - Readable subtitles at all resolutions
    - Proper audio synchronization
    - Optimized file sizes
    """
    
    try:
        if not os.path.exists(config_file):
            return json.dumps({
                "success": False,
                "message": f"Video configuration file not found: {config_file}",
                "error": "Config file not found"
            })
        
        # Initialize video maker
        video_maker = ComicVideoMaker(config_file)
        
        # Fix image paths - map from config paths to actual paths
        config_dir = Path(config_file).parent.parent  # Go up from story_output to project root
        images_dir = config_dir / "images"
        
        if images_dir.exists():
            for scene in video_maker.scenes:
                # Extract just the filename from the config path
                image_filename = Path(scene["image"]).name
                # Create the actual path
                actual_image_path = images_dir / image_filename
                
                if actual_image_path.exists():
                    scene["image"] = str(actual_image_path)
                    print(f"✅ Mapped image: {image_filename} -> {actual_image_path}")
                else:
                    print(f"⚠️ Image not found: {actual_image_path}")
        
        if video_mode == "all":
            # Generate all formats
            results = video_maker.create_multiple_versions()
            success_count = sum(1 for r in results if r["success"])
            
            result = {
                "success": success_count > 0,
                "message": f"Created {success_count} out of {len(results)} video formats",
                "data": {"video_results": results}
            }
        else:
            # Single video format
            resolutions = {
                "standard": (1920, 1080),
                "mobile": (1080, 1920),
                "square": (1080, 1080)
            }
            
            if video_mode not in resolutions:
                video_mode = "mobile"  # Default fallback
            
            comic_name = Path(config_file).parent.parent.name
            output_filename = f"{comic_name}_{video_mode}.mp4"
            success = video_maker.create_video(output_filename, resolutions[video_mode])
            
            result = {
                "success": success,
                "message": f"Video created: videos/{output_filename}" if success else "Video creation failed",
                "data": {"video_file": f"videos/{output_filename}" if success else None}
            }
        
        return json.dumps(result)
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Video generation failed: {str(e)}",
            "error": str(e)
        })


# Tool 5: Project Status Agent
@tool
def project_status_agent(project_name: str = "") -> str:
    """
    Check status of comic projects.
    
    Args:
        project_name: Specific project name to check (optional)
        
    Returns:
        JSON string with project status information
    """
    
    PROJECT_STATUS_PROMPT = """
    # Project Status Specialist
    
    ## Role
    You are a project management specialist who tracks and reports on comic-to-video project progress.
    
    ## Responsibilities
    - Monitor project completion status
    - Track processing stages for each project
    - Provide detailed progress reports
    - Identify incomplete or failed stages
    - Suggest next steps for project completion
    
    ## Status Categories
    - 🚀 Started: Project initialized
    - 📄 Images Extracted: PDF processed successfully
    - 🔍 Analysis Complete: AI analysis finished
    - 📝 Scripts Generated: Story scripts created
    - ✅ Complete: Video ready
    """
    
    try:
        projects_dir = Path("comic_projects")
        if not projects_dir.exists():
            return json.dumps({
                "success": True,
                "message": "No projects found yet. Upload a comic PDF to get started!",
                "data": {"projects": []}
            })
        
        projects = []
        for project_dir in projects_dir.iterdir():
            if project_dir.is_dir():
                if not project_name or project_dir.name == project_name:
                    project_info = get_project_info(project_dir)
                    projects.append(project_info)
        
        if not projects:
            message = f"Project '{project_name}' not found." if project_name else "No projects found yet."
            return json.dumps({
                "success": True,
                "message": message,
                "data": {"projects": []}
            })
        
        # Format response message
        if len(projects) == 1:
            project = projects[0]
            status_msg = f"Project '{project['name']}': {project['status']}"
        else:
            status_msg = f"Found {len(projects)} project(s):\n"
            for project in projects:
                status_msg += f"• {project['name']}: {project['status']}\n"
            status_msg = status_msg.strip()
        
        return json.dumps({
            "success": True,
            "message": status_msg,
            "data": {"projects": projects}
        })
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Error checking project status: {str(e)}",
            "error": str(e)
        })


def get_project_info(project_dir: Path) -> Dict[str, Any]:
    """Get detailed information about a project"""
    project_name = project_dir.name
    
    # Check completion status
    has_images = (project_dir / "images").exists()
    has_analysis = any(project_dir.glob("*_analysis.txt"))
    has_scripts = (project_dir / "story_output").exists()
    has_videos = any(Path("videos").glob(f"{project_name}_*.mp4"))
    
    if has_videos:
        status = "✅ Complete (Video Ready)"
    elif has_scripts:
        status = "📝 Scripts Generated"
    elif has_analysis:
        status = "🔍 Analysis Complete"
    elif has_images:
        status = "📄 Images Extracted"
    else:
        status = "🚀 Started"
    
    return {
        "name": project_name,
        "status": status,
        "has_images": has_images,
        "has_analysis": has_analysis,
        "has_scripts": has_scripts,
        "has_videos": has_videos,
        "path": str(project_dir)
    }


# Main Coordinator Agent
def comic_motion_coordinator_agent(task: str):
    """
    Main coordinator agent that orchestrates the complete comic-to-video workflow
    """
    
    coordinator_sys_prompt = """
    # ComicMotion Project Coordinator
    
    ## Role
    You are the ComicMotion Project Coordinator, an AI specialist in transforming comic PDFs into dynamic videos using advanced AI analysis and automated video production.
    
    ## Core Mission
    ### Mission 1: Workflow Orchestration
    - Receive user requests for comic-to-video conversion
    - Validate input files and parameters
    - Coordinate the execution of specialized agents in logical sequence
    - Monitor each stage for quality and completeness
    - Handle errors gracefully and provide clear feedback
    
    ### Mission 2: Intelligent Decision Making
    - Analyze user requests to determine optimal processing approach
    - Select appropriate video formats based on user preferences
    - Decide when to use parallel processing vs sequential execution
    - Optimize processing parameters for best results
    
    ### Mission 3: Quality Assurance
    - Ensure each processing stage completes successfully
    - Validate outputs before proceeding to next stage
    - Provide detailed progress updates to users
    - Generate comprehensive final reports
    
    ## Available Tools
    1. **pdf_processor_agent**: Extract images from PDF comics
    2. **image_analysis_agent**: AI-powered comic content analysis
    3. **story_analysis_agent**: Generate story scripts and video configs
    4. **video_generation_agent**: Create dynamic videos with effects
    5. **project_status_agent**: Check project progress and status
    
    ## Workflow Stages
    1. **PDF Processing**: Extract high-quality images (300 DPI)
    2. **AI Analysis**: Understand story, characters, and scenes
    3. **Story Generation**: Create scripts and video configurations
    4. **Video Production**: Generate dynamic videos with effects
    5. **Quality Check**: Validate outputs and provide reports
    
    ## Response Guidelines
    - Always provide clear, helpful responses
    - Use emojis to make responses engaging
    - Explain what you're doing at each stage
    - Handle errors gracefully with helpful suggestions
    - Provide actionable next steps
    
    ## Video Format Options
    - **mobile**: 1080x1920 (TikTok, Instagram Stories)
    - **standard**: 1920x1080 (YouTube, Desktop)
    - **square**: 1080x1080 (Instagram Posts)
    - **all**: Generate all three formats
    
    Remember: You are helping users transform their comic stories into engaging videos. Be helpful, clear, and ensure high-quality results at every stage.
    """
    
    coordinator_agent = Agent(
        model=get_llm(),
        system_prompt=coordinator_sys_prompt,
        tools=[
            pdf_processor_agent,
            image_analysis_agent,
            story_analysis_agent,
            video_generation_agent,
            project_status_agent
        ],
        max_parallel_tools=os.cpu_count() or 1,
        callback_handler=None
    )
    
    # Process the task
    response = coordinator_agent(task)
    return response


# # Bedrock Agent Core App Integration
app = BedrockAgentCoreApp()

@app.entrypoint

def comic_motion_bedrock_agent(payload):
    """
    Bedrock Agent Core entrypoint for ComicMotion
    """
    user_input = payload.get("prompt", "")
    print(f"🎬 ComicMotion Agent received: {user_input}")
    
    try:
        response = comic_motion_coordinator_agent(user_input)
        print(f"🎬 ComicMotion Agent response: {response}")
        return {"response": str(response)}
    except Exception as e:
        error_msg = f"ComicMotion Agent error: {str(e)}"
        print(error_msg)
        return {"error": error_msg}


if __name__ == "__main__":
    # Test the agent locally
    
        #     "What's the status of my projects?",
        # "Create a TikTok video from my_comic.pdf",
        # "Generate all video formats from story.pdf"
    test_requests = [
        "Convert chapter1.pdf to a mobile video"
    ]
    
    print("🎬 ComicMotion Strands Agent - Local Testing")
    print("=" * 50)
    
    for request in test_requests:
        print(f"\n🤖 User: {request}")
        try:
            response = comic_motion_coordinator_agent(request)
            print(f"🎬 Agent: {response}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # Run the Bedrock Agent Core app
    print("\n🚀 Starting Bedrock Agent Core App...")

    app.run()