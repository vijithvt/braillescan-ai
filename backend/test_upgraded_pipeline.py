import cv2
import numpy as np
import os
from services.braille_service import BrailleService
from services.image_service import ImageService
import base64

def generate_synthetic_braille(text: str):
    """Generates a synthetic Braille image for testing."""
    lookup = {
        'a': 1, 'b': 3, 'c': 9, 'd': 25, 'e': 17,
        'f': 11, 'g': 27, 'h': 19, 'i': 10, 'j': 26,
        'k': 5, 'l': 7
    }
    
    margin = 50
    dot_radius = 5
    spacing = 30
    cell_gap = 90
    
    img = np.ones((200, 1200, 3), dtype=np.uint8) * 255
    
    for i, char in enumerate(text):
        if char not in lookup: continue
        pattern = lookup[char]
        
        x_base = margin + i * cell_gap
        y_base = margin
        
        # 1 4
        # 2 5
        # 3 6
        positions = [
            (0, 0), (0, spacing), (0, spacing*2),
            (spacing, 0), (spacing, spacing), (spacing, spacing*2)
        ]
        
        for bit in range(6):
            if (pattern >> bit) & 1:
                cv2.circle(img, (x_base + positions[bit][0], y_base + positions[bit][1]), dot_radius, (0, 0, 0), -1)
    
    return img

def test_pipeline():
    print("Generating Synthetic 'abcdefghijkl'...")
    img = generate_synthetic_braille("abcdefghijkl")
    _, buffer = cv2.imencode('.png', img)
    b64_img = base64.b64encode(buffer).decode('utf-8')
    
    print("Processing with upgraded pipeline...")
    response = BrailleService.process_images([b64_img], "en")
    
    print("\n--- Test Results ---")
    print(f"Recognized: '{response.merged_text}'")
    print(f"Confidence: {response.confidence}")
    
    # Check if debug image was created
    if os.path.exists("files/debug/page_1.png"):
        print("SUCCESS: Debug overlay generated at files/debug/page_1.png")
    
    if response.merged_text == "abcdefghijkl":
        print("SUCCESS: Recognition matches expectation.")
    else:
        print(f"FAILURE: Expected 'abcdefghijkl', got '{response.merged_text}'")

if __name__ == "__main__":
    test_pipeline()
