class FaceCapture {
    constructor() {
        this.video = null;
        this.canvas = null;
        this.stream = null;
        this.logType = 'IN';
    }

    init() {
        this.setupUI();
    }

    setupUI() {
        const container = document.querySelector('.face-attendance-container');
        if (!container) return;

        container.innerHTML = `
            <h2>Face Recognition Attendance</h2>
            <div class="camera-container">
                <video id="camera-stream" autoplay playsinline></video>
                <button class="capture-button" id="capture-btn"></button>
            </div>
            <div class="controls" style="text-align: center; margin: 20px 0;">
                <label style="margin: 0 10px;">
                    <input type="radio" name="logType" value="IN" checked> Check In
                </label>
                <label style="margin: 0 10px;">
                    <input type="radio" name="logType" value="OUT"> Check Out
                </label>
            </div>
            <div id="result"></div>
        `;

        // Setup event listeners
        document.querySelectorAll('input[name="logType"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.logType = e.target.value;
            });
        });

        const captureBtn = document.getElementById('capture-btn');
        captureBtn.addEventListener('click', () => this.capturePhoto());

        this.video = document.getElementById('camera-stream');
        this.canvas = document.createElement('canvas');

        // Start camera
        this.startCamera();
    }

    async startCamera() {
        try {
            this.stream = await navigator.mediaDevices.getUserMedia({ 
                video: { facingMode: 'user' } 
            });
            this.video.srcObject = this.stream;
        } catch (error) {
            console.error('Error accessing camera:', error);
            document.getElementById('result').innerHTML = `
                <div class="attendance-error">
                    Error accessing camera. Please allow camera permissions and refresh.
                </div>
            `;
        }
    }

    capturePhoto() {
        const resultDiv = document.getElementById('result');
        resultDiv.innerHTML = '<div class="loading"></div> Processing...';

        this.canvas.width = this.video.videoWidth;
        this.canvas.height = this.video.videoHeight;
        this.canvas.getContext('2d').drawImage(this.video, 0, 0);

        const imageData = this.canvas.toDataURL('image/jpeg');

        // Send to Frappe API
        this.sendAttendance(imageData);
    }

    async sendAttendance(imageData) {
        try {
            const response = await fetch('/api/method/face_recognition_attendance.api.attendance_api.capture_attendance', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    image_data: imageData,
                    log_type: this.logType
                })
            });

            const data = await response.json();

            if (data.message && data.message.success) {
                document.getElementById('result').innerHTML = `
                    <div class="attendance-success">
                        <h3>${data.message.message}</h3>
                        <p>Time: ${data.message.log_time}</p>
                        <p>Confidence: ${data.message.confidence}%</p>
                    </div>
                `;
            } else {
                document.getElementById('result').innerHTML = `
                    <div class="attendance-error">
                        ${data.message.message || 'Face recognition failed'}
                    </div>
                `;
            }
        } catch (error) {
            console.error('Error:', error);
            document.getElementById('result').innerHTML = `
                <div class="attendance-error">
                    An error occurred. Please try again.
                </div>
            `;
        }
    }

    stopCamera() {
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const faceCapture = new FaceCapture();
    faceCapture.init();
});

