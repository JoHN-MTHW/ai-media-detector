# AI Media Detector

## Overview
AI Media Detector is a comprehensive solution designed to identify AI-generated media, specifically deepfakes. It leverages deep learning models (ResNet18) to analyze images and videos, providing confidence scores and visual heatmaps to highlight manipulated regions.

## Features
- **Deepfake Detection**: Analyzes images and video frames to detect AI-generated content.
- **Visual Explainability**: Generates Grad-CAM heatmaps to visualize which parts of the image influenced the model's decision.
- **Face Detection**: Automatically detects and analyzes faces within media.
- **Video Analysis**: Processes video files frame-by-frame (sampling) to provide a summary of authenticity.

## Tech Stack
### Backend
- **Python**: Core logic.
- **FastAPI**: Web framework for high-performance APIs.
- **PyTorch**: Deep learning framework for model inference.
- **OpenCV**: Image and video processing.
- **Grad-CAM**: Visual explanations for deep networks.

### Frontend
- **React**: UI library.
- **Vite**: Build tool and dev server.
- **TailwindCSS**: Utility-first CSS framework for styling.

## Setup & and Installation

### Prerequisites
- Python 3.8+
- Node.js 16+

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## License
[MIT](LICENSE)
