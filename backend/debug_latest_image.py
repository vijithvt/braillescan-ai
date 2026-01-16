import cv2
import numpy as np
import base64
from services.braille_service import BrailleService
import os

def test_user_image():
    # Updating to the LATEST uploaded image path from meta
    image_path = "C:/Users/vijith.v/.gemini/antigravity/brain/e8a522cc-54a1-4bcb-b3ec-85723498cac9/uploaded_image_1768394374595.png"
    if not os.path.exists(image_path):
        print(f"File not found: {image_path}")
        return

    with open(image_path, "rb") as f:
        b64_img = base64.b64encode(f.read()).decode('utf-8')
    
    print(f"Processing user image: {image_path}")
    
    try:
        response = BrailleService.process_images([b64_img], "en")
        print("\n--- Test Results ---")
        print(f"Recognized Text: '{response.merged_text}'")
        print(f"Confidence: {response.confidence}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_user_image()
