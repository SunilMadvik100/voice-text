document.addEventListener('DOMContentLoaded', () => {
    // --- Elements ---
    // Tabs
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    // Upload Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const removeFileBtn = document.getElementById('remove-file-btn');
    
    // Record Elements
    const startRecordBtn = document.getElementById('start-record-btn');
    const stopRecordBtn = document.getElementById('stop-record-btn');
    const recordingTimer = document.getElementById('recording-timer');
    const recordingPulse = document.getElementById('recording-pulse');
    const mainMicIcon = document.getElementById('main-mic-icon');
    
    // Shared Controls
    const modelSelect = document.getElementById('model-select');
    const languageSelect = document.getElementById('language-select');
    const transcribeBtn = document.getElementById('transcribe-btn');
    
    // State Sections
    const mainCard = document.querySelector('.upload-section');
    const processingState = document.getElementById('processing-state');
    const resultSection = document.getElementById('result-section');
    
    // Result Elements
    const transcriptText = document.getElementById('transcript-text');
    const badgeLang = document.getElementById('badge-lang');
    const badgeTime = document.getElementById('badge-time');
    const statWords = document.getElementById('stat-words');
    const statChars = document.getElementById('stat-chars');
    const copyBtn = document.getElementById('copy-btn');
    const downloadBtn = document.getElementById('download-btn');
    const clearBtn = document.getElementById('clear-btn');
    const toast = document.getElementById('toast');

    // --- State ---
    let currentFile = null;
    let mediaRecorder = null;
    let audioChunks = [];
    let timerInterval = null;
    let secondsRecorded = 0;
    
    // --- Toast Notification ---
    function showToast(message, duration = 3000) {
        toast.textContent = message;
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('show'), 10);
        
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.classList.add('hidden'), 300);
        }, duration);
    }

    // --- Tab Switching ---
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(btn.dataset.target).classList.add('active');
            
            // Reset state on tab switch
            if(mediaRecorder && mediaRecorder.state === 'recording') {
                stopRecording();
            }
            updateTranscribeButton();
        });
    });

    // --- File Upload Logic ---
    function handleFile(file) {
        if (!file) return;
        
        const validTypes = ['audio/wav', 'audio/mpeg', 'audio/mp3', 'audio/mp4', 'audio/x-m4a', 'audio/ogg', 'audio/webm'];
        const ext = file.name.split('.').pop().toLowerCase();
        const validExts = ['wav', 'mp3', 'm4a', 'ogg', 'webm'];
        
        if (!validExts.includes(ext) && !validTypes.includes(file.type)) {
            showToast('Invalid file format. Please upload a valid audio file.');
            return;
        }

        if (file.size > 50 * 1024 * 1024) {
            showToast('File size exceeds 50MB limit.');
            return;
        }

        currentFile = file;
        fileName.textContent = file.name;
        dropZone.classList.add('hidden');
        fileInfo.classList.remove('hidden');
        updateTranscribeButton();
    }

    // Drag and Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    // File Input
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

    // Remove File
    removeFileBtn.addEventListener('click', () => {
        currentFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        dropZone.classList.remove('hidden');
        updateTranscribeButton();
    });

    // --- Recording Logic ---
    function formatTime(seconds) {
        const m = Math.floor(seconds / 60).toString().padStart(2, '0');
        const s = (seconds % 60).toString().padStart(2, '0');
        return `${m}:${s}`;
    }

    async function startRecording() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];

            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunks.push(event.data);
                }
            };

            mediaRecorder.onstop = () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                // We create a File object from the blob to act just like an uploaded file
                currentFile = new File([audioBlob], `Recording_${new Date().getTime()}.webm`, { type: 'audio/webm' });
                
                // Stop all tracks to release mic
                stream.getTracks().forEach(track => track.stop());
                
                showToast('Recording complete. Ready to transcribe.');
                updateTranscribeButton();
                
                // Reset UI
                startRecordBtn.classList.remove('hidden');
                stopRecordBtn.classList.add('hidden');
                recordingPulse.classList.add('hidden');
                mainMicIcon.style.color = 'var(--text-main)';
            };

            mediaRecorder.start();
            secondsRecorded = 0;
            recordingTimer.textContent = '00:00';
            
            // UI Updates
            startRecordBtn.classList.add('hidden');
            stopRecordBtn.classList.remove('hidden');
            recordingPulse.classList.remove('hidden');
            mainMicIcon.style.color = 'var(--danger)';
            
            timerInterval = setInterval(() => {
                secondsRecorded++;
                recordingTimer.textContent = formatTime(secondsRecorded);
            }, 1000);

            // Disable transcribe button while recording
            currentFile = null;
            updateTranscribeButton();

        } catch (err) {
            console.error('Microphone access error:', err);
            showToast('Could not access microphone. Please ensure permissions are granted.');
        }
    }

    function stopRecording() {
        if (mediaRecorder && mediaRecorder.state === 'recording') {
            mediaRecorder.stop();
            clearInterval(timerInterval);
        }
    }

    startRecordBtn.addEventListener('click', startRecording);
    stopRecordBtn.addEventListener('click', stopRecording);


    // --- Transcription Execution ---
    function updateTranscribeButton() {
        if (currentFile) {
            transcribeBtn.removeAttribute('disabled');
        } else {
            transcribeBtn.setAttribute('disabled', 'true');
        }
    }

    transcribeBtn.addEventListener('click', async () => {
        if (!currentFile) return;

        // UI transitions
        mainCard.classList.add('hidden');
        processingState.classList.remove('hidden');

        const formData = new FormData();
        formData.append('file', currentFile);
        
        const lang = languageSelect.value;
        if (lang) {
            formData.append('language', lang);
        }

        const model = modelSelect.value;
        if (model) {
            formData.append('model_type', model);
        }

        try {
            const response = await fetch('/api/transcribe', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Transcription failed');
            }

            const data = await response.json();
            displayResult(data);

        } catch (error) {
            console.error('Transcription Error:', error);
            showToast(error.message || 'An error occurred during transcription.');
            // Revert UI
            processingState.classList.add('hidden');
            mainCard.classList.remove('hidden');
        }
    });

    // --- Results Handling ---
    const languageNames = new Intl.DisplayNames(['en'], { type: 'language' });

    function displayResult(data) {
        processingState.classList.add('hidden');
        resultSection.classList.remove('hidden');

        // Text
        transcriptText.textContent = data.transcript || "[No speech detected]";
        
        // Badges
        try {
            badgeLang.textContent = `Language: ${languageNames.of(data.language)}`;
        } catch(e) {
            badgeLang.textContent = `Language: ${data.language}`;
        }
        badgeTime.textContent = `Time: ${data.duration.toFixed(1)}s`;

        // Stats
        const words = data.transcript.trim().split(/\s+/).filter(w => w.length > 0).length;
        const chars = data.transcript.length;
        statWords.textContent = `${words} word${words !== 1 ? 's' : ''}`;
        statChars.textContent = `${chars} character${chars !== 1 ? 's' : ''}`;
        
        showToast('Transcription completed successfully!');
    }

    // Actions
    copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(transcriptText.textContent).then(() => {
            showToast('Copied to clipboard!');
            copyBtn.innerHTML = '<span class="material-symbols-rounded">check</span> Copied';
            setTimeout(() => {
                copyBtn.innerHTML = '<span class="material-symbols-rounded">content_copy</span> Copy Text';
            }, 2000);
        }).catch(() => {
            showToast('Failed to copy text.');
        });
    });

    downloadBtn.addEventListener('click', () => {
        const text = transcriptText.textContent;
        const blob = new Blob([text], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Transcript_${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    });

    clearBtn.addEventListener('click', () => {
        // Reset State
        currentFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        dropZone.classList.remove('hidden');
        recordingTimer.textContent = '00:00';
        updateTranscribeButton();
        
        // Reset UI Sections
        resultSection.classList.add('hidden');
        mainCard.classList.remove('hidden');
    });
});
