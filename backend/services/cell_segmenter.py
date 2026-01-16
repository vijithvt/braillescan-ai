import numpy as np
from typing import List, Tuple

def segment_cells(dots: List[Tuple[float, float]]) -> List[List[Tuple[float, float]]]:
    """
    Groups dots into individual Braille cells using a line-by-line, left-to-right approach.
    
    1. Cluster dots into rows based on Y-coordinates.
    2. Within each row, calculate inter-dot spacing.
    3. Group dots into cells based on determined grid dimensions.
    """
    if not dots:
        return []

    # Step 1: Sorting and Line Clustering
    dots_arr = np.array(dots)
    # Global sort: top-to-bottom
    dots_sorted = dots_arr[dots_arr[:, 1].argsort()]
    
    y_diffs = np.diff(dots_sorted[:, 1])
    
    # Row Clustering
    lines = []
    if len(dots_sorted) > 0:
        current_line = [dots_sorted[0]]
        line_threshold = 20 # Default fallback
        valid_y_diffs = y_diffs[y_diffs > 5]
        if len(valid_y_diffs) > 0:
            # Lines are usually separated by ~2.5x to 3x dot-radius or more
            line_threshold = np.median(valid_y_diffs) * 2.5
            
        for i in range(1, len(dots_sorted)):
            if dots_sorted[i, 1] - np.mean([d[1] for d in current_line]) < line_threshold:
                current_line.append(dots_sorted[i])
            else:
                lines.append(np.array(current_line))
                current_line = [dots_sorted[i]]
        lines.append(np.array(current_line))

    # Step 2: Global Spacing Analysis for Cell Grouping
    xs = dots_arr[:, 0]
    x_sort = np.sort(xs)
    x_diffs = np.diff(x_sort)
    valid_x_diffs = x_diffs[x_diffs > 5]
    
    # Intra-cell spacing is typically the smallest repeating gap
    dot_spacing_x = np.min(valid_x_diffs) if len(valid_x_diffs) > 0 else 20
    # Threshold for a new cell: set between intra-cell and inter-cell spacing
    cell_gap_threshold = dot_spacing_x * 1.4

    # Step 3: Extract cells line by line
    all_cells = []
    for line in lines:
        line_sorted = line[line[:, 0].argsort()]
        if len(line_sorted) == 0: continue
            
        current_cell = [tuple(line_sorted[0])]
        for i in range(1, len(line_sorted)):
            gap = line_sorted[i, 0] - current_cell[-1][0]
            if gap > cell_gap_threshold:
                all_cells.append(current_cell)
                current_cell = [tuple(line_sorted[i])]
            else:
                current_cell.append(tuple(line_sorted[i]))
        all_cells.append(current_cell)

    return all_cells
