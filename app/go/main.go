package main

import (
	"bytes"
	"fmt"
	"image"
	_ "image/gif"
	"image/jpeg"
	_ "image/png"
	"io"
	"log"
	"net/http"
)

func resizeHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != "POST" {
		http.Error(w, "Only POST is supported", http.StatusMethodNotAllowed)
		return
	}

	// Parse multipart form (10 MB limit)
	err := r.ParseMultipartForm(10 << 20)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}

	file, _, err := r.FormFile("image")
	if err != nil {
		http.Error(w, "Image file is required", http.StatusBadRequest)
		return
	}
	defer file.Close()

	// Decode the uploaded image
	img, _, err := image.Decode(file)
	if err != nil {
		http.Error(w, "Failed to decode image: "+err.Error(), http.StatusBadRequest)
		return
	}

	bounds := img.Bounds()
	width := bounds.Dx()
	height := bounds.Dy()

	// Calculate 50% downscaled dimensions
	newWidth := width / 2
	newHeight := height / 2

	// Create a new image canvas
	resizedImg := image.NewRGBA(image.Rect(0, 0, newWidth, newHeight))

	// Fast Nearest-Neighbor resizing (zero dependencies, low CPU overhead)
	for y := 0; y < newHeight; y++ {
		for x := 0; x < newWidth; x++ {
			origX := x * 2
			origY := y * 2
			resizedImg.Set(x, y, img.At(origX, origY))
		}
	}

	// Encode back to JPEG format
	var buf bytes.Buffer
	err = jpeg.Encode(&buf, resizedImg, nil)
	if err != nil {
		http.Error(w, "Failed to encode image: "+err.Error(), http.StatusInternalServerError)
		return
	}

	// Send back the resized image
	w.Header().Set("Content-Type", "image/jpeg")
	w.Header().Set("Content-Disposition", "attachment; filename=resized_go.jpg")
	_, err = io.Copy(w, &buf)
	if err != nil {
		log.Printf("Error sending response: %v", err)
	}
}

const htmlTemplate = `<!DOCTYPE html>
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
        <p>Knative Go Runtime Performance Test</p>
        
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
</html>`

func homeHandler(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "text/html")
	fmt.Fprint(w, htmlTemplate)
}

func main() {
	http.HandleFunc("/", homeHandler)
	http.HandleFunc("/resize", resizeHandler)
	log.Printf("Go Serverless App starting on port 8080...")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
