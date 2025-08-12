#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Agent - AI-Powered Comic to Video Agent using AWS Strands
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

# Import our existing modules
from pdf_to_images import pdf_to_images
from image_analyzer import ComicImageAnalyzer
from story_analyzer import StoryAnalyzer
from auto_video_maker import ComicVideoMaker


@dataclass
class AgentResponse:
    """Standard agent response format"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ComicMotionAgent:
    """
    ComicMotion Agent - Orchestrates comic-to-video conversion using AI tools
    """
    
    def __init__(self, aws_region: str = 'us-west-2'):
        """Initialize the ComicMotion Agent"""
        self.aws_region = aws_region
        self.image_analyzer = ComicImageAnalyzer(region_name=aws_region)
        self.story_analyzer = StoryAnalyzer(region_name=aws_region)
        
        # Agent state
        self.current_project = None
        self.conversation_history = []
        
        # Tool registry
        self.tools = {
            "pdf_processor": self.pdf_processor_tool,
            "image_analyzer": self.image_analyzer_tool,
            "story_analyzer": self.story_analyzer_tool,
            "video_maker": self.video_maker_tool,
            "workflow_orchestrator": self.workflow_orchestrator_tool,
            "project_status": self.project_status_tool,
            "list_projects": self.list_projects_tool
        }
    
    def process_user_request(self, user_input: str, context: Dict[str, Any] = None) -> AgentResponse:
        """
        Main entry point for processing user requests
        """
        try:
            # Parse user intent
            intent = self._parse_user_intent(user_input, context)
            
            # Execute appropriate tool
            if intent["tool"] in self.tools:
                result = self.tools[intent["tool"]](intent["parameters"])
                
                # Update conversation history
                self.conversation_history.append({
                    "user_input": user_input,
                    "intent": intent,
                    "result": result
                })
                
                return result
            else:
                return AgentResponse(
                    success=False,
                    message="I don't understand that request. Try asking me to convert a comic PDF to video.",
                    error="Unknown intent"
                )
                
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Sorry, I encountered an error: {str(e)}",
                error=str(e)
            )
    
    def _parse_user_intent(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Parse user input to determine intent and extract parameters
        This would typically use NLP/LLM for better understanding
        """
        user_input_lower = user_input.lower()
        
        # Simple keyword-based intent recognition (can be enhanced with LLM)
        if any(word in user_input_lower for word in ["convert", "create video", "make video", "process"]):
            # Extract file path if mentioned
            pdf_path = self._extract_file_path(user_input)
            video_mode = self._extract_video_mode(user_input)
            
            return {
                "tool": "workflow_orchestrator",
                "parameters": {
                    "pdf_path": pdf_path,
                    "video_mode": video_mode,
                    "user_input": user_input
                }
            }
        
        elif any(word in user_input_lower for word in ["status", "progress", "how is"]):
            return {
                "tool": "project_status",
                "parameters": {}
            }
        
        elif any(word in user_input_lower for word in ["list", "show projects", "what projects"]):
            return {
                "tool": "list_projects", 
                "parameters": {}
            }
        
        elif "analyze" in user_input_lower and "image" in user_input_lower:
            return {
                "tool": "image_analyzer",
                "parameters": {"user_input": user_input}
            }
        
        else:
            # Default to workflow orchestrator for general requests
            return {
                "tool": "workflow_orchestrator",
                "parameters": {"user_input": user_input}
            }
    
    def _extract_file_path(self, user_input: str) -> Optional[str]:
        """Extract file path from user input"""
        # Simple extraction - can be enhanced
        words = user_input.split()
        for word in words:
            if word.endswith('.pdf'):
                return word
        return None
    
    def _extract_video_mode(self, user_input: str) -> str:
        """Extract video mode preference from user input"""
        user_input_lower = user_input.lower()
        
        if "mobile" in user_input_lower or "tiktok" in user_input_lower or "vertical" in user_input_lower:
            return "mobile"
        elif "standard" in user_input_lower or "youtube" in user_input_lower or "horizontal" in user_input_lower:
            return "standard"
        elif "square" in user_input_lower or "instagram" in user_input_lower:
            return "square"
        elif "all" in user_input_lower or "every format" in user_input_lower:
            return "all"
        else:
            return "mobile"  # Default
    
    # Tool Implementations
    
    def pdf_processor_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """Tool for processing PDF files"""
        try:
            pdf_path = params.get("pdf_path")
            if not pdf_path or not os.path.exists(pdf_path):
                return AgentResponse(
                    success=False,
                    message="Please provide a valid PDF file path.",
                    error="PDF file not found"
                )
            
            # Create output directory
            comic_name = Path(pdf_path).stem
            output_dir = Path("comic_projects") / comic_name / "images"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Extract images
            image_paths = pdf_to_images(pdf_path, str(output_dir), dpi=300)
            
            return AgentResponse(
                success=True,
                message=f"Successfully extracted {len(image_paths)} images from {comic_name}",
                data={
                    "comic_name": comic_name,
                    "image_count": len(image_paths),
                    "image_paths": image_paths,
                    "output_dir": str(output_dir)
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Failed to process PDF: {str(e)}",
                error=str(e)
            )
    
    def image_analyzer_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """Tool for analyzing comic images with AI"""
        try:
            images_dir = params.get("images_dir")
            if not images_dir:
                return AgentResponse(
                    success=False,
                    message="Please provide an images directory to analyze.",
                    error="Missing images directory"
                )
            
            # Perform AI analysis
            comic_name = Path(images_dir).parent.name
            analysis_file = Path(images_dir).parent / f"{comic_name}_analysis.txt"
            
            self.image_analyzer.batch_analyze_images_multi(
                images_dir, str(analysis_file), batch_size=4
            )
            
            return AgentResponse(
                success=True,
                message=f"AI analysis completed for {comic_name}",
                data={
                    "analysis_file": str(analysis_file),
                    "comic_name": comic_name
                }
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Image analysis failed: {str(e)}",
                error=str(e)
            )
    
    def story_analyzer_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """Tool for generating story understanding and video scripts"""
        try:
            analysis_file = params.get("analysis_file")
            if not analysis_file or not os.path.exists(analysis_file):
                return AgentResponse(
                    success=False,
                    message="Please provide a valid analysis file.",
                    error="Analysis file not found"
                )
            
            # Generate story scripts
            output_dir = Path(analysis_file).parent / "story_output"
            results = self.story_analyzer.analyze_full_story(analysis_file, str(output_dir))
            
            return AgentResponse(
                success=True,
                message="Story analysis and video scripts generated successfully!",
                data=results
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Story analysis failed: {str(e)}",
                error=str(e)
            )
    
    def video_maker_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """Tool for creating videos from story configuration"""
        try:
            config_file = params.get("config_file")
            video_mode = params.get("video_mode", "mobile")
            
            if not config_file or not os.path.exists(config_file):
                return AgentResponse(
                    success=False,
                    message="Please provide a valid video configuration file.",
                    error="Config file not found"
                )
            
            # Create video
            video_maker = ComicVideoMaker(config_file)
            
            if video_mode == "all":
                results = video_maker.create_multiple_versions()
                success_count = sum(1 for r in results if r["success"])
                
                return AgentResponse(
                    success=success_count > 0,
                    message=f"Created {success_count} out of {len(results)} video formats",
                    data={"video_results": results}
                )
            else:
                # Single video
                resolutions = {
                    "standard": (1920, 1080),
                    "mobile": (1080, 1920),
                    "square": (1080, 1080)
                }
                
                comic_name = Path(config_file).parent.parent.name
                output_filename = f"{comic_name}_{video_mode}.mp4"
                success = video_maker.create_video(output_filename, resolutions[video_mode])
                
                return AgentResponse(
                    success=success,
                    message=f"Video created: videos/{output_filename}" if success else "Video creation failed",
                    data={"video_file": f"videos/{output_filename}" if success else None}
                )
                
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Video creation failed: {str(e)}",
                error=str(e)
            )
    
    def workflow_orchestrator_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """Orchestrate the complete workflow"""
        try:
            pdf_path = params.get("pdf_path")
            video_mode = params.get("video_mode", "mobile")
            user_input = params.get("user_input", "")
            
            if not pdf_path:
                return AgentResponse(
                    success=False,
                    message="I need a PDF file to work with. Please provide the path to your comic PDF file.",
                    error="No PDF path provided"
                )
            
            if not os.path.exists(pdf_path):
                return AgentResponse(
                    success=False,
                    message=f"I can't find the file '{pdf_path}'. Please check the file path and try again.",
                    error="PDF file not found"
                )
            
            comic_name = Path(pdf_path).stem
            self.current_project = comic_name
            
            # Step 1: Process PDF
            pdf_result = self.pdf_processor_tool({"pdf_path": pdf_path})
            if not pdf_result.success:
                return pdf_result
            
            # Step 2: Analyze images
            analysis_result = self.image_analyzer_tool({
                "images_dir": pdf_result.data["output_dir"]
            })
            if not analysis_result.success:
                return analysis_result
            
            # Step 3: Generate story scripts
            story_result = self.story_analyzer_tool({
                "analysis_file": analysis_result.data["analysis_file"]
            })
            if not story_result.success:
                return story_result
            
            # Step 4: Create video
            video_result = self.video_maker_tool({
                "config_file": story_result.data["config_file"],
                "video_mode": video_mode
            })
            
            # Compile final response
            if video_result.success:
                return AgentResponse(
                    success=True,
                    message=f"🎉 Successfully converted '{comic_name}' to video! Your {video_mode} format video is ready in the videos/ directory.",
                    data={
                        "comic_name": comic_name,
                        "images_extracted": pdf_result.data["image_count"],
                        "video_file": video_result.data.get("video_file"),
                        "video_mode": video_mode,
                        "project_dir": str(Path("comic_projects") / comic_name)
                    }
                )
            else:
                return AgentResponse(
                    success=False,
                    message=f"I processed the comic '{comic_name}' and generated scripts, but video creation failed. You can find the story scripts in comic_projects/{comic_name}/story_output/",
                    error=video_result.error,
                    data={
                        "comic_name": comic_name,
                        "images_extracted": pdf_result.data["image_count"],
                        "scripts_generated": True
                    }
                )
                
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Sorry, I encountered an error during processing: {str(e)}",
                error=str(e)
            )
    
    def project_status_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """Get status of current or recent projects"""
        try:
            projects_dir = Path("comic_projects")
            if not projects_dir.exists():
                return AgentResponse(
                    success=True,
                    message="No projects found yet. Upload a comic PDF to get started!",
                    data={"projects": []}
                )
            
            projects = []
            for project_dir in projects_dir.iterdir():
                if project_dir.is_dir():
                    project_info = self._get_project_info(project_dir)
                    projects.append(project_info)
            
            if not projects:
                return AgentResponse(
                    success=True,
                    message="No projects found yet. Upload a comic PDF to get started!",
                    data={"projects": []}
                )
            
            # Format response
            status_msg = f"Found {len(projects)} project(s):\n"
            for project in projects:
                status_msg += f"• {project['name']}: {project['status']}\n"
            
            return AgentResponse(
                success=True,
                message=status_msg.strip(),
                data={"projects": projects}
            )
            
        except Exception as e:
            return AgentResponse(
                success=False,
                message=f"Error checking project status: {str(e)}",
                error=str(e)
            )
    
    def list_projects_tool(self, params: Dict[str, Any]) -> AgentResponse:
        """List all available projects"""
        return self.project_status_tool(params)
    
    def _get_project_info(self, project_dir: Path) -> Dict[str, Any]:
        """Get information about a project"""
        project_name = project_dir.name
        
        # Check what's been completed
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


