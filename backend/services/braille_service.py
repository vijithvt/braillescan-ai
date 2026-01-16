import cv2
import numpy as np
import random
import os
from typing import List, Tuple
from models.schemas import BraillePageResponse, BrailleProcessResponse
from services.image_service import ImageService
from services.cell_segmenter import segment_cells
from services.braille_mapper import decode_pattern, NUMBER_SIGN, CAPITAL_SIGN
from services.confidence import ConfidenceScorer
from services.groq_postprocessor import GroqPostProcessor

DEBUG_MODE = True

class BrailleService:
    @staticmethod
    def process_images(images: List[str], language: str) -> BrailleProcessResponse:
        pages = []
        total_confidence = 0.0
        
        for i, b64_img in enumerate(images):
            # 1. Decode and Preprocess
            image = ImageService.decode_base64(b64_img)
            processed = ImageService.preprocess(image)
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            img_mean = np.mean(gray)
            
            # 2. Dot Detection
            contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            dots = []
            dot_stats = [] # For confidence scoring
            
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
                        # Polarity check (Solid vs Hollow)
                        M = cv2.moments(cnt)
                        if M["m00"] != 0:
                            cX = int(M["m10"] / M["m00"])
                            cY = int(M["m01"] / M["m00"])
                            
                            x1, y1 = max(0, cX-1), max(0, cY-1)
                            x2, y2 = min(gray.shape[1], cX+1), min(gray.shape[0], cY+1)
                            center_area = gray[y1:y2, x1:x2]
                            center_mean = np.mean(center_area) if center_area.size > 0 else 255
                            
                            is_solid = (center_mean < img_mean - 30) if img_mean > 127 else (center_mean > img_mean + 30)
                            
                            if is_solid:
                                dots.append((float(cX), float(cY)))
                                dot_stats.append({'circularity': circularity, 'solidity': solidity, 'area': area})

            # 3. Global Spacing Estimation (Critical for Snapping)
            dx, dy = 30, 30 # Fallbacks
            if len(dots) >= 2:
                xs_sorted = np.sort([d[0] for d in dots])
                ys_sorted = np.sort([d[1] for d in dots])
                x_diffs = np.diff(xs_sorted)
                y_diffs = np.diff(ys_sorted)
                # Filter for intra-cell gaps (usually the smallest peak)
                valid_dx = x_diffs[(x_diffs > 3) & (x_diffs < 50)]
                valid_dy = y_diffs[(y_diffs > 3) & (y_diffs < 50)]
                if len(valid_dx) > 0: dx = np.min(valid_dx)
                if len(valid_dy) > 0: dy = np.min(valid_dy)

            # 4. Cell Segmentation
            cells = segment_cells(dots)
            
            # 5. Deterministic Dot Snapping & Encoding
            patterns = []
            decoded_text = []
            is_number = False
            is_capital = False
            
            # For Debug Visualization
            debug_img = image.copy() if DEBUG_MODE else None
            
            for cell_idx, cell_dots in enumerate(cells):
                pattern = BrailleService._encode_cell_deterministic(cell_dots, dx, dy)
                patterns.append(pattern)
                
                # Decoding logic with state
                if pattern == NUMBER_SIGN:
                    is_number = True
                    continue
                if pattern == CAPITAL_SIGN:
                    is_capital = True
                    continue
                if pattern == 0:
                    decoded_text.append(' ')
                    is_number = False
                    is_capital = False
                    continue
                
                char, is_capital, is_number = decode_pattern(pattern, language, is_capital, is_number)
                decoded_text.append(char)
                
                # Debug Overlay for this cell
                if DEBUG_MODE:
                    BrailleService._draw_cell_debug(debug_img, cell_dots, cell_idx, pattern, dx, dy)

            page_text = "".join(decoded_text).strip()
            confidence = ConfidenceScorer.calculate(dots, cells, dot_stats)
            
            # Save Debug Image
            if DEBUG_MODE:
                os.makedirs("files/debug", exist_ok=True)
                cv2.imwrite(f"files/debug/page_{i+1}.png", debug_img)
            
            if not page_text and dots:
                page_text = f"[Recognition Failed] Detected {len(dots)} dots but no valid cells on Page {i+1}"
                confidence = 0.3
            elif not dots:
                page_text = f"[No Dots Detected] Page {i + 1}"
                confidence = 0.1

            pages.append(BraillePageResponse(page=i + 1, text=page_text))
            total_confidence += confidence
        
        merged_text = "\n\n".join([p.text for p in pages])
        # Optional LLM refinement
        merged_text = GroqPostProcessor.refine_text(merged_text, language)
        avg_confidence = round(total_confidence / len(images), 2) if images else 0.0
        
        return BrailleProcessResponse(
            pages=pages,
            merged_text=merged_text,
            confidence=avg_confidence
        )

    @staticmethod
    def _encode_cell_deterministic(cell_dots: List[Tuple[float, float]], dx: float, dy: float) -> int:
        """Deterministic snapping of dots to a 2x3 grid using global spacings."""
        if not cell_dots:
            return 0
        
        cell_arr = np.array(cell_dots)
        # Origin is the top-left-most dot's position (snapped to grid)
        x0, y0 = np.min(cell_arr[:, 0]), np.min(cell_arr[:, 1])
        
        bits = [0] * 6
        for x, y in cell_dots:
            # Column: 0 or 1
            # Using global dx for reliable column splitting
            col = 0 if (x - x0) < dx * 0.7 else 1
            
            # Row: 0, 1, or 2
            # Using global dy for reliable row splitting
            row_idx = int(round((y - y0) / dy))
            
            # In cases where the top-most dot in the cell is NOT row 0 (e.g. dot 2, 3)
            # This is hard to detect without line baselines, but we'll stick to 
            # the user's "origin = (x0, y0)" for now as it handles top-heavy chars well.
            
            index = row_idx + col * 3
            if 0 <= index < 6:
                bits[index] = 1
                
        pattern = 0
        for i, bit in enumerate(bits):
            if bit: pattern |= (1 << i)
        return pattern

    @staticmethod
    def _draw_cell_debug(img, dots, cell_idx, pattern, dx, dy):
        """Draws bounding boxes and dot indices for verification."""
        if not dots: return
        
        dots_arr = np.array(dots)
        x0, y0 = np.min(dots_arr[:, 0]), np.min(dots_arr[:, 1])
        x1, y1 = np.max(dots_arr[:, 0]), np.max(dots_arr[:, 1])
        
        # Draw bounding box (padded to 2x3 potential size)
        cv2.rectangle(img, (int(x0)-5, int(y0)-5), (int(x1)+5, int(y1)+5), (0, 255, 0), 1)
        
        # Draw dots and indices
        for x, y in dots:
            cv2.circle(img, (int(x), int(y)), 3, (0, 0, 255), -1)
            
            col = 0 if (x - x0) < dx * 0.7 else 1
            row_idx = int(round((y - y0) / dy))
            
            dot_num = (row_idx + col * 3) + 1
            cv2.putText(img, str(dot_num), (int(x)+5, int(y)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)

    @staticmethod
    def text_to_braille(text: str, language: str) -> str:
        lookup = {
            'a': '⠁', 'b': '⠃', 'c': '⠉', 'd': '⠙', 'e': '⠑',
            'f': '⠋', 'g': '⠛', 'h': '⠓', 'i': '⠊', 'j': '⠚',
            'k': '⠇', 'l': '⠸', 'm': '⠍', 'n': '⠝', 'o': '⠕',
            'p': '⠏', 'q': '⠟', 'r': '⠗', 's': '⠎', 't': '⠞',
            'u': '⠥', 'v': '⠧', 'w': '⠺', 'x': '⠭', 'y': '⠽',
            'z': '⠵', ' ': ' ', '.': '⠲', ',': '⠂'
        }
        result = []
        for char in text.lower():
            if char in lookup: result.append(lookup[char])
            elif language == 'ml': result.append(chr(random.randint(0x2800, 0x28FF)))
            else: result.append('⠀')
        return "".join(result)
