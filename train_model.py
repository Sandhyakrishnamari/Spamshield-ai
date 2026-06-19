import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
import joblib

# Load dataset (SMS Spam Collection format)
df = pd.read_excel("spam.csv.xlsx")[["text", "spam"]]
df.columns = ["text", "label"]

# Convert labels - ensure spam=1, ham=0
df["label"] = df["label"].map(lambda x: 1 if x in ["spam", 1, "1"] else 0)

X = df["text"]
y = df["label"]

# TF-IDF + Model pipeline
vectorizer = TfidfVectorizer(stop_words="english")
X_vec = vectorizer.fit_transform(X)

model = MultinomialNB()
model.fit(X_vec, y)

# Save model and vectorizer
joblib.dump(model, "model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Model trained and saved successfully!")