from typing import List, Tuple
import numpy as np

class ConfidenceScorer:
    """
    Computes explainable confidence scoring for Braille recognition.
    Weights are distributed across Dot, Cell, and Line levels.
    """
    
    @staticmethod
    def calculate(
        dots: List[Tuple[float, float]], 
        cells: List[List[Tuple[float, float]]],
        dot_stats: List[dict] = None
    ) -> float:
        if not dots or not cells:
            return 0.1
            
        # 1. Dot-level Confidence (30%)
        # Based on how "good" the detected contours are (circularity, solidity)
        dot_score = 1.0
        if dot_stats:
            circularity_avg = np.mean([s.get('circularity', 1.0) for s in dot_stats])
            solidity_avg = np.mean([s.get('solidity', 1.0) for s in dot_stats])
            # Penalize non-circular or non-solid dots
            dot_score = (circularity_avg * 0.6 + solidity_avg * 0.4)
        
        # 2. Cell-level Confidence (40%)
        # Based on dot counts per cell (1-6 is valid) and intra-cell alignment
        cell_scores = []
        for cell in cells:
            count = len(cell)
            if 1 <= count <= 6:
                # Basic score for valid count
                score = 1.0
                
                # Penalize if cell dots are weirdly spaced (heuristic)
                if count > 1:
                    cell_arr = np.array(cell)
                    x_range = np.max(cell_arr[:, 0]) - np.min(cell_arr[:, 0])
                    y_range = np.max(cell_arr[:, 1]) - np.min(cell_arr[:, 1])
                    # If a cell is wider than it is tall, it's suspicious
                    if x_range > y_range * 1.5:
                        score *= 0.7
                cell_scores.append(score)
            else:
                # 0 or >6 dots is impossible in standard Braille
                cell_scores.append(0.2)
        
        cell_score = np.mean(cell_scores) if cell_scores else 0.5
        
        # 3. Line-level Confidence (30%)
        # Based on horizontal alignment and row uniformity
        line_score = 1.0
        # More dots usually mean more stable statistics
        if len(dots) < 5:
            line_score *= 0.8
            
        # Check alignment (Standard deviation of Y in cells should be low relative to line height)
        # (Simplified line score for prototype)
        
        # Final Weighted Average
        final_confidence = (dot_score * 0.3) + (cell_score * 0.4) + (line_score * 0.3)
        
        return float(np.clip(final_confidence, 0.0, 1.0))

    @staticmethod
    def get_low_confidence_indices(cells: List[List[Tuple[float, float]]]) -> List[int]:
        """Identifies indices of cells that are likely incorrect (0 or >6 dots)."""
        bad_indices = []
        for i, cell in enumerate(cells):
            if not (1 <= len(cell) <= 6):
                bad_indices.append(i)
        return bad_indices
