#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Resume Workflow - Command line tool for resuming interrupted ComicMotion workflows
"""

import sys
import json
from pathlib import Path
from comic_motion_resume_agent import (
    WorkflowState, 
    resume_workflow_agent, 
    check_project_status_agent
)

def show_project_status(project_name: str):
    """Show detailed project status"""
    
    print(f"📊 Project Status: {project_name}")
    print("=" * 40)
    
    try:
        result = check_project_status_agent(project_name)
        data = json.loads(result)
        
        if not data["success"]:
            print(f"❌ Error: {data['message']}")
            return
        
        project_data = data["data"]
        progress = project_data["progress"]
        
        print(f"📈 Progress: {progress['completed_stages']}/{progress['total_stages']} stages ({progress['progress_percent']:.1f}%)")
        print(f"🎯 Next stage: {progress['current_stage'] or 'All completed'}")
        print(f"🔄 Can resume: {'Yes' if progress['can_resume'] else 'No'}")
        
        print(f"\n📋 Stage Details:")
        for stage in project_data["stages"]:
            status_icon = {
                "completed": "✅",
                "failed": "❌", 
                "pending": "⏳"
            }.get(stage["status"], "❓")
            
            print(f"  {status_icon} {stage['name']}: {stage['status']}")
            if stage["completed_at"]:
                print(f"      Completed: {stage['completed_at']}")
        
        if project_data["errors"]:
            print(f"\n🚨 Errors ({len(project_data['errors'])}):")
            for error in project_data["errors"]:
                print(f"  • {error['stage']}: {error['error']}")
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")

def list_all_projects():
    """List all projects and their status"""
    
    print("📁 All Projects")
    print("=" * 40)
    
    try:
        result = check_project_status_agent("")
        data = json.loads(result)
        
        if not data["success"]:
            print(f"❌ Error: {data['message']}")
            return
        
        projects = data["data"]["projects"]
        
        if not projects:
            print("No projects found.")
            return
        
        for project in projects:
            name = project["name"]
            progress = project["progress"]
            can_resume = project["can_resume"]
            
            status_icon = "🔄" if can_resume else "✅"
            print(f"{status_icon} {name}")
            print(f"   Progress: {progress['completed_stages']}/{progress['total_stages']} stages ({progress['progress_percent']:.1f}%)")
            print(f"   Next: {progress['current_stage'] or 'Completed'}")
            print()
        
    except Exception as e:
        print(f"❌ Error listing projects: {e}")

def resume_project(project_name: str, video_mode: str = "mobile"):
    """Resume a project workflow"""
    
    print(f"🔄 Resuming Project: {project_name}")
    print("=" * 40)
    
    try:
        result = resume_workflow_agent(project_name, video_mode)
        data = json.loads(result)
        
        print(f"📝 Result: {data['message']}")
        
        if data["success"]:
            project_data = data["data"]
            progress = project_data["progress"]
            
            print(f"✅ Final Status:")
            print(f"   Completed: {progress['completed_stages']}/{progress['total_stages']} stages")
            print(f"   Progress: {progress['progress_percent']:.1f}%")
            
            if "results" in project_data:
                print(f"\n📋 Executed Stages:")
                for stage, result in project_data["results"].items():
                    status = "✅" if result["success"] else "❌"
                    print(f"   {status} {stage}: {result['message']}")
        else:
            print(f"❌ Resume failed: {data.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Error resuming project: {e}")

def main():
    """Main function"""
    
    if len(sys.argv) < 2:
        print("🔄 ComicMotion Resume Tool")
        print("=" * 30)
        print("Usage:")
        print("  python resume_workflow.py status <project_name>")
        print("  python resume_workflow.py list")
        print("  python resume_workflow.py resume <project_name> [video_mode]")
        print("\nExamples:")
        print("  python resume_workflow.py status chapter1")
        print("  python resume_workflow.py list")
        print("  python resume_workflow.py resume chapter1 mobile")
        print("  python resume_workflow.py resume chapter1 all")
        return
    
    command = sys.argv[1]
    
    if command == "status":
        if len(sys.argv) < 3:
            print("❌ Please specify project name")
            return
        project_name = sys.argv[2]
        show_project_status(project_name)
    
    elif command == "list":
        list_all_projects()
    
    elif command == "resume":
        if len(sys.argv) < 3:
            print("❌ Please specify project name")
            return
        project_name = sys.argv[2]
        video_mode = sys.argv[3] if len(sys.argv) > 3 else "mobile"
        resume_project(project_name, video_mode)
    
    else:
        print(f"❌ Unknown command: {command}")
        print("Available commands: status, list, resume")

if __name__ == "__main__":
    main()