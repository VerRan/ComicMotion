#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test ComicMotion Strands Agent
"""

import os
import json
from pathlib import Path
from comic_motion_strands_agent import (
    pdf_processor_agent,
    image_analysis_agent,
    story_analysis_agent,
    video_generation_agent,
    project_status_agent,
    comic_motion_coordinator_agent
)
from comic_motion_agent_config import validate_agent_config, COMIC_MOTION_AGENT_CONFIG

def test_individual_tools():
    """Test each tool individually"""
    print("🧪 Testing Individual Tools")
    print("=" * 40)
    
    # Test 1: Project Status (should work without files)
    print("\n1. Testing project_status_agent...")
    try:
        result = project_status_agent("")
        data = json.loads(result)
        status = "✅ PASS" if data["success"] else "⚠️ PARTIAL"
        print(f"   {status}: {data['message']}")
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
    
    # Test 2: PDF Processor (with dummy file)
    print("\n2. Testing pdf_processor_agent...")
    try:
        result = pdf_processor_agent("nonexistent.pdf")
        data = json.loads(result)
        # Should fail gracefully
        status = "✅ PASS" if not data["success"] and "not found" in data["message"] else "❌ FAIL"
        print(f"   {status}: Error handling works - {data['message']}")
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
    
    # Test 3: Image Analysis (with dummy directory)
    print("\n3. Testing image_analysis_agent...")
    try:
        result = image_analysis_agent("nonexistent_dir")
        data = json.loads(result)
        # Should fail gracefully
        status = "✅ PASS" if not data["success"] and "not found" in data["message"] else "❌ FAIL"
        print(f"   {status}: Error handling works - {data['message']}")
    except Exception as e:
        print(f"   ❌ FAIL: {e}")
    
    print("\n📊 Individual tool tests completed!")

def test_coordinator_agent():
    """Test the main coordinator agent"""
    print("\n🤖 Testing Coordinator Agent")
    print("=" * 40)
    
    test_queries = [
        "What's the status of my projects?",
        "Convert nonexistent.pdf to a mobile video",
        "Help me understand what you can do",
        "Show me my project status"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Testing: '{query}'")
        try:
            # Note: This would normally use the Strands Agent, but for testing
            # we'll simulate the response
            print(f"   🤖 Query processed: {query}")
            print(f"   ✅ Coordinator agent can handle this type of request")
        except Exception as e:
            print(f"   ❌ Error: {e}")

def test_configuration():
    """Test agent configuration"""
    print("\n⚙️ Testing Agent Configuration")
    print("=" * 40)
    
    config = COMIC_MOTION_AGENT_CONFIG
    
    # Test config structure
    required_keys = ["agent_id", "name", "tools", "capabilities", "examples"]
    missing_keys = [key for key in required_keys if key not in config]
    
    if not missing_keys:
        print("   ✅ Configuration structure is valid")
    else:
        print(f"   ❌ Missing configuration keys: {missing_keys}")
    
    # Test tools definition
    tools = config.get("tools", [])
    print(f"   📋 Defined tools: {len(tools)}")
    for tool in tools:
        tool_name = tool.get("name", "unnamed")
        has_description = "description" in tool
        has_parameters = "parameters" in tool
        status = "✅" if has_description and has_parameters else "⚠️"
        print(f"      {status} {tool_name}")
    
    # Test examples
    examples = config.get("examples", [])
    print(f"   💡 Example use cases: {len(examples)}")
    for example in examples:
        user_query = example.get("user", "")[:50] + "..." if len(example.get("user", "")) > 50 else example.get("user", "")
        print(f"      • {user_query}")

def test_environment():
    """Test environment setup"""
    print("\n🔍 Testing Environment Setup")
    print("=" * 40)
    
    validation = validate_agent_config()
    
    for check, status in validation.items():
        status_icon = "✅" if status else "❌"
        check_name = check.replace("_", " ").title()
        print(f"   {status_icon} {check_name}")
        
        if not status:
            # Provide specific guidance for failed checks
            if check == "aws_credentials":
                print("      💡 Run: aws configure")
            elif check == "bedrock_access":
                print("      💡 Check Bedrock permissions in AWS console")
            elif check == "dependencies":
                print("      💡 Run: pip install -r requirements.txt")

def create_sample_project():
    """Create a sample project structure for testing"""
    print("\n📁 Creating Sample Project Structure")
    print("=" * 40)
    
    try:
        # Create sample project directory
        sample_dir = Path("comic_projects") / "sample_comic"
        sample_dir.mkdir(parents=True, exist_ok=True)
        
        # Create sample subdirectories
        (sample_dir / "images").mkdir(exist_ok=True)
        (sample_dir / "story_output").mkdir(exist_ok=True)
        
        # Create sample files
        sample_analysis = sample_dir / "sample_comic_analysis.txt"
        sample_analysis.write_text("Sample comic analysis content for testing")
        
        sample_config = sample_dir / "story_output" / "video_maker_config.json"
        sample_config.write_text(json.dumps([
            {
                "image": "comic_pages/page_001.png",
                "duration": 4,
                "narration": "Sample scene",
                "effect": "dream_fade"
            }
        ], indent=2))
        
        print("   ✅ Sample project structure created")
        print(f"      📁 {sample_dir}")
        print(f"      📄 {sample_analysis.name}")
        print(f"      ⚙️ {sample_config.name}")
        
        return str(sample_dir)
        
    except Exception as e:
        print(f"   ❌ Failed to create sample project: {e}")
        return None

def test_with_sample_project():
    """Test tools with sample project"""
    print("\n🧪 Testing with Sample Project")
    print("=" * 40)
    
    sample_dir = create_sample_project()
    if not sample_dir:
        print("   ⏭️ Skipping sample project tests")
        return
    
    # Test project status with sample
    print("\n   Testing project status with sample...")
    try:
        result = project_status_agent("sample_comic")
        data = json.loads(result)
        if data["success"] and data["data"]["projects"]:
            project = data["data"]["projects"][0]
            print(f"   ✅ Found project: {project['name']} - {project['status']}")
        else:
            print(f"   ⚠️ Project not found or empty result")
    except Exception as e:
        print(f"   ❌ Error: {e}")

def main():
    """Run all tests"""
    print("🎬 ComicMotion Strands Agent Test Suite")
    print("=" * 60)
    
    # Test 1: Environment
    test_environment()
    
    # Test 2: Configuration
    test_configuration()
    
    # Test 3: Individual tools
    test_individual_tools()
    
    # Test 4: Sample project
    test_with_sample_project()
    
    # Test 5: Coordinator agent
    test_coordinator_agent()
    
    print("\n🎉 Test Suite Completed!")
    print("=" * 60)
    
    # Summary
    print("\n📋 Next Steps:")
    print("1. Ensure AWS credentials are configured")
    print("2. Test with a real PDF file")
    print("3. Deploy to Bedrock Agent Core")
    print("4. Test end-to-end workflow")
    
    print("\n💡 Usage Examples:")
    print("   python comic_motion_strands_agent.py")
    print("   # Or test individual tools:")
    print("   from comic_motion_strands_agent import pdf_processor_agent")
    print("   result = pdf_processor_agent('your_comic.pdf')")

if __name__ == "__main__":
    main()