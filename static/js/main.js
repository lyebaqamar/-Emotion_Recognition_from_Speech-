document.addEventListener('DOMContentLoaded', () => {
    // UI Elements Selector Mapping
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

    // Emoji Mapping Config Array
    const emojiMap = {
        'Neutral': '😐', 'Calm': '😌', 'Happy': '😊', 'Sad': '😢', 
        'Angry': '😡', 'Fearful': '😨', 'Disgust': '🤢', 'Surprised': '😲'
    };

    let mediaRecorder;
    let audioChunks = [];
    let isRecording = false;
    let timerInterval;

    // Trigger File Dialog Window
    dropZone.addEventListener('click', () => audioFileInput.click());
    
    audioFileInput.addEventListener('change', (e) => {
        if(e.target.files.length > 0) uploadPayloadFile(e.target.files[0]);
    });

    // Drag and Drop Pipeline Handlers
    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('border-purple-500'); });
    dropZone.addEventListener('dragleave', () => dropZone.classList.remove('border-purple-500'));
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('border-purple-500');
        if(e.dataTransfer.files.length > 0) uploadPayloadFile(e.dataTransfer.files[0]);
    });

    // Microphone Hardware Capture Controller
    micBtn.addEventListener('click', async () => {
        if (!isRecording) {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                audioChunks = [];
                mediaRecorder = new MediaRecorder(stream);
                
                mediaRecorder.ondataavailable = (e) => audioChunks.push(e.dataStream || e.data);
                mediaRecorder.onstop = () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                    const file = new File([audioBlob], "recorded_voice_stream.wav", { type: "audio/wav" });
                    uploadPayloadFile(file);
                };

                // Initialize Recording
                mediaRecorder.start();
                isRecording = true;
                toggleMicUI(true);
                
                // Set fixed 2.5 second recording runtime ceiling to match input feature shape bounds
                let durationCounter = 0;
                timerInterval = setInterval(() => {
                    durationCounter += 0.5;
                    recordingTimer.innerText = `00:${durationCounter < 10 ? '0':''}${Math.floor(durationCounter)} / 00:02`;
                    if (durationCounter >= 2.5) {
                        stopRecordingSequence();
                    }
                }, 500);

            } catch (err) {
                alert('Hardware Communication Token Denied: Unable to capture local system micro-array.');
                console.error(err);
            }
        } else {
            stopRecordingSequence();
        }
    });

    function stopRecordingSequence() {
        if(mediaRecorder && isRecording) {
            mediaRecorder.stop();
            mediaRecorder.stream.getTracks().forEach(track => track.stop()); // Kill hardware light indicators
            isRecording = false;
            clearInterval(timerInterval);
            toggleMicUI(false);
        }
    }

    function toggleMicUI(active) {
        if(active) {
            micBtn.classList.replace('bg-indigo-600', 'bg-rose-600');
            micIcon.className = 'fa-solid fa-stop text-2xl text-white';
            micStatus.innerText = 'Streaming high-resolution frame data live...';
            recordingTimer.classList.remove('hidden');
        } else {
            micBtn.classList.replace('bg-rose-600', 'bg-indigo-600');
            micIcon.className = 'fa-solid fa-microphone text-2xl text-white';
            micStatus.innerText = 'Click to capture local live speech';
            recordingTimer.classList.add('hidden');
        }
    }

    // Direct AJAX Request Pipeline Processing
    async function uploadPayloadFile(file) {
        // Toggle view states to spinner loop
        welcomeState.classList.add('hidden');
        resultState.classList.add('hidden');
        loadingState.classList.remove('hidden');
        displayContainer.className = "lg:col-span-2 glass-panel rounded-2xl p-8 flex flex-col justify-between transition-all duration-500 border border-slate-800/50";

        const formData = new FormData();
        formData.append('audio', file);

        try {
            const response = await fetch('/api/predict', { method: 'POST', body: formData });
            if (!response.ok) throw new Error('API Endpoint processing fault.');
            
            const payloadData = await response.json();
            renderInferenceResults(payloadData);
        } catch (error) {
            console.error(error);
            loadingState.classList.add('hidden');
            welcomeState.classList.remove('hidden');
            alert('Core Process Exception: Failed to decode target speech sequence data.');
        }
    }

    function renderInferenceResults(data) {
        loadingState.classList.add('hidden');
        resultState.classList.remove('hidden');

        // Apply customized glow style dynamically based on dominant detected state
        displayContainer.className = `lg:col-span-2 glass-panel rounded-2xl p-8 flex flex-col justify-between transition-all duration-500 border emotion-glow-${data.dominant_emotion || 'Happy'}`;

        // Header Update Logic
        dominantEmoji.innerText = emojiMap[data.dominant_emotion] || '😐';
        dominantLabel.innerText = data.dominant_emotion;
        confidenceMetric.innerText = `${data.confidence}%`;

        // Render Probability Bars Container
        barMetricsContainer.innerHTML = '';
        Object.entries(data.breakdown).forEach(([emotion, val]) => {
            const rowElement = document.createElement('div');
            rowElement.className = "space-y-1";
            rowElement.innerHTML = `
                <div class="flex justify-between text-xs font-mono">
                    <span class="text-slate-300 font-medium">${emotion}</span>
                    <span class="text-slate-400">${val}%</span>
                </div>
                <div class="w-full bg-slate-900 rounded-full h-2 overflow-hidden border border-slate-800/50">
                    <div class="bg-gradient-to-r from-indigo-500 to-purple-500 h-full rounded-full transition-all duration-1000" style="width: ${val}%"></div>
                </div>
            `;
            barMetricsContainer.appendChild(rowElement);
        });
    }
});
