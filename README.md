
# BrailleScan AI

**BrailleScan AI** is a production-grade, accessibility-first web platform for **Braille recognition and conversion**, with primary support for **Malayalam (Bharati Braille)** and **English (Grade 1 Braille)**.

The system is designed with a **decoupled architecture**, allowing seamless transition from placeholder logic to **real computer vision and machine learning models**, while maintaining stable APIs and user experience.

---

## Problem Statement

Most existing OCR systems do not support Braille, and even fewer support **regional languages like Malayalam**.
BrailleScan AI addresses this gap by providing a **trustworthy, explainable, and extensible Braille processing pipeline**, designed specifically for accessibility use cases.

---

## Key Features

* **Multi-page Braille Image Recognition**
  Upload multiple Braille pages and merge them into a single, ordered text output.

* **Malayalam & English Support**
  Supports Bharati Braille (Malayalam) and English Grade 1 with proper Unicode handling.

* **Bi-directional Conversion**

  * Braille → Text
  * Text → Braille (Unicode representation)

* **Advanced Export Options**

  * Standards-compliant PDF generation
  * High-quality image export
  * Automatic timestamping

* **Accessibility-First Design**

  * WCAG 2.1 compliant
  * Fully keyboard navigable
  * Screen-reader optimized

* **Text-to-Speech (TTS)**
  Integrated “Listen” feature for extracted text output.

* **Session-based Conversion History**
  Quick access to previous conversions within the active session.

---

## System Architecture

BrailleScan AI follows a **decoupled REST-based architecture** with strict separation of concerns.

### Frontend

* **React + TypeScript**
* Functional components with hooks
* Mobile-first responsive design
* Vanilla CSS with a modern **glassmorphism-inspired design system**
* Accessible iconography using Lucide Icons

### Backend

* **FastAPI (Python)**
* Service-layer architecture
* CPU-only, deterministic processing pipeline
* Replaceable AI modules (OpenCV → ML → Hybrid)

### Processing Pipeline

```
Braille Image
   ↓
Image Preprocessing (OpenCV)
   ↓
Braille Dot Detection
   ↓
Cell Segmentation (2×3 grid)
   ↓
Dot-to-Index Snapping (1–6)
   ↓
Language-specific Decoding (EN / ML)
   ↓
Confidence Scoring
   ↓
Export (Text / PDF / Image / Audio)
```

---

## API Documentation

### 1️⃣ Process Braille

`POST /api/process-braille`

```json
{
  "images": ["base64_data_1", "base64_data_2"],
  "language": "ml"
}
```

**Response**

```json
{
  "pages": [{ "page": 1, "text": "..." }],
  "merged_text": "...",
  "confidence": 0.93
}
```

---

### 2️⃣ Export PDF

`POST /api/generate-pdf`

```json
{
  "text": "Hello world",
  "language": "en"
}
```

---

### 3️⃣ Text-to-Speech

`POST /api/text-to-speech`

```json
{
  "text": "മലയാളം",
  "language": "ml"
}
```

---

## AI & Recognition Strategy

* **Current State**

  * OpenCV-based dot detection
  * Deterministic cell segmentation
  * Rule-based Braille decoding
  * Explainable confidence scoring

* **Future Integration Ready**

  * CNN / Vision Transformer for dot detection
  * liblouis as fallback validation layer
  * Optional LLM-based post-processing (non-decisional)

The architecture ensures **no vendor lock-in** and **no dependency on cloud GPUs**.

---

## Running the Application Locally

### Backend

```bash
cd backend
pip install fastapi uvicorn pydantic opencv-python numpy
python main.py
```

API available at:
`http://localhost:8000`

---

### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI available at:
`http://localhost:5173`

---

## 📂 Project Structure

```
braillescan-ai/
├── frontend/             # React + Vite + TypeScript
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── styles/
│   │   └── App.tsx
├── backend/              # FastAPI (Python)
│   ├── main.py
│   ├── services/
│   ├── models/
│   └── files/
└── README.md
```

---

## 🔧 Extending with Real AI Models

To replace placeholder logic with real Braille recognition:

1. Update `backend/services/braille_service.py`
2. Plug in OpenCV-based dot harvesting or a trained CV model
3. Optionally integrate `liblouis` for validation
4. Extend Malayalam Bharati Braille rules incrementally

No frontend or API changes are required.

---

## 📌 Project Status

* ✔ Architecture stabilized
* ✔ Export pipeline hardened (PDF / Image / Audio)
* ✔ Deterministic Braille geometry implemented
* ✔ Confidence scoring in place
* 🔄 ML-based enhancements planned



