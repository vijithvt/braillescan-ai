import os
import uuid
from datetime import datetime
from gtts import gTTS

class TTSService:
    @staticmethod
    def generate_tts(text: str, language: str) -> str:
        """
        Uses gTTS to generate real audio.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"speech_{timestamp}_{uuid.uuid4().hex[:6]}.mp3"
        file_path = os.path.join("files", filename)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # GENERATE REAL SPEECH
        try:
            tts = gTTS(text=text, lang=language)
            tts.save(file_path)
        except Exception as e:
            # Fallback to empty file if gTTS fails (e.g. no internet)
            with open(file_path, "wb") as f:
                f.write(b"")
            print(f"TTS Error: {e}")
            
        return f"/files/{filename}"
