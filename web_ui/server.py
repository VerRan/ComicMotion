#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComicMotion Web UI Server
"""

import os
import json
import requests
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
from werkzeug.utils import secure_filename
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = Path('../input')
VIDEOS_FOLDER = Path('../videos')
PROJECTS_FOLDER = Path('../comic_projects')
ALLOWED_EXTENSIONS = {'pdf'}

# Ensure directories exist
UPLOAD_FOLDER.mkdir(exist_ok=True)
VIDEOS_FOLDER.mkdir(exist_ok=True)
PROJECTS_FOLDER.mkdir(exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# ComicMotion API endpoint
COMIC_MOTION_API = 'http://localhost:8080/invocations'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Serve the main UI"""
    return send_file('index.html')

@app.route('/<path:filename>')
def static_files(filename):
    """Serve static files"""
    return send_from_directory('.', filename)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = UPLOAD_FOLDER / filename
            file.save(file_path)
            
            return jsonify({
                'success': True,
                'filename': filename,
                'size': file_path.stat().st_size,
                'message': f'File {filename} uploaded successfully'
            })
        else:
            return jsonify({'success': False, 'error': 'Invalid file type. Please upload a PDF file.'}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

import threading
import time
import uuid

# Store for tracking conversion jobs
conversion_jobs = {}

def run_conversion_async(job_id, prompt):
    """Run conversion in background thread"""
    try:
        print(f"🚀 Starting async conversion for job {job_id}: {prompt}")
        conversion_jobs[job_id]['status'] = 'processing'
        conversion_jobs[job_id]['message'] = 'Processing started...'
        
        response = requests.post(COMIC_MOTION_API, 
                               json={'prompt': prompt},
                               headers={'Content-Type': 'application/json'},
                               timeout=600)  # 10 minute timeout
        
        if response.ok:
            result = response.json()
            conversion_jobs[job_id]['status'] = 'completed'
            conversion_jobs[job_id]['message'] = 'Conversion completed successfully!'
            conversion_jobs[job_id]['result'] = result
            print(f"✅ Async conversion completed for job {job_id}")
        else:
            conversion_jobs[job_id]['status'] = 'failed'
            conversion_jobs[job_id]['message'] = f'API error: {response.status_code}'
            conversion_jobs[job_id]['error'] = response.text
            print(f"❌ Async conversion failed for job {job_id}: {response.status_code}")
            
    except Exception as e:
        conversion_jobs[job_id]['status'] = 'failed'
        conversion_jobs[job_id]['message'] = f'Conversion failed: {str(e)}'
        conversion_jobs[job_id]['error'] = str(e)
        print(f"❌ Async conversion exception for job {job_id}: {e}")

@app.route('/api/convert', methods=['POST'])
def convert_comic():
    """Start comic conversion asynchronously"""
    try:
        data = request.get_json()
        print(f"📝 Received conversion request: {data}")
        
        filename = data.get('filename')
        video_format = data.get('format', 'mobile')
        
        if not filename:
            print("❌ No filename provided")
            return jsonify({'success': False, 'error': 'No filename provided'}), 400
        
        # Check if file exists
        file_path = UPLOAD_FOLDER / filename
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            return jsonify({'success': False, 'error': f'File not found: {filename}'}), 400
        
        # Create job ID
        job_id = str(uuid.uuid4())
        
        # Initialize job tracking
        conversion_jobs[job_id] = {
            'status': 'queued',
            'message': 'Conversion queued...',
            'filename': filename,
            'format': video_format,
            'created_at': time.time()
        }
        
        # Construct prompt for ComicMotion API
        prompt = f"Convert input/{filename} to a {video_format} video"
        print(f"🚀 Starting async conversion job {job_id}: {prompt}")
        
        # Start conversion in background thread
        thread = threading.Thread(target=run_conversion_async, args=(job_id, prompt))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Conversion started successfully',
            'job_id': job_id,
            'status': 'queued'
        })
            
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/convert/<job_id>/status', methods=['GET'])
def get_conversion_status(job_id):
    """Get conversion job status"""
    try:
        if job_id not in conversion_jobs:
            return jsonify({'success': False, 'error': 'Job not found'}), 404
        
        job = conversion_jobs[job_id]
        return jsonify({
            'success': True,
            'job_id': job_id,
            'status': job['status'],
            'message': job['message'],
            'filename': job.get('filename'),
            'format': job.get('format'),
            'result': job.get('result'),
            'error': job.get('error')
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get list of projects"""
    try:
        projects = []
        
        if PROJECTS_FOLDER.exists():
            for project_dir in PROJECTS_FOLDER.iterdir():
                if project_dir.is_dir():
                    project_info = get_project_info(project_dir)
                    projects.append(project_info)
        
        return jsonify({
            'success': True,
            'projects': projects
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects/<project_name>/status', methods=['GET'])
def get_project_status(project_name):
    """Get detailed project status"""
    try:
        project_dir = PROJECTS_FOLDER / project_name
        if not project_dir.exists():
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        project_info = get_project_info(project_dir)
        
        # Check for workflow state
        state_file = project_dir / 'workflow_state.json'
        if state_file.exists():
            with open(state_file, 'r') as f:
                workflow_state = json.load(f)
            project_info['workflow_state'] = workflow_state
        
        return jsonify({
            'success': True,
            'project': project_info
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects/<project_name>/resume', methods=['POST'])
def resume_project(project_name):
    """Resume a project"""
    try:
        data = request.get_json()
        video_format = data.get('format', 'mobile')
        
        # Call ComicMotion resume API
        prompt = f"Resume project {project_name} and create a {video_format} video"
        
        response = requests.post(COMIC_MOTION_API,
                               json={'prompt': prompt},
                               headers={'Content-Type': 'application/json'},
                               timeout=300)
        
        if response.ok:
            result = response.json()
            return jsonify({
                'success': True,
                'message': f'Project {project_name} resumed successfully',
                'result': result
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Failed to resume project: {response.status_code}'
            }), 500
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/videos/<filename>')
def get_video(filename):
    """Serve video files"""
    try:
        return send_from_directory(VIDEOS_FOLDER, filename)
    except FileNotFoundError:
        return jsonify({'success': False, 'error': 'Video not found'}), 404

@app.route('/api/videos/<filename>/info')
def get_video_info(filename):
    """Get video file information"""
    try:
        video_path = VIDEOS_FOLDER / filename
        if not video_path.exists():
            return jsonify({'success': False, 'error': 'Video not found'}), 404
        
        # Get file stats
        stats = video_path.stat()
        
        return jsonify({
            'success': True,
            'filename': filename,
            'size': stats.st_size,
            'size_formatted': format_file_size(stats.st_size),
            'created': stats.st_ctime,
            'url': f'/api/videos/{filename}'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def get_project_info(project_dir):
    """Get project information"""
    project_name = project_dir.name
    
    # Check what's been completed
    has_images = (project_dir / "images").exists()
    has_analysis = any(project_dir.glob("*_analysis.txt"))
    has_scripts = (project_dir / "story_output").exists()
    has_videos = any(VIDEOS_FOLDER.glob(f"{project_name}_*.mp4"))
    
    # Determine status and progress
    if has_videos:
        status = "completed"
        progress = 100
    elif has_scripts:
        status = "processing"
        progress = 75
    elif has_analysis:
        status = "processing"
        progress = 50
    elif has_images:
        status = "processing"
        progress = 25
    else:
        status = "started"
        progress = 0
    
    # Check if can resume
    can_resume = progress > 0 and progress < 100
    
    # Get creation time
    created_at = project_dir.stat().st_ctime
    
    return {
        "name": project_name,
        "status": status,
        "progress": progress,
        "can_resume": can_resume,
        "has_images": has_images,
        "has_analysis": has_analysis,
        "has_scripts": has_scripts,
        "has_videos": has_videos,
        "created_at": created_at,
        "path": str(project_dir)
    }

def format_file_size(bytes):
    """Format file size in human readable format"""
    if bytes == 0:
        return "0 B"
    
    sizes = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while bytes >= 1024 and i < len(sizes) - 1:
        bytes /= 1024.0
        i += 1
    
    return f"{bytes:.1f} {sizes[i]}"

@app.errorhandler(413)
def too_large(e):
    return jsonify({'success': False, 'error': 'File too large. Maximum size is 100MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': 'Resource not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🌐 Starting ComicMotion Web UI Server")
    print("=" * 50)
    print(f"📁 Upload folder: {UPLOAD_FOLDER.absolute()}")
    print(f"🎥 Videos folder: {VIDEOS_FOLDER.absolute()}")
    print(f"📂 Projects folder: {PROJECTS_FOLDER.absolute()}")
    print(f"🔗 ComicMotion API: {COMIC_MOTION_API}")
    print("\n🚀 Server starting at http://localhost:5001")
    print("   Open this URL in your browser to use ComicMotion")
    
    app.run(host='0.0.0.0', port=5001, debug=True)