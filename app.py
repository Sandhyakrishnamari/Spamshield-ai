from flask import Flask, render_template, request, jsonify
import joblib
import sqlite3
import os

app = Flask(__name__)

# =====================================
# Load Model and Vectorizer
# =====================================
model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

# =====================================
# Database Setup
# =====================================
os.makedirs("database", exist_ok=True)

DB_PATH = "database/spamshield.db"


def create_table():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS message_analysis(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_text TEXT,
        prediction TEXT,
        confidence REAL,
        risk_level TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


create_table()


def save_result(message, prediction, confidence, risk_level):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO message_analysis
    (
        message_text,
        prediction,
        confidence,
        risk_level
    )
    VALUES (?, ?, ?, ?)
    """,
    (
        message,
        prediction,
        confidence,
        risk_level
    ))

    conn.commit()
    conn.close()


# =====================================
# Pages
# =====================================
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/result")
def result():
    return render_template("result.html")


@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Total messages
    cursor.execute(
        "SELECT COUNT(*) FROM message_analysis"
    )
    total_messages = cursor.fetchone()[0]

    # Spam count
    cursor.execute(
        "SELECT COUNT(*) FROM message_analysis WHERE prediction='SPAM'"
    )
    spam_count = cursor.fetchone()[0]

    # Ham count
    cursor.execute(
        "SELECT COUNT(*) FROM message_analysis WHERE prediction='HAM'"
    )
    ham_count = cursor.fetchone()[0]

    # Recent records
    cursor.execute("""
    SELECT
    message_text,
    prediction,
    confidence,
    risk_level,
    created_at
    FROM message_analysis
    ORDER BY id DESC
    LIMIT 10
    """)

    recent_messages = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total_messages=total_messages,
        spam_count=spam_count,
        ham_count=ham_count,
        recent_messages=recent_messages
    )


# =====================================
# Prediction API
# =====================================
@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json()

        if not data or "message" not in data:

            return jsonify({
                "error": "No message provided"
            }), 400

        message = data["message"]

        # TF-IDF
        message_vector = vectorizer.transform(
            [message]
        )

        # Prediction
        prediction = model.predict(
            message_vector
        )[0]

        probabilities = model.predict_proba(
            message_vector
        )[0]

        print("Prediction =", prediction)
        print("Probabilities =", probabilities)

        # 0 = HAM, 1 = SPAM
        if prediction == 1:

            verdict = "SPAM"

            confidence = round(
                probabilities[1] * 100,
                2
            )

        else:

            verdict = "HAM"

            confidence = round(
                probabilities[0] * 100,
                2
            )

        # Risk level
        if verdict == "SPAM":

            if confidence >= 75:
                risk_level = "HIGH"

            elif confidence >= 45:
                risk_level = "MEDIUM"

            else:
                risk_level = "LOW"

        else:

            risk_level = "LOW"

        # Spam keywords
        spam_words = [
            "free",
            "winner",
            "offer",
            "prize",
            "click",
            "urgent",
            "claim",
            "reward",
            "lottery",
            "bonus"
        ]

        found_keywords = []

        lower_message = message.lower()

        for word in spam_words:

            if word in lower_message:
                found_keywords.append(word)

        # Save to database
        save_result(
            message,
            verdict,
            confidence,
            risk_level
        )

        # Return JSON
        return jsonify({

            "verdict": verdict,

            "confidence": confidence,

            "risk_level": risk_level,

            "spam_probability":
            round(probabilities[1] * 100, 2),

            "spam_keywords":
            found_keywords

        })

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =====================================
# Run Flask
# =====================================
if __name__ == "__main__":

    app.run(
        debug=True
    )

