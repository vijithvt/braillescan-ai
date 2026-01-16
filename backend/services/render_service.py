from PIL import Image, ImageDraw, ImageFont
import os
import uuid
from datetime import datetime

class RenderService:
    @staticmethod
    def get_font(language: str, size: int):
        """Attempts to load a standard system font."""
        try:
            if os.name == 'nt': # Windows
                if language == 'ml':
                    # Nirmala UI is usually the default for Indian languages on Windows
                    font_path = "C:\\Windows\\Fonts\\Nirmala.ttf"
                    if os.path.exists(font_path):
                        return ImageFont.truetype(font_path, size)
                
                font_path = "C:\\Windows\\Fonts\\arial.ttf"
                if os.path.exists(font_path):
                    return ImageFont.truetype(font_path, size)
            
            return ImageFont.load_default()
        except:
            return ImageFont.load_default()

    @staticmethod
    def render_to_image(text: str, language: str) -> str:
        """
        Renders either Braille Unicode or Normal Text into an image.
        """
        has_braille = any(0x2800 <= ord(char) <= 0x28FF for char in text)
        
        if has_braille:
            return RenderService._render_braille(text)
        else:
            return RenderService._render_text(text, language)

    @staticmethod
    def _render_braille(braille_text: str) -> str:
        # Canvas Settings
        margin = 40
        dot_radius = 6
        spacing_x = 30
        spacing_y = 30
        cell_gap = 50
        line_gap = 100 # Increased for better spacing
        
        lines = braille_text.split('\n')
        max_chars = max(len(line) for line in lines) if lines else 0
        
        img_w = max((max_chars * cell_gap) + (2 * margin), 400)
        img_h = max((len(lines) * line_gap) + (2 * margin), 200)
        
        img = Image.new('RGB', (img_w, img_h), color='white')
        draw = ImageDraw.Draw(img)
        
        for r, line in enumerate(lines):
            for c, char in enumerate(line):
                if 0x2800 <= ord(char) <= 0x28FF:
                    pattern = ord(char) - 0x2800
                    origin_x = margin + (c * cell_gap)
                    origin_y = margin + (r * line_gap)
                    
                    dot_positions = [
                        (0, 0), (0, spacing_y), (0, spacing_y * 2),
                        (spacing_x, 0), (spacing_x, spacing_y), (spacing_x, spacing_y * 2)
                    ]
                    
                    for i, (dx, dy) in enumerate(dot_positions):
                        is_active = (pattern >> i) & 1
                        x, y = origin_x + dx, origin_y + dy
                        if is_active:
                            draw.ellipse([x-dot_radius, y-dot_radius, x+dot_radius, y+dot_radius], fill='black')
                        else:
                            draw.ellipse([x-dot_radius, y-dot_radius, x+dot_radius, y+dot_radius], outline='#DDDDDD', width=1)
                elif char == ' ':
                    continue # Empty space
        
        return RenderService._save_file(img, "braille_render", "png")

    @staticmethod
    def _render_text(text: str, language: str) -> str:
        margin = 40
        font_size = 24
        line_height = 35
        
        font = RenderService.get_font(language, font_size)
        
        lines = text.split('\n')
        # Simple wrap estimation
        img_w = 800
        img_h = max(len(lines) * line_height + 2 * margin, 400)
        
        img = Image.new('RGB', (img_w, img_h), color='white')
        draw = ImageDraw.Draw(img)
        
        # Header
        header_font = RenderService.get_font(language, 32)
        draw.text((margin, margin), "BrailleScan AI Export", fill="black", font=header_font)
        draw.line((margin, margin+40, img_w-margin, margin+40), fill="gray", width=1)
        
        y = margin + 60
        for line in lines:
            draw.text((margin, y), line, fill="black", font=font)
            y += line_height
            
        return RenderService._save_file(img, "text_render", "png")

    @staticmethod
    def _save_file(img: Image.Image, prefix: str, ext: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}_{uuid.uuid4().hex[:6]}.{ext}"
        file_path = os.path.join("files", filename)
        os.makedirs("files", exist_ok=True)
        img.save(file_path)
        return f"/files/{filename}"

    @staticmethod
    def render_to_pdf(text: str, language: str) -> str:
        """Renders either Braille or Text as a PDF."""
        img_url = RenderService.render_to_image(text, language)
        # Convert relative URL back to path
        img_path = img_url.lstrip('/')
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"export_doc_{timestamp}_{uuid.uuid4().hex[:6]}.pdf"
        file_path = os.path.join("files", filename)
        
        img = Image.open(img_path)
        img.save(file_path, "PDF")
        
        return f"/files/{filename}"
