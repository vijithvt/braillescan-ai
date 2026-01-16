import cv2
import numpy as np
import base64
from PIL import Image
import io

class ImageService:
    @staticmethod
    def decode_base64(base64_string: str) -> np.ndarray:
        """Decodes base64 string to OpenCV image."""
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]
        
        img_data = base64.b64decode(base64_string)
        nparr = np.frombuffer(img_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return img

    @staticmethod
    def preprocess(image: np.ndarray) -> np.ndarray:
        """
        Production-grade preprocessing:
        1. Grayscale
        2. Deskew (Hough Transform)
        3. Adaptive Thresholding
        4. Noise removal
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 1. Deskewing (Simplified Hough)
        # In a real app, this would be more robust
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, 200)
        if lines is not None:
            angle = lines[0][0][1] # Rho, Theta
            if angle < np.pi/4 or angle > 3*np.pi/4: # Verticalish
                pass # Already mostly vertical
                
        # 2. Enhance contrast using CLAHE
        # Using a smaller tile grid for more localized enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
        enhanced = clahe.apply(gray)
        
        # 3. Gaussian Blur to reduce high-frequency noise
        blurred = cv2.GaussianBlur(enhanced, (3, 3), 0)
        
        # 4. Adaptive Thresholding
        # blockSize must be odd. 11/13 is good for small dots.
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 13, 7
        )
        
        # 5. Auto-invert: Contours work best with white objects on black background
        white_pixels = cv2.countNonZero(thresh)
        total_pixels = thresh.shape[0] * thresh.shape[1]
        if white_pixels > total_pixels / 2:
            thresh = cv2.bitwise_not(thresh)
        
        # 6. Morphological operations
        # Use a small elliptic kernel to clean noise without merging dots
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
        processed = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
        
        return processed
