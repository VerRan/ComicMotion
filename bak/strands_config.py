#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Strands Agent Configuration for ComicMotion
"""

from typing import Dict, Any, List
from comic_motion_agent import StrandsComicMotionAgent

# Agent Configuration
AGENT_CONFIG = {
    "agent_id": "comic-motion-agent",
    "name": "ComicMotion Agent",
    "description": "AI-powered comic to video conversion agent using AWS Bedrock",
    "version": "1.0.0",
    "author": "ComicMotion Team",
    "tags": ["comic", "video", "ai", "conversion", "multimedia"],
    
    # Capabilities
    "capabilities": {
        "input_formats": ["PDF"],
        "output_formats": ["MP4", "Story Scripts", "Character Analysis"],
        "video_resolutions": ["1920x1080", "1080x1920", "1080x1080"],
        "ai_models": ["Claude 3.5 Sonnet"],
        "languages": ["English", "Multi-language support"]
    },
    
    # Tool definitions for Strands
    "tools": [
        {
            "name": "pdf_processor",
            "description": "Extract high-quality images from PDF comic files",
            "parameters": {
                "pdf_path": {"type": "string", "required": True, "description": "Path to PDF file"},
                "dpi": {"type": "integer", "default": 300, "description": "Image resolution"}
            },
            "returns": {
                "image_count": "integer",
                "image_paths": "array",
                "output_dir": "string"
            }
        },
        {
            "name": "image_analyzer",
            "description": "Analyze comic images using AI to understand story content",
            "parameters": {
                "images_dir": {"type": "string", "required": True, "description": "Directory containing images"}
            },
            "returns": {
                "analysis_file": "string",
                "story_elements": "object"
            }
        },
        {
            "name": "story_analyzer", 
            "description": "Generate story understanding, character analysis, and video scripts",
            "parameters": {
                "analysis_file": {"type": "string", "required": True, "description": "AI analysis results file"}
            },
            "returns": {
                "story_synopsis": "string",
                "video_config": "object",
                "character_analysis": "object"
            }
        },
        {
            "name": "video_maker",
            "description": "Create dynamic videos with effects and subtitles",
            "parameters": {
                "config_file": {"type": "string", "required": True, "description": "Video configuration file"},
                "video_mode": {"type": "string", "enum": ["standard", "mobile", "square", "all"], "default": "mobile"}
            },
            "returns": {
                "video_file": "string",
                "video_results": "array"
            }
        },
        {
            "name": "workflow_orchestrator",
            "description": "Complete end-to-end comic to video conversion",
            "parameters": {
                "pdf_path": {"type": "string", "required": True, "description": "Path to comic PDF"},
                "video_mode": {"type": "string", "enum": ["standard", "mobile", "square", "all"], "default": "mobile"},
                "output_dir": {"type": "string", "default": "comic_projects", "description": "Output directory"}
            },
            "returns": {
                "comic_name": "string",
                "video_file": "string",
                "project_dir": "string",
                "processing_stats": "object"
            }
        }
    ],
    
    # Example conversations
    "examples": [
        {
            "user": "Convert my comic.pdf to a TikTok video",
            "agent": "I'll convert your comic to a mobile video format perfect for TikTok! Let me process the PDF, analyze the story, and create a dynamic video with effects.",
            "tools_used": ["workflow_orchestrator"],
            "expected_output": "Mobile format video (1080x1920)"
        },
        {
            "user": "What's the status of my projects?",
            "agent": "Let me check your current projects and their processing status.",
            "tools_used": ["project_status"],
            "expected_output": "List of projects with completion status"
        },
        {
            "user": "Create videos in all formats from chapter1.pdf",
            "agent": "I'll create standard, mobile, and square format videos from your comic. This will take a few minutes to process.",
            "tools_used": ["workflow_orchestrator"],
            "expected_output": "Three video files in different formats"
        }
    ],
    
    # AWS Requirements
    "aws_requirements": {
        "services": ["bedrock", "bedrock-runtime"],
        "regions": ["us-west-2", "us-east-1"],
        "models": ["us.anthropic.claude-3-haiku-20240307-v1:0"],
        "permissions": [
            "bedrock:InvokeModel",
            "bedrock:ListFoundationModels"
        ]
    },
    
    # Dependencies
    "dependencies": {
        "python": ">=3.8",
        "packages": [
            "boto3>=1.34.0",
            "moviepy>=1.0.3",
            "PyMuPDF>=1.23.0",
            "Pillow>=10.0.0",
            "numpy>=1.24.0"
        ]
    }
}

# Strands Integration Functions
def create_agent_instance():
    """Create and return a ComicMotion agent instance"""
    return StrandsComicMotionAgent()

def get_agent_config():
    """Return agent configuration for Strands"""
    return AGENT_CONFIG

def validate_environment():
    """Validate that the environment is ready for the agent"""
    import boto3
    import os
    
    checks = {
        "aws_credentials": False,
        "bedrock_access": False,
        "dependencies": False
    }
    
    try:
        # Check AWS credentials
        boto3.client('sts').get_caller_identity()
        checks["aws_credentials"] = True
        
        # Check Bedrock access
        boto3.client('bedrock-runtime', region_name='us-west-2')
        checks["bedrock_access"] = True
        
        # Check dependencies
        import moviepy
        import PyMuPDF
        from PIL import Image
        checks["dependencies"] = True
        
    except Exception as e:
        print(f"Environment validation error: {e}")
    
    return checks

# Strands Agent Registration
def register_with_strands():
    """Register the agent with Strands framework"""
    agent_config = get_agent_config()
    agent_instance = create_agent_instance()
    
    return {
        "config": agent_config,
        "instance": agent_instance,
        "validation": validate_environment()
    }

if __name__ == "__main__":
    # Test registration
    registration = register_with_strands()
    
    print("🤖 ComicMotion Agent Registration")
    print("=" * 40)
    print(f"Agent: {registration['config']['name']}")
    print(f"Version: {registration['config']['version']}")
    print(f"Tools: {len(registration['config']['tools'])}")
    
    print("\n🔍 Environment Validation:")
    for check, status in registration['validation'].items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {check}")
    
    print(f"\n📋 Available Tools:")
    for tool in registration['config']['tools']:
        print(f"  • {tool['name']}: {tool['description']}")
    
    print(f"\n💡 Example Usage:")
    for example in registration['config']['examples']:
        print(f"  User: {example['user']}")
        print(f"  Agent: {example['agent']}")
        print()