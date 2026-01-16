import cv2
import numpy as np
import base64
from services.braille_service import BrailleService
from services.image_service import ImageService
import os

def debug_visual():
    image_path = "C:/Users/vijith.v/.gemini/antigravity/brain/e8a522cc-54a1-4bcb-b3ec-85723498cac9/uploaded_image_1768394374595.png"
    image = cv2.imread(image_path)
    processed = ImageService.preprocess(image)
    
    contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    img_mean = np.mean(gray)
    print(f"Overall Image Mean: {img_mean:.2f}")
    
    debug_img = image.copy()
    
    dots_found = 0
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if 2 < area < 10000:
            perimeter = cv2.arcLength(cnt, True)
            if perimeter == 0: continue
            circularity = 4 * np.pi * area / (perimeter * perimeter)
            hull = cv2.convexHull(cnt)
            hull_area = cv2.contourArea(hull)
            solidity = float(area) / hull_area if hull_area > 0 else 0
            
            if circularity > 0.3 and solidity > 0.7:
                mask = np.zeros(gray.shape, np.uint8)
                cv2.drawContours(mask, [cnt], -1, 255, -1)
                mean_val, std_val = cv2.meanStdDev(gray, mask=mask)
                mean_val = mean_val[0][0]
                std_val = std_val[0][0]
                
                print(f"Contour: Area={area:.1f}, Circ={circularity:.2f}, Solid={solidity:.2f}, Mean={mean_val:.1f}, Std={std_val:.1f}")
                
                # Draw ALL candidates in YELLOW
                cv2.drawContours(debug_img, [cnt], -1, (0, 255, 255), 2)
                
                if std_val < 50 and abs(mean_val - img_mean) > 30: 
                    # Draw ACCEPTED in GREEN
                    cv2.drawContours(debug_img, [cnt], -1, (0, 255, 0), 2)
                    dots_found += 1
                else:
                    # Draw REJECTED (Hollow/Noisy) in RED
                    cv2.drawContours(debug_img, [cnt], -1, (0, 0, 255), 2)

    cv2.imwrite("visual_debug.png", debug_img)
    print(f"Total Dots Found: {dots_found}")
    print("Saved visual_debug.png")

if __name__ == "__main__":
    debug_visual()
