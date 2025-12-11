import torch
import torch.nn as nn
import torchvision.transforms as transforms
from torchvision.models import resnet18, ResNet18_Weights
from PIL import Image
import os
import cv2
import numpy as np

from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import BinaryClassifierOutputTarget

# Load pretrained ResNet18
weights = ResNet18_Weights.DEFAULT
model = resnet18(weights=weights)
model.fc = nn.Linear(model.fc.in_features, 1)
model.eval()

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(DEVICE)

# Load Face Detector (Haar Cascade)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Preprocessing
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

def detect_and_crop_face(image_input):
    """
    Detects the largest face in the image and returns the cropped PIL Image.
    If no face is detected, returns the original image.
    Args:
        image_input: str (file path) or PIL.Image.Image object
    Returns:
        cropped_image: PIL.Image.Image (RGB)
        is_face_detected: bool
    """
    # Convert to CV2 image (BGR)
    if isinstance(image_input, str):
        cv_image = cv2.imread(image_input)
    elif isinstance(image_input, Image.Image):
        cv_image = cv2.cvtColor(np.array(image_input), cv2.COLOR_RGB2BGR)
    elif isinstance(image_input, np.ndarray):
        cv_image = image_input
    else:
        raise ValueError("Unsupported image input type")

    if cv_image is None:
        raise ValueError("Could not load image")

    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    if len(faces) > 0:
        # Find the largest face
        largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
        x, y, w, h = largest_face
        
        # Add some padding
        padding = int(0.1 * w)
        h_img, w_img, _ = cv_image.shape
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(w_img - x, w + 2 * padding)
        h = min(h_img - y, h + 2 * padding)

        cropped_cv_image = cv_image[y:y+h, x:x+w]
        cropped_pil_image = Image.fromarray(cv2.cvtColor(cropped_cv_image, cv2.COLOR_BGR2RGB))
        return cropped_pil_image, True
    
    # No face detected, return original as PIL
    if isinstance(image_input, str):
        return Image.open(image_input).convert("RGB"), False
    elif isinstance(image_input, Image.Image):
        return image_input.convert("RGB"), False
    elif isinstance(image_input, np.ndarray):
        return Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB)), False


def preprocess_image(image_input):
    """
    Preprocesses an image for the model.
    Args:
        image_input: str (file path) or PIL.Image.Image object
    Returns:
        image: PIL.Image.Image (RGB)
        input_tensor: torch.Tensor
    """
    if isinstance(image_input, str):
        image = Image.open(image_input).convert("RGB")
    elif isinstance(image_input, Image.Image):
        image = image_input.convert("RGB")
    elif isinstance(image_input, np.ndarray):
         image = Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB))
    else:
        raise ValueError("Unsupported image input type")

    input_tensor = transform(image).unsqueeze(0).to(DEVICE)
    return image, input_tensor

def generate_heatmap(image_input, input_tensor, output_path="static/heatmap.jpeg"):
    """
    Generates a GradCAM heatmap.
    Args:
        image_input: str (file path) or PIL.Image.Image object
    """
    target_layers = [model.layer4[-1]]  # Works for ResNet18
    targets = [BinaryClassifierOutputTarget(0)]  # Doesn't matter for binary

    with GradCAM(model=model, target_layers=target_layers) as cam:
        grayscale_cam = cam(input_tensor=input_tensor, targets=targets)[0]

    # Prepare background image for visualization
    if isinstance(image_input, str):
        bg_image = Image.open(image_input).convert("RGB")
    elif isinstance(image_input, Image.Image):
        bg_image = image_input.convert("RGB")
    elif isinstance(image_input, np.ndarray):
         bg_image = Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB))
    else:
        raise ValueError("Unsupported image input type")
    
    bg_image = np.array(bg_image.resize((224, 224))).astype(np.float32) / 255.0
    
    visualization = show_cam_on_image(bg_image, grayscale_cam, use_rgb=True)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cv2.imwrite(output_path, cv2.cvtColor(visualization, cv2.COLOR_RGB2BGR))

    return f"http://localhost:8000/{output_path}"


def analyze_file(image_input, output_heatmap_path="static/heatmap.jpeg"):
    """
    Analyzes a single image file or object.
    Args:
        image_input: str (file path) or PIL.Image.Image object
    """
    try:
        # Detect and crop face
        processed_image, is_face = detect_and_crop_face(image_input)
        
        if is_face:
            print("👤 Face detected! Analyzing cropped face.")
        else:
            print("⚠️ No face detected. Analyzing full image.")

        image, img_tensor = preprocess_image(processed_image)

        with torch.no_grad():
            output = model(img_tensor)
            confidence = torch.sigmoid(output).item()

        prediction = "AI-generated" if confidence > 0.8 else "Real"
        heatmap_url = generate_heatmap(processed_image, img_tensor, output_path=output_heatmap_path)

        return prediction, round(confidence, 4), heatmap_url

    except Exception as e:
        print("❌ Error analyzing file:", e)
        return "Error", 0.0, ""


def summarize_results(frames):
    total = len(frames)
    if total == 0:
        return {"total_frames": 0, "ai_frames": 0, "ai_ratio": 0}
        
    ai_count = sum(1 for f in frames if f["prediction"] == "AI-generated")
    return {
        "total_frames": total,
        "ai_frames": ai_count,
        "ai_ratio": round(ai_count / total, 2)
    }

def analyze_video_file(video_path):
    cap = cv2.VideoCapture(video_path)
    results = []
    frame_count = 0

    os.makedirs("static/heatmaps", exist_ok=True)

    print(f"➡️ Processing video: {video_path}")

    while True:
        ret, frame = cap.read()
        if not ret or frame_count >= 10: # Limit to 10 frames for demo/performance
            break

        # Convert BGR (OpenCV) to RGB (PIL)
        pil_image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        heatmap_path = f"static/heatmaps/frame_{frame_count}.jpg"
        
        # Pass PIL image directly - NO DISK WRITE for input frame!
        prediction, confidence, _ = analyze_file(
            pil_image,
            output_heatmap_path=heatmap_path
        )

        results.append({
            "frame": frame_count,
            "prediction": prediction,
            "confidence": confidence,
            "heatmap_url": f"http://localhost:8000/{heatmap_path}"
        })

        frame_count += 1

    cap.release()
    summary = summarize_results(results)
    print(f"✅ Video processing complete. Processed {frame_count} frames.")

    return {
        "summary": summary,
        "frames": results
    }
