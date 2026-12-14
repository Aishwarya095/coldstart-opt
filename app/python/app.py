import signal
import sys
import cv2
import numpy as np
from flask import Flask, request, render_template_string, send_file
from io import BytesIO

app = Flask(__name__)

# Basic HTML page for uploading image
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Serverless Image Resizer</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f172a, #1e293b);
            color: #f8fafc;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
        }
        .container {
            background: rgba(30, 41, 59, 0.7);
            backdrop-filter: blur(10px);
            padding: 2.5rem;
            border-radius: 1rem;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
            border: 1px solid rgba(255,255,255,0.1);
            text-align: center;
            max-width: 450px;
            width: 100%;
        }
        h1 {
            color: #38bdf8;
            margin-bottom: 0.5rem;
            font-size: 1.8rem;
        }
        p {
            color: #94a3b8;
            font-size: 0.95rem;
            margin-bottom: 2rem;
        }
        .upload-area {
            border: 2px dashed #38bdf8;
            padding: 2rem;
            border-radius: 0.5rem;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-bottom: 1.5rem;
        }
        .upload-area:hover {
            background: rgba(56, 189, 248, 0.1);
        }
        input[type="file"] {
            display: none;
        }
        label {
            display: block;
            font-weight: 600;
            color: #e2e8f0;
            cursor: pointer;
        }
        .btn {
            background: #0284c7;
            color: #fff;
            border: none;
            padding: 0.75rem 1.5rem;
            font-size: 1rem;
            font-weight: 600;
            border-radius: 0.375rem;
            cursor: pointer;
            width: 100%;
            transition: background 0.2s;
        }
        .btn:hover {
            background: #0369a1;
        }
        #file-name {
            margin-top: 10px;
            font-size: 0.85rem;
            color: #38bdf8;
            word-break: break-all;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Image Resizer</h1>
        <p>Knative Serverless OpenCV Processing Demo</p>
        
        <form action="/resize" method="post" enctype="multipart/form-data">
            <div class="upload-area" onclick="document.getElementById('file-input').click()">
                <input id="file-input" type="file" name="image" accept="image/*" required onchange="showFilename(this)" />
                <label id="upload-label">Click to Select Image</label>
                <div id="file-name"></div>
            </div>
            <button type="submit" class="btn">Resize Image (50% scale)</button>
        </form>
    </div>

    <script>
        function showFilename(input) {
            const fileName = input.files[0] ? input.files[0].name : '';
            document.getElementById('file-name').innerText = "Selected: " + fileName;
            document.getElementById('upload-label').innerText = "Change Image";
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/resize', methods=['POST'])
def resize():
    if 'image' not in request.files:
        return "No image uploaded", 400
        
    file = request.files['image']
    if file.filename == '':
        return "No image selected", 400
        
    try:
        # Read image bytes into numpy and decode using OpenCV
        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if img is None:
            return "Invalid image format", 400
            
        # Get dimensions
        height, width = img.shape[:2]
        
        # Resize to 50% using OpenCV
        new_width = int(width * 0.5)
        new_height = int(height * 0.5)
        resized_img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        # Encode back to JPEG
        _, img_encoded = cv2.imencode('.jpg', resized_img)
        
        # Convert to bytes stream
        output = BytesIO(img_encoded.tobytes())
        
        return send_file(output, mimetype='image/jpeg', as_attachment=True, download_name='resized_' + file.filename)
        
    except Exception as e:
        return f"Error processing image: {str(e)}", 500

def handle_sigterm(signum, frame):
    print("SIGTERM received, exiting cleanly...")
    sys.exit(0)

if __name__ == '__main__':
    # Register the SIGTERM handler
    signal.signal(signal.SIGTERM, handle_sigterm)
    app.run(host='0.0.0.0', port=8080)
