
# OCR + Sentiment — Project



This repository provides a full‑stack platform that performs OCR and sentiment analysis on images. It includes:

- A FastAPI backend that runs Tesseract OCR and serves a sentiment inference model (Hugging Face / PyTorch).
- An Angular frontend for uploading images, previewing OCR results, taking screenshots and viewing sentiment labels.
- Utility scripts to collect and prepare datasets (YouTube scraping, translations, synthetic data generation).

---

## Requirements

- Python 3.12
- Node.js 18+ and npm (Node 20+ recommended)
- Tesseract OCR (for local backend runs)
- Git

Optional: NVIDIA GPU for faster fine-tuning/inference. If using GPU, install the matching PyTorch CUDA wheel following instructions at https://pytorch.org/.


## Running the project 

1) Start the backend API (FastAPI + Uvicorn):

```powershell
cd backend
uvicorn app:app --reload
```

2) Start the frontend (Angular dev server):

```powershell
cd frontend/ocr-sentiment-frontend
ng serve --open
```

The frontend will open in your browser; by default it calls the backend on `http://localhost:8000`.

---

## API: main endpoints

POST /ocr-sentiment/
- Description: Perform OCR on an uploaded image and return sentiment for the extracted text.
- Request: multipart/form-data with field `file` (image/png, image/jpeg, etc.).
- Response (JSON): { text, label, score}

Example successful response:

```json
{
  "text": "The product was great, delivery was fast.",
  "label": "Positive",
  "score": 0.93,
}
```

GET /ocr-sentiment
- Description: Simple health check for orchestrators and load balancers. Should return HTTP 200 and a short JSON status object.

---

## Frontend features
-Home interface : displayed as the main page when launching our angular app
![Home Page](./docs/test-templates/home_page.png)
- Upload & Preview: choose an image file or drag-and-drop; preview before sending to the backend.
![Upload Page](./docs/test-templates/upload_page.png)
![Preview](./docs/test-templates/preview.png)
- Results: shows OCR text, sentiment label and a confidence score.
![Results Page](./docs/test-templates/results_page.png)

---


## Model fine-tuning and export

- Use `model/finetune_sentiment_llm.py` to train a transformer-based sentiment model on your dataset. Be mindful of GPU vs CPU settings.
- After training, export model and tokenizer with `model.save_pretrained(...)` and `tokenizer.save_pretrained(...)` into a folder that the backend can mount or read.

