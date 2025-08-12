#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Resume Agent - Support for resuming interrupted workflows
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from strands import Agent, tool
from strands.models import BedrockModel
from botocore.config import Config

# Import our existing modules
from pdf_to_images import pdf_to_images
from image_analyzer import ComicImageAnalyzer
from story_analyzer import StoryAnalyzer
from auto_video_maker import ComicVideoMaker


class WorkflowState:
    """Track workflow state and progress"""
    
    def __init__(self, project_name: str):
        self.project_name = project_name
        self.project_dir = Path("comic_projects") / project_name
        self.state_file = self.project_dir / "workflow_state.json"
        self.state = self.load_state()
    
    def load_state(self) -> Dict[str, Any]:
        """Load workflow state from file"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️ Error loading state: {e}")
        
        # Default state
        return {
            "project_name": self.project_name,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "stages": {
                "pdf_processing": {"status": "pending", "completed_at": None, "data": None},
                "image_analysis": {"status": "pending", "completed_at": None, "data": None},
                "story_analysis": {"status": "pending", "completed_at": None, "data": None},
                "video_generation": {"status": "pending", "completed_at": None, "data": None}
            },
            "current_stage": "pdf_processing",
            "total_stages": 4,
            "errors": []
        }
    
    def save_state(self):
        """Save current state to file"""
        self.project_dir.mkdir(parents=True, exist_ok=True)
        self.state["last_updated"] = datetime.now().isoformat()
        
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def mark_stage_completed(self, stage: str, data: Any = None):
        """Mark a stage as completed"""
        if stage in self.state["stages"]:
            self.state["stages"][stage]["status"] = "completed"
            self.state["stages"][stage]["completed_at"] = datetime.now().isoformat()
            self.state["stages"][stage]["data"] = data
            self.save_state()
    
    def mark_stage_failed(self, stage: str, error: str):
        """Mark a stage as failed"""
        if stage in self.state["stages"]:
            self.state["stages"][stage]["status"] = "failed"
            self.state["stages"][stage]["completed_at"] = datetime.now().isoformat()
            self.state["errors"].append({
                "stage": stage,
                "error": error,
                "timestamp": datetime.now().isoformat()
            })
            self.save_state()
    
    def get_next_stage(self) -> Optional[str]:
        """Get the next stage to execute"""
        stage_order = ["pdf_processing", "image_analysis", "story_analysis", "video_generation"]
        
        for stage in stage_order:
            if self.state["stages"][stage]["status"] == "pending":
                return stage
        
        return None  # All stages completed
    
    def is_stage_completed(self, stage: str) -> bool:
        """Check if a stage is completed"""
        return self.state["stages"].get(stage, {}).get("status") == "completed"
    
    def get_stage_data(self, stage: str) -> Any:
        """Get data from a completed stage"""
        return self.state["stages"].get(stage, {}).get("data")
    
    def get_progress(self) -> Dict[str, Any]:
        """Get current progress"""
        completed = sum(1 for stage in self.state["stages"].values() if stage["status"] == "completed")
        failed = sum(1 for stage in self.state["stages"].values() if stage["status"] == "failed")
        
        return {
            "completed_stages": completed,
            "total_stages": self.state["total_stages"],
            "progress_percent": (completed / self.state["total_stages"]) * 100,
            "failed_stages": failed,
            "current_stage": self.get_next_stage(),
            "can_resume": completed > 0 or failed > 0
        }


def get_llm():
    """Get Bedrock LLM model for agents"""
    model_id = "us.anthropic.claude-3-haiku-20240307-v1:0"
    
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


@tool
def resume_workflow_agent(project_name: str, video_mode: str = "mobile") -> str:
    """
    Resume an interrupted workflow from where it left off.
    
    Args:
        project_name: Name of the project to resume
        video_mode: Video format (standard/mobile/square/all)
        
    Returns:
        JSON string with resume results
    """
    
    try:
        # Initialize workflow state
        workflow = WorkflowState(project_name)
        progress = workflow.get_progress()
        
        print(f"🔄 Resuming workflow for project: {project_name}")
        print(f"📊 Progress: {progress['completed_stages']}/{progress['total_stages']} stages completed ({progress['progress_percent']:.1f}%)")
        
        if progress['completed_stages'] == progress['total_stages']:
            return json.dumps({
                "success": True,
                "message": f"Project '{project_name}' is already complete! All stages finished.",
                "data": {
                    "project_name": project_name,
                    "status": "completed",
                    "progress": progress
                }
            })
        
        # Execute remaining stages
        results = {}
        current_stage = workflow.get_next_stage()
        
        while current_stage:
            print(f"\n🚀 Executing stage: {current_stage}")
            
            try:
                if current_stage == "pdf_processing":
                    result = execute_pdf_processing(workflow, project_name)
                elif current_stage == "image_analysis":
                    result = execute_image_analysis(workflow, project_name)
                elif current_stage == "story_analysis":
                    result = execute_story_analysis(workflow, project_name)
                elif current_stage == "video_generation":
                    result = execute_video_generation(workflow, project_name, video_mode)
                else:
                    raise ValueError(f"Unknown stage: {current_stage}")
                
                if result["success"]:
                    workflow.mark_stage_completed(current_stage, result["data"])
                    results[current_stage] = result
                    print(f"✅ Stage '{current_stage}' completed successfully")
                else:
                    workflow.mark_stage_failed(current_stage, result["error"])
                    print(f"❌ Stage '{current_stage}' failed: {result['error']}")
                    break
                
            except Exception as e:
                error_msg = str(e)
                workflow.mark_stage_failed(current_stage, error_msg)
                print(f"❌ Stage '{current_stage}' failed with exception: {error_msg}")
                break
            
            current_stage = workflow.get_next_stage()
        
        # Final status
        final_progress = workflow.get_progress()
        
        if final_progress['completed_stages'] == final_progress['total_stages']:
            return json.dumps({
                "success": True,
                "message": f"🎉 Project '{project_name}' completed successfully! All stages finished.",
                "data": {
                    "project_name": project_name,
                    "status": "completed",
                    "progress": final_progress,
                    "results": results
                }
            })
        else:
            return json.dumps({
                "success": False,
                "message": f"Project '{project_name}' partially completed. {final_progress['failed_stages']} stage(s) failed.",
                "data": {
                    "project_name": project_name,
                    "status": "partial",
                    "progress": final_progress,
                    "results": results
                }
            })
            
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Resume workflow failed: {str(e)}",
            "error": str(e)
        })


def execute_pdf_processing(workflow: WorkflowState, project_name: str) -> Dict[str, Any]:
    """Execute PDF processing stage"""
    
    # Look for PDF file
    pdf_files = list(Path(".").glob(f"{project_name}.pdf"))
    if not pdf_files:
        pdf_files = list(Path(".").glob("*.pdf"))
    
    if not pdf_files:
        return {
            "success": False,
            "error": f"No PDF file found for project '{project_name}'"
        }
    
    pdf_path = str(pdf_files[0])
    
    try:
        # Create output directory
        output_dir = workflow.project_dir / "images"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Extract images
        image_paths = pdf_to_images(pdf_path, str(output_dir), dpi=300)
        
        return {
            "success": True,
            "message": f"Successfully extracted {len(image_paths)} images",
            "data": {
                "pdf_path": pdf_path,
                "image_count": len(image_paths),
                "image_paths": image_paths,
                "output_dir": str(output_dir)
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"PDF processing failed: {str(e)}"
        }


def execute_image_analysis(workflow: WorkflowState, project_name: str) -> Dict[str, Any]:
    """Execute image analysis stage"""
    
    try:
        images_dir = workflow.project_dir / "images"
        if not images_dir.exists():
            return {
                "success": False,
                "error": f"Images directory not found: {images_dir}"
            }
        
        # Initialize image analyzer
        analyzer = ComicImageAnalyzer(region_name='us-west-2')
        
        # Perform AI analysis
        analysis_file = workflow.project_dir / f"{project_name}_analysis.txt"
        
        analyzer.batch_analyze_images_multi(
            str(images_dir), str(analysis_file), batch_size=4
        )
        
        return {
            "success": True,
            "message": f"AI analysis completed for {project_name}",
            "data": {
                "analysis_file": str(analysis_file),
                "images_dir": str(images_dir)
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Image analysis failed: {str(e)}"
        }


def execute_story_analysis(workflow: WorkflowState, project_name: str) -> Dict[str, Any]:
    """Execute story analysis stage"""
    
    try:
        analysis_file = workflow.project_dir / f"{project_name}_analysis.txt"
        if not analysis_file.exists():
            return {
                "success": False,
                "error": f"Analysis file not found: {analysis_file}"
            }
        
        # Initialize story analyzer
        analyzer = StoryAnalyzer(region_name='us-west-2')
        
        # Generate story scripts
        output_dir = workflow.project_dir / "story_output"
        results = analyzer.analyze_full_story(str(analysis_file), str(output_dir))
        
        return {
            "success": True,
            "message": "Story analysis and video scripts generated successfully!",
            "data": results
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Story analysis failed: {str(e)}"
        }


def execute_video_generation(workflow: WorkflowState, project_name: str, video_mode: str) -> Dict[str, Any]:
    """Execute video generation stage"""
    
    try:
        config_file = workflow.project_dir / "story_output" / "video_maker_config.json"
        if not config_file.exists():
            return {
                "success": False,
                "error": f"Video configuration file not found: {config_file}"
            }
        
        # Fix image paths first
        fix_image_paths_in_config(str(config_file), workflow.project_dir)
        
        # Initialize video maker
        video_maker = ComicVideoMaker(str(config_file))
        
        if video_mode == "all":
            # Generate all formats
            results = video_maker.create_multiple_versions()
            success_count = sum(1 for r in results if r["success"])
            
            return {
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
            
            output_filename = f"{project_name}_{video_mode}.mp4"
            success = video_maker.create_video(output_filename, resolutions[video_mode])
            
            return {
                "success": success,
                "message": f"Video created: videos/{output_filename}" if success else "Video creation failed",
                "data": {"video_file": f"videos/{output_filename}" if success else None}
            }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Video generation failed: {str(e)}"
        }


def fix_image_paths_in_config(config_file: str, project_dir: Path):
    """Fix image paths in video configuration"""
    
    images_dir = project_dir / "images"
    if not images_dir.exists():
        return
    
    try:
        with open(config_file, 'r') as f:
            config_data = json.load(f)
        
        # Get available images
        available_images = {}
        for img_file in images_dir.glob("*.png"):
            available_images[img_file.name] = str(img_file)
        for img_file in images_dir.glob("*.jpg"):
            available_images[img_file.name] = str(img_file)
        
        # Fix paths
        fixes_made = 0
        for scene in config_data:
            original_path = scene.get("image", "")
            filename = Path(original_path).name
            
            if filename in available_images:
                new_path = available_images[filename]
                if scene["image"] != new_path:
                    scene["image"] = new_path
                    fixes_made += 1
        
        if fixes_made > 0:
            # Backup and save
            backup_file = Path(config_file).with_suffix('.json.backup')
            with open(backup_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            with open(config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            print(f"🔧 Fixed {fixes_made} image paths in config")
        
    except Exception as e:
        print(f"⚠️ Error fixing image paths: {e}")


@tool
def check_project_status_agent(project_name: str = "") -> str:
    """
    Check detailed status of a project including workflow progress.
    
    Args:
        project_name: Specific project name to check
        
    Returns:
        JSON string with detailed project status
    """
    
    try:
        if not project_name:
            # List all projects
            projects_dir = Path("comic_projects")
            if not projects_dir.exists():
                return json.dumps({
                    "success": True,
                    "message": "No projects found yet.",
                    "data": {"projects": []}
                })
            
            projects = []
            for project_dir in projects_dir.iterdir():
                if project_dir.is_dir():
                    workflow = WorkflowState(project_dir.name)
                    progress = workflow.get_progress()
                    projects.append({
                        "name": project_dir.name,
                        "progress": progress,
                        "can_resume": progress["can_resume"]
                    })
            
            return json.dumps({
                "success": True,
                "message": f"Found {len(projects)} project(s)",
                "data": {"projects": projects}
            })
        
        else:
            # Check specific project
            workflow = WorkflowState(project_name)
            progress = workflow.get_progress()
            
            # Get detailed stage info
            stage_details = []
            for stage_name, stage_info in workflow.state["stages"].items():
                stage_details.append({
                    "name": stage_name,
                    "status": stage_info["status"],
                    "completed_at": stage_info.get("completed_at"),
                    "has_data": stage_info.get("data") is not None
                })
            
            return json.dumps({
                "success": True,
                "message": f"Project '{project_name}' status retrieved",
                "data": {
                    "project_name": project_name,
                    "progress": progress,
                    "stages": stage_details,
                    "errors": workflow.state.get("errors", []),
                    "can_resume": progress["can_resume"],
                    "next_stage": progress["current_stage"]
                }
            })
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "message": f"Error checking project status: {str(e)}",
            "error": str(e)
        })


# Main Resume Coordinator Agent
def comic_motion_resume_coordinator_agent(task: str):
    """
    Resume-capable coordinator agent
    """
    
    coordinator_sys_prompt = """
    # ComicMotion Resume Coordinator
    
    ## Role
    You are the ComicMotion Resume Coordinator, specialized in managing interrupted workflows and resuming from breakpoints.
    
    ## Core Capabilities
    - Resume interrupted comic-to-video workflows
    - Track progress across multiple stages
    - Handle failures gracefully with recovery options
    - Provide detailed status reports
    - Skip completed stages automatically
    
    ## Available Tools
    1. **resume_workflow_agent**: Resume an interrupted workflow
    2. **check_project_status_agent**: Check detailed project status and progress
    
    ## Resume Logic
    - Automatically detect completed stages
    - Skip successful stages and resume from failures
    - Provide clear progress updates
    - Handle path fixing and error recovery
    
    ## Response Guidelines
    - Always check project status first
    - Explain what stages will be skipped/resumed
    - Provide clear progress updates
    - Handle errors with helpful suggestions
    """
    
    coordinator_agent = Agent(
        model=get_llm(),
        system_prompt=coordinator_sys_prompt,
        tools=[
            resume_workflow_agent,
            check_project_status_agent
        ],
        max_parallel_tools=1,  # Sequential execution for workflow stages
        callback_handler=None
    )
    
    response = coordinator_agent(task)
    return response


if __name__ == "__main__":
    # Test resume functionality
    test_requests = [
        "Resume the chapter1 project and create a mobile video",
        "Check the status of chapter1 project",
        "What projects can I resume?",
        "Resume chapter1 with all video formats"
    ]
    
    print("🔄 ComicMotion Resume Agent - Testing")
    print("=" * 50)
    
    for request in test_requests:
        print(f"\n🤖 User: {request}")
        try:
            response = comic_motion_resume_coordinator_agent(request)
            print(f"🎬 Agent: {response}")
        except Exception as e:
            print(f"❌ Error: {e}")