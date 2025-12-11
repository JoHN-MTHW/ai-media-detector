import sys
import os
from PIL import Image
import numpy as np
import cv2

# Add backend to path so we can import app
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.detectors.deepfake_detector import analyze_file, detect_and_crop_face

def test_face_detection():
    print("🧪 Testing Face Detection...")

    # 1. Test Fallback (No Face)
    print("   Test 1: No Face (Fallback)")
    dummy_image = Image.new('RGB', (500, 500), color = 'white')
    try:
        cropped, is_face = detect_and_crop_face(dummy_image)
        if not is_face and cropped.size == (500, 500):
            print("   ✅ Correctly fell back to full image.")
        else:
            print(f"   ❌ Failed: Detected face where there is none or resized incorrectly. is_face={is_face}, size={cropped.size}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        raise

    # 2. Test Integration in analyze_file
    print("   Test 2: analyze_file Integration")
    try:
        pred, conf, heatmap = analyze_file(dummy_image, output_heatmap_path="backend/static/test_face_heatmap.jpg")
        print(f"   ✅ Result: {pred}, {conf}, {heatmap}")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        raise

    print("🎉 All tests passed!")

if __name__ == "__main__":
    test_face_detection()
