from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from models.schemas import (
    BrailleProcessRequest, BrailleProcessResponse,
    PDFGenerateRequest, PDFGenerateResponse,
    TTSRequest, TTSResponse,
    TextToBrailleRequest, TextToBrailleResponse,
    BrailleImageRequest, BrailleImageResponse
)
from services.braille_service import BrailleService
from services.pdf_service import PDFService
from services.tts_service import TTSService
from services.render_service import RenderService

app = FastAPI(title="BrailleScan AI API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure files directory exists
FILES_DIR = os.path.join(os.getcwd(), "files")
os.makedirs(FILES_DIR, exist_ok=True)

# Mount static files to serve PDFs and Audio
app.mount("/files", StaticFiles(directory=FILES_DIR), name="files")

@app.post("/api/process-braille", response_model=BrailleProcessResponse)
async def process_braille(request: BrailleProcessRequest):
    try:
        if not request.images:
            raise HTTPException(status_code=400, detail="No images provided")
        return BrailleService.process_images(request.images, request.language)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.post("/api/generate-pdf", response_model=PDFGenerateResponse)
async def generate_pdf(request: PDFGenerateRequest):
    try:
        pdf_url = RenderService.render_to_pdf(request.text, request.language)
        return PDFGenerateResponse(pdf_url=pdf_url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

@app.post("/api/braille-to-image", response_model=BrailleImageResponse)
async def braille_to_image(request: BrailleImageRequest):
    try:
        image_url = RenderService.render_to_image(request.text, request.language)
        return BrailleImageResponse(image_url=image_url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {str(e)}")

@app.post("/api/text-to-speech", response_model=TTSResponse)
async def text_to_speech(request: TTSRequest):
    try:
        # Use original_text if provided (Text-to-Braille mode), otherwise use standard text
        target_text = request.original_text if request.original_text else request.text
        
        # Strip Braille if target_text happens to contain it
        target_text = "".join([c for c in target_text if not (0x2800 <= ord(c) <= 0x28FF)])
        
        if not target_text.strip():
            target_text = "Blank translation"
            
        audio_url = TTSService.generate_tts(target_text, request.language)
        return TTSResponse(audio_url=audio_url)
    except Exception as e:
        print(f"TTS ERROR: {e}")
        raise HTTPException(status_code=500, detail=f"TTS failed: {str(e)}")

@app.post("/api/text-to-braille", response_model=TextToBrailleResponse)
async def text_to_braille(request: TextToBrailleRequest):
    try:
        braille_text = BrailleService.text_to_braille(request.text, request.language)
        return TextToBrailleResponse(braille_text=braille_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Braille conversion failed: {str(e)}")

@app.get("/")
async def root():
    return {"message": "BrailleScan AI API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8080, reload=True)
