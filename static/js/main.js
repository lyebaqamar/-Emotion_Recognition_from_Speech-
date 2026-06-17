/**
 * VOXANALYTICA - Speech Emotion Recognition Frontend
 * Client-side audio capture and emotion prediction interface
 */

document.addEventListener('DOMContentLoaded', () => {
    // ============ UI ELEMENT REFERENCES ============
    const micBtn = document.getElementById('micBtn');
    const micIcon = document.getElementById('micIcon');
    const micStatus = document.getElementById('micStatus');
    const recordingTimer = document.getElementById('recordingTimer');
    const dropZone = document.getElementById('dropZone');
    const audioFileInput = document.getElementById('audioFile');
    
    const displayContainer = document.getElementById('displayContainer');
    const welcomeState = document.getElementById('welcomeState');
    const loadingState = document.getElementById('loadingState');
    const resultState = document.getElementById('resultState');
    
    const dominantEmoji = document.getElementById('dominantEmoji');
    const dominantLabel = document.getElementById('dominantLabel');
    const confidenceMetric = document.getElementById('confidenceMetric');
    const barMetricsContainer = document.getElementById('barMetricsContainer');

    // ============ CONFIGURATION ============
    const SUPPORTED_FORMATS = ['audio/wav', 'audio/mp3', 'audio/mpeg', 'audio/flac', 'audio/ogg', 'audio/aac', 'audio/m4a'];
    const MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB
    const RECORDING_DURATION = 2.5; // seconds

    // Emotion to emoji mapping
    const emojiMap = {
        'Neutral': '😐', 'Calm': '😌', 'Happy': '😊', 'Sad': '😢', 
        'Angry': '😡', 'Fearful': '😨', 'Disgust': '🤢', 'Surprised': '😲',
        'Error': '⚠️'
    };

    // ============ STATE MANAGEMENT ============
    let mediaRecorder = null;
    let audioChunks = [];
    let isRecording = false;
    let timerInterval = null;

    // ============ FILE UPLOAD HANDLERS ============
    
    /**
     * Validate audio file format and size
     */
    function validateAudioFile(file) {
        if (!file) {
            return { valid: false, message: 'No file selected' };
        }

        // Check file size
        if (file.size > MAX_FILE_SIZE) {
            return { 
                valid: false, 
                message: `File size exceeds 50MB limit. File size: ${(file.size / 1024 / 1024).toFixed(2)}MB`
            };
        }

        // Check file type
        if (!SUPPORTED_FORMATS.includes(file.type)) {
            return { 
                valid: false, 
                message: `Unsupported audio format: ${file.type || 'unknown'}. Supported: WAV, MP3, FLAC, OGG, AAC, M4A`
            };
        }

        return { valid: true, message: 'File validated successfully' };
    }

    // Click to open file dialog
    dropZone.addEventListener('click', () => {
        audioFileInput.click();
    });
    
    // File input change handler
    audioFileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            const validation = validateAudioFile(e.target.files[0]);
            if (validation.valid) {
                uploadAudioFile(e.target.files[0]);
            } else {
                showError(validation.message);
            }
        }
    });

    // ============ DRAG & DROP HANDLERS ============
    
    dropZone.addEventListener('dragover', (e) => { 
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.add('border-purple-500');
        dropZone.classList.add('bg-purple-950/20');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('border-purple-500');
        dropZone.classList.remove('bg-purple-950/20');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.remove('border-purple-500');
        dropZone.classList.remove('bg-purple-950/20');

        if (e.dataTransfer.files.length > 0) {
            const validation = validateAudioFile(e.dataTransfer.files[0]);
            if (validation.valid) {
                uploadAudioFile(e.dataTransfer.files[0]);
            } else {
                showError(validation.message);
            }
        }
    });

    // ============ MICROPHONE RECORDING HANDLERS ============
    
    micBtn.addEventListener('click', async () => {
        if (!isRecording) {
            await startRecording();
        } else {
            stopRecording();
        }
    });

    /**
     * Start microphone recording
     */
    async function startRecording() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            audioChunks = [];
            mediaRecorder = new MediaRecorder(stream);
            
            // FIX: Corrected data extraction - use e.data directly
            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) {
                    audioChunks.push(e.data);
                }
            };

            mediaRecorder.onstop = () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                const file = new File([audioBlob], "recorded_audio.wav", { type: "audio/wav" });
                uploadAudioFile(file);
                stopUIUpdate();
            };

            // Start recording
            mediaRecorder.start();
            isRecording = true;
            toggleMicUI(true);
            
            // Auto-stop after fixed duration
            let timeElapsed = 0;
            timerInterval = setInterval(() => {
                timeElapsed += 0.5;
                const seconds = Math.floor(timeElapsed);
                const millis = Math.floor((timeElapsed % 1) * 10);
                recordingTimer.innerText = `00:${seconds < 10 ? '0' : ''}${seconds}.${millis} / 00:02`;
                
                if (timeElapsed >= RECORDING_DURATION) {
                    stopRecording();
                }
            }, 500);

        } catch (error) {
            console.error('Microphone access error:', error);
            
            let errorMsg = 'Unable to access microphone. ';
            if (error.name === 'NotAllowedError') {
                errorMsg += 'Permission denied. Please allow microphone access.';
            } else if (error.name === 'NotFoundError') {
                errorMsg += 'No microphone device found.';
            } else {
                errorMsg += error.message;
            }
            
            showError(errorMsg);
        }
    }

    /**
     * Stop microphone recording
     */
    function stopRecording() {
        if (mediaRecorder && isRecording) {
            mediaRecorder.stop();
            mediaRecorder.stream.getTracks().forEach(track => track.stop());
            isRecording = false;
            clearInterval(timerInterval);
            toggleMicUI(false);
        }
    }

    /**
     * Stop timer UI update
     */
    function stopUIUpdate() {
        clearInterval(timerInterval);
        recordingTimer.classList.add('hidden');
    }

    /**
     * Toggle microphone UI state
     */
    function toggleMicUI(active) {
        if (active) {
            micBtn.classList.replace('bg-indigo-600', 'bg-rose-600');
            micBtn.classList.add('hover:bg-rose-500');
            micIcon.className = 'fa-solid fa-stop text-2xl text-white';
            micStatus.innerText = 'Recording... Speak naturally';
            recordingTimer.classList.remove('hidden');
        } else {
            micBtn.classList.replace('bg-rose-600', 'bg-indigo-600');
            micBtn.classList.remove('hover:bg-rose-500');
            micIcon.className = 'fa-solid fa-microphone text-2xl text-white';
            micStatus.innerText = 'Click to record speech';
            recordingTimer.classList.add('hidden');
        }
    }

    // ============ AUDIO FILE UPLOAD ============
    
    /**
     * Upload audio file for emotion prediction
     */
    async function uploadAudioFile(file) {
        // Show loading state
        welcomeState.classList.add('hidden');
        resultState.classList.add('hidden');
        loadingState.classList.remove('hidden');
        displayContainer.className = "lg:col-span-2 glass-panel rounded-2xl p-8 flex flex-col justify-between transition-all duration-500 border border-slate-800/50";

        const formData = new FormData();
        formData.append('audio', file);

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || 'Failed to process audio. Please try again.');
            }

            if (data.status === 'success') {
                renderPredictionResults(data);
            } else {
                showError(data.message || 'Prediction failed. Please try again.');
            }

        } catch (error) {
            console.error('Upload error:', error);
            showError(error.message || 'An unexpected error occurred. Please try again.');
        }
    }

    // ============ RESULTS RENDERING ============
    
    /**
     * Display prediction results
     */
    function renderPredictionResults(data) {
        loadingState.classList.add('hidden');
        resultState.classList.remove('hidden');

        // Apply emotion-specific styling
        const emotionClass = data.dominant_emotion || 'Happy';
        displayContainer.className = `lg:col-span-2 glass-panel rounded-2xl p-8 flex flex-col justify-between transition-all duration-500 border emotion-glow-${emotionClass}`;

        // Update emotion display
        dominantEmoji.innerText = emojiMap[emotionClass] || '😐';
        dominantLabel.innerText = emotionClass;
        confidenceMetric.innerText = `${data.confidence || 0}%`;

        // Render confidence bars
        barMetricsContainer.innerHTML = '';
        
        if (data.breakdown && Object.keys(data.breakdown).length > 0) {
            Object.entries(data.breakdown).forEach(([emotion, confidence]) => {
                const barElement = document.createElement('div');
                barElement.className = "space-y-1";
                
                const confidencePercent = parseFloat(confidence) || 0;
                
                barElement.innerHTML = `
                    <div class="flex justify-between text-xs font-mono">
                        <span class="text-slate-300 font-medium">${emotion}</span>
                        <span class="text-slate-400">${confidencePercent.toFixed(2)}%</span>
                    </div>
                    <div class="w-full bg-slate-900 rounded-full h-2 overflow-hidden border border-slate-800/50">
                        <div class="bg-gradient-to-r from-indigo-500 to-purple-500 h-full rounded-full transition-all duration-1000" 
                             style="width: ${Math.min(confidencePercent, 100)}%"></div>
                    </div>
                `;
                
                barMetricsContainer.appendChild(barElement);
            });
        } else {
            barMetricsContainer.innerHTML = '<p class="text-slate-400">No emotion breakdown available</p>';
        }
    }

    /**
     * Show error message to user
     */
    function showError(message) {
        loadingState.classList.add('hidden');
        resultState.classList.add('hidden');
        welcomeState.classList.remove('hidden');

        alert(`Error: ${message}`);
        console.error('Error:', message);
    }
});

