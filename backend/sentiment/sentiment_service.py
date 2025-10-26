from typing import Optional, Dict
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

import os

class SentimentService:
    # absolute path to the model directory
    MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../finetuned_sentiment_model'))
    _model = None
    _tokenizer = None
    _label_map = {0: 'Positive', 1: 'Neutral', 2: 'Negative'}
    _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    @classmethod
    def _load_model(cls):
        if cls._model is None or cls._tokenizer is None:
            if not os.path.isdir(cls.MODEL_DIR):
                print(f"Model directory not found: {cls.MODEL_DIR}")
                raise FileNotFoundError(f"Model directory not found: {cls.MODEL_DIR}")
            cls._model = AutoModelForSequenceClassification.from_pretrained(cls.MODEL_DIR)
            cls._model.to(cls._device)
            cls._tokenizer = AutoTokenizer.from_pretrained(cls.MODEL_DIR)
            cls._model.eval()
            print("Model and Tokenizer loaded Successfully.")

    @staticmethod
    def analyze_sentiment(text: str) -> Optional[Dict[str, str]]:
        """
        Analyzes the sentiment of a text using the HuggingFace model.
        :param text: Text to analyze
        :return: Dictionary with the label and confidence score
        """
        try:
            if text is None or not isinstance(text, str) or text.strip() == "":
                print("Text input is empty or invalid for sentiment analysis.")
                return None
            SentimentService._load_model()
            inputs = SentimentService._tokenizer(text, return_tensors='pt', truncation=True, padding=True, max_length=256)
            inputs = {k: v.to(SentimentService._device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = SentimentService._model(**inputs)
                logits = outputs.logits
                pred = torch.argmax(logits, dim=1).item()
                # Use softmax to get confidence score
                score = torch.softmax(logits, dim=1)[0, pred].item()
                label = SentimentService._label_map.get(pred, 'Unknown')

            # Convert score to string for JSON response
            return {"label": label, "score": f"{score:.4f}"}
        except Exception as e:
            print(f"Erreur analyse de sentiment : {e}")
            return None
