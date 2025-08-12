#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Agent Configuration for Strands SDK
"""

from typing import Dict, Any, List

# Agent Configuration
COMIC_MOTION_AGENT_CONFIG = {
    "agent_id": "comic-motion-agent",
    "name": "ComicMotion Agent",
    "description": "AI-powered comic to video conversion agent using AWS Bedrock and Strands SDK",
    "version": "1.0.0",
    "author": "ComicMotion Team",
    "tags": ["comic", "video", "ai", "conversion", "multimedia", "storytelling"],
    
    # Core capabilities
    "capabilities": {
        "input_formats": ["PDF"],
        "output_formats": ["MP4", "Story Scripts", "Character Analysis", "Production Guides"],
        "video_resolutions": ["1920x1080", "1080x1920", "1080x1080"],
        "ai_models": ["Claude 3.5 Sonnet", "Claude 3 Haiku"],
        "languages": ["English", "Multi-language support"],
        "max_pages": 100,
        "supported_effects": ["dream_fade", "shake_zoom", "urgent_flash", "transform_rotate", "climax_zoom"]
    },
    
    # Tool definitions for Strands
    "tools": [
        {
            "name": "pdf_processor_agent",
            "description": "Extract high-quality images from PDF comic files",
            "category": "preprocessing",
            "parameters": {
                "pdf_path": {
                    "type": "string", 
                    "required": True, 
                    "description": "Path to PDF comic file"
                }
            },
            "returns": {
                "success": "boolean",
                "message": "string",
                "data": {
                    "comic_name": "string",
                    "image_count": "integer",
                    "image_paths": "array",
                    "output_dir": "string"
                }
            },
            "estimated_time": "30-60 seconds",
            "dependencies": ["PyMuPDF", "Pillow"]
        },
        {
            "name": "image_analysis_agent",
            "description": "Analyze comic images using AI to understand story content",
            "category": "ai_analysis",
            "parameters": {
                "images_dir": {
                    "type": "string", 
                    "required": True, 
                    "description": "Directory containing extracted comic images"
                }
            },
            "returns": {
                "success": "boolean",
                "message": "string", 
                "data": {
                    "analysis_file": "string",
                    "comic_name": "string",
                    "images_analyzed": "integer"
                }
            },
            "estimated_time": "2-5 minutes",
            "dependencies": ["boto3", "AWS Bedrock"]
        },
        {
            "name": "story_analysis_agent",
            "description": "Generate story understanding, character analysis, and video scripts",
            "category": "story_processing",
            "parameters": {
                "analysis_file": {
                    "type": "string", 
                    "required": True, 
                    "description": "Path to image analysis results file"
                }
            },
            "returns": {
                "success": "boolean",
                "message": "string",
                "data": {
                    "story_synopsis": "string",
                    "video_config": "object",
                    "character_analysis": "object"
                }
            },
            "estimated_time": "1-2 minutes",
            "dependencies": ["boto3", "AWS Bedrock"]
        },
        {
            "name": "video_generation_agent",
            "description": "Create dynamic videos with effects and subtitles",
            "category": "video_production",
            "parameters": {
                "config_file": {
                    "type": "string", 
                    "required": True, 
                    "description": "Path to video configuration JSON file"
                },
                "video_mode": {
                    "type": "string", 
                    "enum": ["standard", "mobile", "square", "all"], 
                    "default": "mobile",
                    "description": "Video format to generate"
                }
            },
            "returns": {
                "success": "boolean",
                "message": "string",
                "data": {
                    "video_file": "string",
                    "video_results": "array"
                }
            },
            "estimated_time": "3-8 minutes",
            "dependencies": ["moviepy", "numpy", "imageio"]
        },
        {
            "name": "project_status_agent",
            "description": "Check status and progress of comic projects",
            "category": "project_management",
            "parameters": {
                "project_name": {
                    "type": "string", 
                    "required": False, 
                    "description": "Specific project name to check (optional)"
                }
            },
            "returns": {
                "success": "boolean",
                "message": "string",
                "data": {
                    "projects": "array"
                }
            },
            "estimated_time": "1-5 seconds",
            "dependencies": []
        }
    ],
    
    # Example conversations and use cases
    "examples": [
        {
            "user": "Convert my comic.pdf to a TikTok video",
            "intent": "full_workflow",
            "agent_response": "I'll help you convert your comic to a TikTok-ready video! Let me process the PDF, analyze the story with AI, and create a mobile format video (1080x1920) with dynamic effects.",
            "tools_used": ["pdf_processor_agent", "image_analysis_agent", "story_analysis_agent", "video_generation_agent"],
            "expected_output": "Mobile format video optimized for TikTok",
            "estimated_time": "5-10 minutes"
        },
        {
            "user": "What's the status of my chapter1 project?",
            "intent": "status_check",
            "agent_response": "Let me check the progress of your chapter1 project and see which stages have been completed.",
            "tools_used": ["project_status_agent"],
            "expected_output": "Detailed project status report",
            "estimated_time": "5 seconds"
        },
        {
            "user": "Create videos in all formats from story.pdf",
            "intent": "multi_format_generation",
            "agent_response": "I'll create standard, mobile, and square format videos from your comic. This will generate three different videos optimized for different platforms.",
            "tools_used": ["pdf_processor_agent", "image_analysis_agent", "story_analysis_agent", "video_generation_agent"],
            "expected_output": "Three video files in different formats",
            "estimated_time": "8-15 minutes"
        },
        {
            "user": "Just analyze the story in my comic without making a video",
            "intent": "analysis_only",
            "agent_response": "I'll analyze your comic to understand the story, characters, and key scenes, then generate detailed scripts and analysis without creating the video.",
            "tools_used": ["pdf_processor_agent", "image_analysis_agent", "story_analysis_agent"],
            "expected_output": "Story analysis, character profiles, and video scripts",
            "estimated_time": "3-7 minutes"
        }
    ],
    
    # AWS and infrastructure requirements
    "aws_requirements": {
        "services": ["bedrock", "bedrock-runtime"],
        "regions": ["us-west-2", "us-east-1"],
        "models": [
            "us.anthropic.claude-3-haiku-20240307-v1:0",
            "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
        ],
        "permissions": [
            "bedrock:InvokeModel",
            "bedrock:ListFoundationModels"
        ],
        "estimated_costs": {
            "per_page_analysis": "$0.01-0.05",
            "per_video": "$0.10-0.50",
            "monthly_estimate": "$10-100 (depending on usage)"
        }
    },
    
    # Dependencies and system requirements
    "dependencies": {
        "python": ">=3.8",
        "packages": [
            "strands>=1.0.0",
            "boto3>=1.34.0",
            "moviepy>=1.0.3",
            "PyMuPDF>=1.23.0",
            "Pillow>=10.0.0",
            "numpy>=1.24.0",
            "bedrock-agentcore"
        ],
        "system_requirements": {
            "memory": "4GB+ RAM recommended",
            "storage": "2GB+ free space for video processing",
            "cpu": "Multi-core recommended for video generation"
        }
    },
    
    # Workflow definitions
    "workflows": {
        "full_conversion": {
            "name": "Complete Comic to Video Conversion",
            "description": "Full pipeline from PDF to video",
            "steps": [
                {"tool": "pdf_processor_agent", "description": "Extract images from PDF"},
                {"tool": "image_analysis_agent", "description": "AI analysis of comic content"},
                {"tool": "story_analysis_agent", "description": "Generate story scripts"},
                {"tool": "video_generation_agent", "description": "Create dynamic video"}
            ],
            "estimated_time": "5-15 minutes",
            "success_rate": "95%"
        },
        "analysis_only": {
            "name": "Story Analysis Only",
            "description": "Analyze comic without video generation",
            "steps": [
                {"tool": "pdf_processor_agent", "description": "Extract images from PDF"},
                {"tool": "image_analysis_agent", "description": "AI analysis of comic content"},
                {"tool": "story_analysis_agent", "description": "Generate story scripts"}
            ],
            "estimated_time": "3-8 minutes",
            "success_rate": "98%"
        },
        "video_only": {
            "name": "Video Generation from Existing Analysis",
            "description": "Generate video from existing story analysis",
            "steps": [
                {"tool": "video_generation_agent", "description": "Create dynamic video"}
            ],
            "estimated_time": "3-8 minutes",
            "success_rate": "90%"
        }
    },
    
    # Error handling and recovery
    "error_handling": {
        "common_errors": [
            {
                "error": "PDF file not found",
                "solution": "Check file path and ensure PDF exists",
                "recovery": "Ask user to provide correct file path"
            },
            {
                "error": "AWS credentials not configured",
                "solution": "Configure AWS credentials using aws configure",
                "recovery": "Provide setup instructions"
            },
            {
                "error": "Video generation failed",
                "solution": "Check available disk space and image files",
                "recovery": "Retry with different parameters or smaller batch"
            }
        ],
        "retry_strategies": {
            "network_errors": "Exponential backoff with 3 retries",
            "processing_errors": "Single retry with error logging",
            "resource_errors": "Graceful degradation with user notification"
        }
    }
}

# Validation functions
def validate_agent_config() -> Dict[str, bool]:
    """Validate agent configuration and environment"""
    checks = {
        "config_valid": False,
        "aws_credentials": False,
        "bedrock_access": False,
        "dependencies": False,
        "tools_available": False
    }
    
    try:
        # Check config structure
        required_keys = ["agent_id", "name", "tools", "capabilities"]
        checks["config_valid"] = all(key in COMIC_MOTION_AGENT_CONFIG for key in required_keys)
        
        # Check AWS credentials
        import boto3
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
        
        # Check tools
        from comic_motion_strands_agent import (
            pdf_processor_agent,
            image_analysis_agent,
            story_analysis_agent,
            video_generation_agent,
            project_status_agent
        )
        checks["tools_available"] = True
        
    except Exception as e:
        print(f"Validation error: {e}")
    
    return checks

def get_agent_capabilities() -> Dict[str, Any]:
    """Get agent capabilities for registration"""
    return COMIC_MOTION_AGENT_CONFIG["capabilities"]

def get_tool_definitions() -> List[Dict[str, Any]]:
    """Get tool definitions for Strands registration"""
    return COMIC_MOTION_AGENT_CONFIG["tools"]

if __name__ == "__main__":
    # Test configuration
    print("🤖 ComicMotion Agent Configuration")
    print("=" * 50)
    
    config = COMIC_MOTION_AGENT_CONFIG
    print(f"Agent: {config['name']} v{config['version']}")
    print(f"Tools: {len(config['tools'])}")
    print(f"Examples: {len(config['examples'])}")
    print(f"Workflows: {len(config['workflows'])}")
    
    print("\n🔍 Environment Validation:")
    validation = validate_agent_config()
    for check, status in validation.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {check}")
    
    print(f"\n🛠️ Available Tools:")
    for tool in config['tools']:
        print(f"  • {tool['name']}: {tool['description']}")
    
    print(f"\n📋 Example Use Cases:")
    for example in config['examples']:
        print(f"  • {example['user']}")
        print(f"    → {example['expected_output']}")
        print()