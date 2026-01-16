import axios from 'axios';

export const API_BASE_URL = 'http://localhost:8080';

const api = axios.create({
  baseURL: API_BASE_URL,
});

export interface BraillePage {
  page: number;
  text: string;
}

export interface BrailleProcessResponse {
  pages: BraillePage[];
  merged_text: string;
  confidence: number;
}

export interface PDFGenerateResponse {
  pdf_url: string;
}

export interface TTSResponse {
  audio_url: string;
}

export interface BrailleImageResponse {
  image_url: string;
}

export interface TextToBrailleResponse {
  braille_text: string;
}

export const brailleApi = {
  processBraille: async (images: string[], language: string): Promise<BrailleProcessResponse> => {
    const response = await api.post('/api/process-braille', { images, language });
    return response.data;
  },

  generatePDF: async (text: string, language: string): Promise<PDFGenerateResponse> => {
    const response = await api.post('/api/generate-pdf', { text, language });
    return response.data;
  },

  brailleToImage: async (text: string, language: string): Promise<BrailleImageResponse> => {
    const response = await api.post('/api/braille-to-image', { text, language });
    return response.data;
  },

  textToSpeech: async (text: string, language: string, originalText?: string): Promise<TTSResponse> => {
    const response = await api.post('/api/text-to-speech', { text, language, original_text: originalText });
    return response.data;
  },

  textToBraille: async (text: string, language: string): Promise<TextToBrailleResponse> => {
    const response = await api.post('/api/text-to-braille', { text, language });
    return response.data;
  },
};

export default api;