# Strands Agent Integration Interface
class StrandsComicMotionAgent:
    """
    Strands-compatible interface for ComicMotion Agent
    """
    
    def __init__(self):
        self.agent = ComicMotionAgent()
        self.name = "ComicMotion Agent"
        self.description = "AI-powered comic to video conversion agent"
        self.version = "1.0.0"
    
    async def handle_message(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle incoming messages from Strands framework"""
        response = self.agent.process_user_request(message, context)
        
        return {
            "success": response.success,
            "message": response.message,
            "data": response.data,
            "error": response.error,
            "agent_name": self.name,
            "agent_version": self.version
        }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for Strands framework"""
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "tools": list(self.agent.tools.keys()),
            "supported_formats": ["PDF"],
            "output_formats": ["MP4 Video", "Story Scripts", "Character Analysis"],
            "video_modes": ["mobile", "standard", "square", "all"]
        }


if __name__ == "__main__":
    # Test the agent
    agent = ComicMotionAgent()
    
    # Example interactions
    test_requests = [
        "Convert my_comic.pdf to a mobile video",
        "What's the status of my projects?",
        "Create a video from chapter1.pdf in all formats"
    ]
    
    for request in test_requests:
        print(f"\n🤖 User: {request}")
        response = agent.process_user_request(request)
        print(f"🎬 Agent: {response.message}")
        if response.data:
            print(f"📊 Data: {response.data}")