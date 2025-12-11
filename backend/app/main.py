from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import logging
from app.detectors.deepfake_detector import analyze_file, analyze_video_file  # Import your detector
from fastapi.staticfiles import StaticFiles

# Initialize app
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configure logging
logging.basicConfig(level=logging.INFO)

# CORS settings (customize in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://your-frontend.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure temp directory exists
os.makedirs("temp", exist_ok=True)

# Home route
@app.get("/")
def home():
    return {"message": "AI Media Detector Backend is Running!"}


# Analyze Image
@app.post("/analyze/image/")
async def analyze_image(file: UploadFile = File(...)):
    try:
        file_path = f"temp/{file.filename}"
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        logging.info(f"Received image: {file.filename}")

        # 🔍 DEBUG
        print(f"📂 File saved at: {file_path}")

        prediction, confidence, heatmap_url = analyze_file(file_path)

        print("🔍 Returned:", prediction, confidence, heatmap_url)

        os.remove(file_path)
        return {
            "prediction": prediction,
            "confidence": confidence,
            "heatmap": heatmap_url
        }

    except Exception as e:
        logging.error(f"Error processing image: {e}")
        raise HTTPException(status_code=500, detail="Error processing image")



# Analyze Video
@app.post("/analyze/video/")
async def analyze_video(file: UploadFile = File(...)):
    try:
        file_path = f"temp/{file.filename}"
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())

        logging.info(f"Received video: {file.filename}")
        result = analyze_video_file(file_path)

        os.remove(file_path)  # Clean up
        return result

    except Exception as e:
        logging.error(f"Error processing video: {e}")
        raise HTTPException(status_code=500, detail="Error processing video")
