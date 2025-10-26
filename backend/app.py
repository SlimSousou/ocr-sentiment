from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import shutil
import os

from ocr.ocr_service import OCRService
from sentiment.sentiment_service import SentimentService

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize the sentiment service once at startup
# This avoids loading the model on each request
@app.on_event("startup")
def startup_event():
    print("Starting FastAPI application...")
    SentimentService._load_model()
    print("Initialization complete.")

@app.post("/ocr-sentiment/")
async def ocr_and_sentiment(file: UploadFile = File(...)):
    # Check file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed.")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        # Save the image temporarily
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract text from the image using OCR
        text = OCRService.extract_text(file_path)

        # If the OCR text is empty or invalid, return an error message
        if not text or not text.strip():
            return JSONResponse(
                status_code=200,
                content={"text": "", "sentiment": {"label": "Unknown", "score": "0"}, "message": "No text detected in the image."}
            )

        # Analyze the sentiment of the extracted text
        result = SentimentService.analyze_sentiment(text)

        # If an analysis error occurs
        if result is None:
            return JSONResponse(
                status_code=500,
                content={"text": text, "sentiment": {"label": "Unknown", "score": "0"}, "message": "Error during sentiment analysis."}
            )
            
        return JSONResponse(
            status_code=200,
            content={"text": text, "sentiment": result}
        )

    except Exception as e:
        print(f"Erreur inattendue dans le point de terminaison : {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    finally:
        # Ensure that the temporary file is always deleted
        if os.path.exists(file_path):
            os.remove(file_path)
