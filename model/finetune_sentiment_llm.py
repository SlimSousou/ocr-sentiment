
# Sentiment Analysis Fine-Tuning with Hugging Face Transformers
import pandas as pd
from transformers import AutoTokenizer, AutoModelForSequenceClassification,Trainer,TrainingArguments,EarlyStoppingCallback
import torch
from torch.utils.data import Dataset
from torch.utils.data import random_split
import numpy as np
from sklearn.metrics import classification_report, accuracy_score

print("GPU Availability :", torch.cuda.is_available())

# Load the extracted OCR reviews
df = pd.read_csv("reviews_dataset2.csv")

label2id = {'Positive': 0, 'Neutral': 1, 'Negative': 2}

def label_to_id(sentiment):
    # Map the original sentiment strings to the 3 target class IDs
    return label2id[sentiment]

df["label"] = df["sentiment"].apply(label_to_id)

# Load distilBERT tokenizer
model_name = 'distilbert-base-multilingual-cased'
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=3)


# Tokenize all reviews
# Ensure the 'text_review' column is of string type and handle potential NaNs
reviews_list = df["text"].astype(str).fillna("").tolist()

tokens = tokenizer(
    reviews_list,
    padding=True,
    truncation=True,
    max_length=256,
    return_tensors="pt"
)

print(tokens)

item = {key: val[0] for key, val in tokens.items()}
print(item)

class ReviewDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels
    def __len__(self):
        return len(self.labels)
    def __getitem__(self, idx):
        item = {key: val[idx] for key, val in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item

dataset = ReviewDataset(tokens, df["label"].tolist())

# 80% train / 20% test
train_size = int(0.8 * len(dataset))
test_size = len(dataset) - train_size

train_dataset, test_dataset = random_split(dataset, [train_size, test_size])

print(len(train_dataset))
print(len(test_dataset))

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)

    acc = accuracy_score(labels, preds)
    # Ensure labels and predictions passed to classification_report are within the range [0, 2]
    report = classification_report(labels, preds, target_names=['Positive', 'Neutral', 'Negative'])
    print(report)
    return {'accuracy': acc}

training_args = TrainingArguments(
    output_dir='./results',
    num_train_epochs=10,
    per_device_train_batch_size=8,
    eval_strategy ='epoch',  # Activate evaluation at the end of each epoch
    save_strategy='epoch',
    logging_dir='./logs',
    learning_rate=2e-5,
    weight_decay=0.01,
    report_to = "none",
    load_best_model_at_end=True,
    save_total_limit=1
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=test_dataset,
    compute_metrics=compute_metrics,
    callbacks= [EarlyStoppingCallback(early_stopping_patience=2)]
)

trainer.train()

trainer.evaluate()

# Export the model and tokenizer for FastAPI
export_dir = 'backend/finetuned_sentiment_model'
trainer.save_model(export_dir)
tokenizer.save_pretrained(export_dir)
print(f"Model and tokenizer exported to {export_dir}")

