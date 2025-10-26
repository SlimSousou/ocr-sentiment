from transformers import AutoTokenizer, AutoModelForSequenceClassification
from scipy.special import softmax
import torch
import os
import csv


# Folders containing text files
folders = [
    ('images', 'en'),
    ('images_fr', 'fr')
]

# Load the multilingual model
MODEL_NAME = "cardiffnlp/twitter-xlm-roberta-base-sentiment"

# Load the model and tokenizer
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)

# Class labels
labels = ['Negative', 'Neutral', 'Positive']

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(device)
model.to(device)
model.eval()

def predict_sentiment(text):
    if not text or not text.strip():
        return "Neutral"
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512).to(device)
    with torch.no_grad():
        outputs = model(**inputs)
        scores = outputs.logits[0].detach().cpu().squeeze()
        scores = softmax(scores.numpy())

    # Retrieve the class with the highest probability
    max_idx = scores.argmax()
    return labels[max_idx]
    

reviews = []
for folder, lang in folders:
    txt_files = [f for f in os.listdir(folder) if f.endswith('.txt')]
    for fname in txt_files:
        with open(os.path.join(folder, fname), 'r', encoding='utf-8') as fin:
            text = fin.read().strip()
        # Filter out empty or numeric files
        if not text or text.isnumeric():
            continue
        sentiment = predict_sentiment(text)
        reviews.append({'text': text, 'language': lang, 'sentiment': sentiment})

# Save to CSV
with open('reviews_dataset2.csv', 'w', encoding='utf-8', newline='') as fout:
    writer = csv.DictWriter(fout, fieldnames=['text', 'language', 'sentiment'])
    writer.writeheader()
    for row in reviews:
        writer.writerow(row)

print(f"Merge completed: {len(reviews)} reviews in reviews_dataset2.csv.")
