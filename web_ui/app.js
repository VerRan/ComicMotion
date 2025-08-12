const { createApp } = Vue;

createApp({
    data() {
        return {
            // UI State
            currentStep: 'upload', // upload, processing, results
            showProjects: false,
            showHelp: false,
            isDragging: false,
            
            // File Upload
            selectedFile: null,
            selectedFormat: 'mobile',
            
            // Video Formats
            videoFormats: [
                {
                    id: 'mobile',
                    name: 'Mobile',
                    resolution: '1080x1920',
                    description: 'Perfect for TikTok, Instagram Stories',
                    icon: 'fas fa-mobile-alt'
                },
                {
                    id: 'standard',
                    name: 'Standard',
                    resolution: '1920x1080',
                    description: 'Great for YouTube, Desktop',
                    icon: 'fas fa-desktop'
                },
                {
                    id: 'square',
                    name: 'Square',
                    resolution: '1080x1080',
                    description: 'Ideal for Instagram Posts',
                    icon: 'fas fa-square'
                },
                {
                    id: 'all',
                    name: 'All Formats',
                    resolution: 'Multiple',
                    description: 'Generate all three formats',
                    icon: 'fas fa-layer-group'
                }
            ],
            
            // Processing State
            overallProgress: 0,
            currentActivity: '',
            processingStages: [
                {
                    id: 'pdf',
                    name: 'PDF Processing',
                    description: 'Extracting images from PDF',
                    icon: 'fas fa-file-pdf',
                    status: 'pending',
                    progress: 0
                },
                {
                    id: 'analysis',
                    name: 'AI Analysis',
                    description: 'Understanding story content',
                    icon: 'fas fa-brain',
                    status: 'pending',
                    progress: 0
                },
                {
                    id: 'story',
                    name: 'Story Generation',
                    description: 'Creating video scripts',
                    icon: 'fas fa-book',
                    status: 'pending',
                    progress: 0
                },
                {
                    id: 'video',
                    name: 'Video Creation',
                    description: 'Generating final video',
                    icon: 'fas fa-video',
                    status: 'pending',
                    progress: 0
                }
            ],
            
            // Logs
            logs: [],
            
            // Results
            videoUrl: null,
            videoDuration: '0:00',
            videoSize: '0 MB',
            projectStats: {
                pages: 0,
                scenes: 0,
                processingTime: '0:00',
                effects: 0
            },
            
            // Projects
            projects: [],
            
            // Processing
            processingInterval: null,
            currentProjectName: null,
            currentJobId: null,
            
            // API Configuration
            apiUrl: '/api/convert'  // Use our Flask server as proxy
        }
    },
    
    computed: {
        selectedFormatName() {
            const format = this.videoFormats.find(f => f.id === this.selectedFormat);
            return format ? format.name : 'Unknown';
        }
    },
    
    mounted() {
        this.loadProjects();
        
        // Setup drag and drop for the entire window
        window.addEventListener('dragover', this.handleWindowDragOver);
        window.addEventListener('drop', this.handleWindowDrop);
    },
    
    beforeUnmount() {
        if (this.processingInterval) {
            clearInterval(this.processingInterval);
        }
        window.removeEventListener('dragover', this.handleWindowDragOver);
        window.removeEventListener('drop', this.handleWindowDrop);
    },
    
    methods: {
        // File Handling
        handleFileSelect(event) {
            const file = event.target.files[0];
            if (file && file.type === 'application/pdf') {
                this.selectedFile = file;
                this.addLog('info', `Selected file: ${file.name}`);
            } else {
                this.addLog('error', 'Please select a valid PDF file');
            }
        },
        
        handleFileDrop(event) {
            this.isDragging = false;
            const files = event.dataTransfer.files;
            if (files.length > 0) {
                const file = files[0];
                if (file.type === 'application/pdf') {
                    this.selectedFile = file;
                    this.addLog('info', `Dropped file: ${file.name}`);
                } else {
                    this.addLog('error', 'Please drop a valid PDF file');
                }
            }
        },
        
        handleWindowDragOver(event) {
            event.preventDefault();
            this.isDragging = true;
        },
        
        handleWindowDrop(event) {
            event.preventDefault();
            this.isDragging = false;
        },
        
        formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        },
        
        // Processing
        async startConversion() {
            if (!this.selectedFile || !this.selectedFormat) {
                this.addLog('error', 'Please select a file and format');
                return;
            }
            
            this.currentStep = 'processing';
            this.currentProjectName = this.selectedFile.name.replace('.pdf', '');
            this.resetProcessingState();
            
            try {
                // Upload file first
                const filename = await this.uploadFile();
                
                // Start conversion
                await this.callComicMotionAPI(filename);
            } catch (error) {
                this.addLog('error', `Conversion failed: ${error.message}`);
                this.handleProcessingError(error);
            }
        },
        
        async uploadFile() {
            this.addLog('info', 'Uploading file...');
            
            try {
                const formData = new FormData();
                formData.append('file', this.selectedFile);
                
                const response = await fetch('/api/upload', {
                    method: 'POST',
                    body: formData
                });
                
                if (!response.ok) {
                    throw new Error(`Upload failed: ${response.status}`);
                }
                
                const result = await response.json();
                if (result.success) {
                    this.addLog('success', `File uploaded: ${result.filename}`);
                    return result.filename;
                } else {
                    throw new Error(result.error);
                }
            } catch (error) {
                this.addLog('error', `Upload failed: ${error.message}`);
                throw error;
            }
        },
        
        async callComicMotionAPI(filename) {
            try {
                this.addLog('info', `Starting conversion: ${filename} to ${this.selectedFormat} video`);
                this.updateStage('pdf', 'active');
                
                const response = await fetch(this.apiUrl, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        filename: filename,
                        format: this.selectedFormat
                    })
                });
                
                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
                }
                
                const result = await response.json();
                if (result.success) {
                    this.addLog('success', 'Conversion job started');
                    this.currentJobId = result.job_id;
                    
                    // Start polling for job status
                    this.startJobStatusPolling();
                } else {
                    throw new Error(result.error || 'Unknown API error');
                }
                
            } catch (error) {
                this.addLog('error', `API call failed: ${error.message}`);
                this.handleProcessingError(error);
            }
        },
        
        async simulateProcessing(result) {
            // Simulate PDF processing
            await this.simulateStage('pdf', 'PDF Processing', 3000);
            
            // Simulate AI analysis
            await this.simulateStage('analysis', 'AI Analysis', 5000);
            
            // Simulate story generation
            await this.simulateStage('story', 'Story Generation', 2000);
            
            // Simulate video creation
            await this.simulateStage('video', 'Video Creation', 8000);
            
            // Complete processing
            this.completeProcessing();
        },
        
        async simulateStage(stageId, activityName, duration) {
            this.updateStage(stageId, 'active');
            this.currentActivity = activityName;
            
            const steps = 20;
            const stepDuration = duration / steps;
            
            for (let i = 0; i <= steps; i++) {
                const progress = (i / steps) * 100;
                this.updateStageProgress(stageId, progress);
                this.updateOverallProgress();
                
                if (i < steps) {
                    await new Promise(resolve => setTimeout(resolve, stepDuration));
                }
            }
            
            this.updateStage(stageId, 'completed');
            this.addLog('success', `${activityName} completed`);
        },
        
        updateStage(stageId, status) {
            const stage = this.processingStages.find(s => s.id === stageId);
            if (stage) {
                stage.status = status;
            }
        },
        
        updateStageProgress(stageId, progress) {
            const stage = this.processingStages.find(s => s.id === stageId);
            if (stage) {
                stage.progress = progress;
            }
        },
        
        updateOverallProgress() {
            const totalStages = this.processingStages.length;
            let completedWeight = 0;
            
            this.processingStages.forEach(stage => {
                if (stage.status === 'completed') {
                    completedWeight += 25; // Each stage is 25%
                } else if (stage.status === 'active') {
                    completedWeight += (stage.progress / 100) * 25;
                }
            });
            
            this.overallProgress = Math.min(completedWeight, 100);
        },
        
        completeProcessing() {
            this.currentActivity = 'Processing complete!';
            this.overallProgress = 100;
            
            // Set mock results
            this.videoUrl = 'videos/' + this.currentProjectName + '_' + this.selectedFormat + '.mp4';
            this.videoDuration = '0:26';
            this.videoSize = '2.4 MB';
            this.projectStats = {
                pages: 72,
                scenes: 5,
                processingTime: '2:15',
                effects: 5
            };
            
            this.addLog('success', 'Video creation completed successfully!');
            
            setTimeout(() => {
                this.currentStep = 'results';
            }, 1000);
        },
        
        handleProcessingError(error) {
            this.addLog('error', `Processing failed: ${error.message}`);
            // Mark current active stage as failed
            const activeStage = this.processingStages.find(s => s.status === 'active');
            if (activeStage) {
                activeStage.status = 'failed';
            }
        },
        
        cancelConversion() {
            if (this.processingInterval) {
                clearInterval(this.processingInterval);
            }
            this.addLog('warning', 'Conversion cancelled by user');
            this.resetToUpload();
        },
        
        resetProcessingState() {
            this.overallProgress = 0;
            this.currentActivity = '';
            this.logs = [];
            this.processingStages.forEach(stage => {
                stage.status = 'pending';
                stage.progress = 0;
            });
        },
        
        startJobStatusPolling() {
            if (!this.currentJobId) return;
            
            this.addLog('info', 'Starting status polling...');
            
            this.processingInterval = setInterval(async () => {
                try {
                    const response = await fetch(`/api/convert/${this.currentJobId}/status`);
                    if (response.ok) {
                        const result = await response.json();
                        if (result.success) {
                            this.updateJobStatus(result);
                        }
                    }
                } catch (error) {
                    console.error('Status polling error:', error);
                }
            }, 2000); // Poll every 2 seconds
        },
        
        updateJobStatus(jobStatus) {
            const status = jobStatus.status;
            const message = jobStatus.message;
            
            this.currentActivity = message;
            this.addLog('info', `Job status: ${status} - ${message}`);
            
            if (status === 'processing') {
                // Simulate progress through stages
                this.simulateProgressFromStatus(message);
            } else if (status === 'completed') {
                this.addLog('success', 'Conversion completed!');
                this.completeProcessing();
                if (this.processingInterval) {
                    clearInterval(this.processingInterval);
                }
            } else if (status === 'failed') {
                this.addLog('error', `Conversion failed: ${message}`);
                this.handleProcessingError(new Error(message));
                if (this.processingInterval) {
                    clearInterval(this.processingInterval);
                }
            }
        },
        
        simulateProgressFromStatus(message) {
            // Update stages based on status message
            if (message.includes('PDF') || message.includes('images')) {
                this.updateStage('pdf', 'active');
                this.updateStageProgress('pdf', 50);
            } else if (message.includes('analysis') || message.includes('AI')) {
                this.updateStage('pdf', 'completed');
                this.updateStage('analysis', 'active');
                this.updateStageProgress('analysis', 50);
            } else if (message.includes('story') || message.includes('script')) {
                this.updateStage('analysis', 'completed');
                this.updateStage('story', 'active');
                this.updateStageProgress('story', 50);
            } else if (message.includes('video') || message.includes('generating')) {
                this.updateStage('story', 'completed');
                this.updateStage('video', 'active');
                this.updateStageProgress('video', 50);
            }
            
            this.updateOverallProgress();
        },
        
        // Results Actions
        downloadVideo() {
            if (this.videoUrl) {
                // Create a temporary link to download the video
                const link = document.createElement('a');
                link.href = this.videoUrl;
                link.download = this.currentProjectName + '_' + this.selectedFormat + '.mp4';
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                
                this.addLog('success', 'Video download started');
            }
        },
        
        shareVideo() {
            if (navigator.share && this.videoUrl) {
                navigator.share({
                    title: 'My ComicMotion Video',
                    text: 'Check out this video I created with ComicMotion!',
                    url: this.videoUrl
                });
            } else {
                // Fallback: copy URL to clipboard
                navigator.clipboard.writeText(window.location.origin + '/' + this.videoUrl);
                this.addLog('success', 'Video URL copied to clipboard');
            }
        },
        
        createAnother() {
            this.resetToUpload();
        },
        
        resetToUpload() {
            this.currentStep = 'upload';
            this.selectedFile = null;
            this.selectedFormat = 'mobile';
            this.videoUrl = null;
            this.currentProjectName = null;
            this.resetProcessingState();
        },
        
        // Projects
        async loadProjects() {
            // In a real implementation, this would fetch from an API
            // For now, we'll use mock data
            this.projects = [
                {
                    name: 'chapter1',
                    status: 'completed',
                    progress: 100,
                    canResume: false,
                    createdAt: '2024-12-19'
                },
                {
                    name: 'sample_comic',
                    status: 'failed',
                    progress: 25,
                    canResume: true,
                    createdAt: '2024-12-19'
                }
            ];
        },
        
        async resumeProject(projectName) {
            this.addLog('info', `Resuming project: ${projectName}`);
            this.currentProjectName = projectName;
            this.currentStep = 'processing';
            this.showProjects = false;
            
            // Call resume API
            try {
                const response = await fetch(this.apiUrl, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        prompt: `Resume project ${projectName} and create a mobile video`
                    })
                });
                
                if (response.ok) {
                    this.addLog('success', 'Project resume started');
                    await this.simulateProcessing();
                } else {
                    throw new Error('Failed to resume project');
                }
            } catch (error) {
                this.addLog('error', `Failed to resume project: ${error.message}`);
            }
        },
        
        viewProject(projectName) {
            this.addLog('info', `Viewing project: ${projectName}`);
            // In a real implementation, this would show project details
        },
        
        // Logging
        addLog(type, message) {
            const timestamp = new Date().toLocaleTimeString();
            this.logs.push({
                id: Date.now(),
                type: type,
                message: message,
                timestamp: timestamp
            });
            
            // Keep only last 50 logs
            if (this.logs.length > 50) {
                this.logs = this.logs.slice(-50);
            }
        }
    }
}).mount('#app');