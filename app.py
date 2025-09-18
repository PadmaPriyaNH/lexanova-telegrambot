import os
import json
import random
from flask import Flask, render_template, request, jsonify

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "interview-interface", "templates")
STATIC_DIR = os.path.join(BASE_DIR, "interview-interface", "static")
QUESTIONS_PATH = os.path.join(BASE_DIR, "interview-interface", "questions.json")

# Create Flask app serving existing templates/static
app = Flask(
    __name__,
    template_folder=TEMPLATES_DIR,
    static_folder=STATIC_DIR,
)

# Load questions
with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
    questions_data = json.load(f)

# Track used questions per category (simple in-memory state)
used_questions = {}

# ------------------------
# Analysis (merged System B)
# ------------------------
import spacy

# Try loading a medium model, fallback to small if unavailable, then blank English
try:
    nlp = spacy.load("en_core_web_md")
except Exception:
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = spacy.blank("en")

feedback_messages = {
    "1-2": [
        "Poor attempt. You need to cover more relevant points.",
        "Your response is lacking. Please try to understand the question better.",
        "Barely any relevant points covered. Revise the topic thoroughly.",
    ],
    "2-4": [
        "Below average. You need to include more important aspects.",
        "You covered some points but missed many critical ones.",
        "Try to provide more detailed and relevant responses.",
    ],
    "5-7": [
        "Average performance. You have addressed some key points, but more is needed.",
        "Decent attempt, but there’s room for improvement.",
        "You mentioned several relevant points, but try to cover more aspects.",
    ],
    "7-8": [
        "Good job! You covered most of the important points but can improve further.",
        "Well done! Try to add a bit more detail next time.",
        "Nice attempt! You addressed the core aspects well.",
    ],
    "8-9": [
        "Great work! You’ve covered almost everything well.",
        "Impressive! Just a bit more effort to achieve perfection.",
        "Very good! Just a little more detail would be excellent.",
    ],
    "9-10": [
        "Excellent! You provided a thorough and well-rounded response.",
        "Outstanding performance! You covered all key points effectively.",
        "Perfect! You have addressed everything accurately and comprehensively.",
    ],
}


def find_keywords_for_question(question: str):
    # Look up keywords from questions_data based on the question text
    for category in questions_data.values():
        for item in category:
            if item.get("question") == question:
                return item.get("keywords", [])
    return []


def analyze_answer(question: str, answer: str, keywords=None):
    if not answer:
        return {"score": 0, "feedback": "No answer provided."}

    # Run NLP pipeline (kept for future extensibility)
    _ = nlp(answer)

    if keywords is None or not isinstance(keywords, list) or not keywords:
        keywords = find_keywords_for_question(question)

    if not keywords:
        return {"score": 0, "feedback": "No keywords found for this question."}

    matched_keywords = [kw for kw in keywords if kw.lower() in answer.lower()]
    match_score = len(matched_keywords) / len(keywords)
    score = round(match_score * 10, 2)

    if score >= 9:
        feedback = random.choice(feedback_messages["9-10"])
    elif 8 <= score < 9:
        feedback = random.choice(feedback_messages["8-9"])
    elif 7 <= score < 8:
        feedback = random.choice(feedback_messages["7-8"])
    elif 5 <= score < 7:
        feedback = random.choice(feedback_messages["5-7"])
    elif 2 <= score < 5:
        feedback = random.choice(feedback_messages["2-4"])
    else:
        feedback = random.choice(feedback_messages["1-2"])

    return {"score": score, "feedback": feedback}


# Optional: keep an /analyze API for compatibility/testing
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json or {}
    question = data.get("question")
    answer = data.get("answer")
    keywords = data.get("keywords")

    if not question or not answer:
        return jsonify({"error": "Invalid input."}), 400

    result = analyze_answer(question, answer, keywords)
    return jsonify(result)


# ------------------------
# Web routes (from System A)
# ------------------------
@app.route("/")
def welcome():
    return render_template("welcome.html")


@app.route("/interview")
def interview():
    categories = list(questions_data.keys())
    return render_template("index.html", categories=categories)


@app.route("/thankyou")
def thank_you():
    return render_template("thankyou.html")


@app.route("/get-question", methods=["POST"])
def get_question():
    payload = request.get_json(silent=True) or {}
    category = payload.get("category")

    if not category or category not in questions_data:
        return jsonify({"error": "Invalid category."}), 400

    if category not in used_questions:
        used_questions[category] = []

    remaining = [q for q in questions_data[category] if q.get("question") not in used_questions[category]]

    if not remaining:
        return jsonify({"message": "No more questions in this category."})

    question_obj = random.choice(remaining)
    used_questions[category].append(question_obj.get("question"))
    return jsonify({
        "question": question_obj.get("question"),
        "keywords": question_obj.get("keywords", []),
    })


@app.route("/submit-answer", methods=["POST"])
def submit_answer():
    data = request.json or {}
    question = data.get("question")
    answer = data.get("answer")
    keywords = data.get("keywords")  # optional; if not provided, we'll look up

    if not question or not answer:
        return jsonify({"error": "Invalid input."}), 400

    result = analyze_answer(question, answer, keywords)
    return jsonify(result)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
