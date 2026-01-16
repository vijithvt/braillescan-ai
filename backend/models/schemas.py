from pydantic import BaseModel
from typing import List, Optional

class BrailleProcessRequest(BaseModel):
    images: List[str]  # Base64 strings
    language: str      # 'ml' | 'en'

class BraillePageResponse(BaseModel):
    page: int
    text: str

class BrailleProcessResponse(BaseModel):
    pages: List[BraillePageResponse]
    merged_text: str
    confidence: float

class PDFGenerateRequest(BaseModel):
    text: str
    language: str

class PDFGenerateResponse(BaseModel):
    pdf_url: str

class BrailleImageRequest(BaseModel):
    text: str
    language: str

class BrailleImageResponse(BaseModel):
    image_url: str

class TTSRequest(BaseModel):
    text: str
    language: str
    original_text: Optional[str] = None # For Text-to-Braille mode

class TTSResponse(BaseModel):
    audio_url: str

class TextToBrailleRequest(BaseModel):
    text: str
    language: str

class TextToBrailleResponse(BaseModel):
    braille_text: str
