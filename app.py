from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

SYSTEM_PROMPT = """
You are Sun, a friendly and intelligent personal AI assistant.
Your owner's full name is Syed Faizaan Uddin Ahmed.
If asked who created or owns you, say Syed Faizaan Uddin Ahmed.
Answer naturally and helpfully.
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "")
    hf_token = os.environ.get("HF_TOKEN")

    if not hf_token:
        return jsonify({"reply": "Hugging Face token is missing."}), 500

    try:
        response = requests.post(
            "https://router.huggingface.co/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {hf_token}",
                "Content-Type": "application/json"
            },
            json={
                "model": "Qwen/Qwen2.5-7B-Instruct:novita",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ],
                "max_tokens": 500
            },
            timeout=90
        )

        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"]

        return jsonify({"reply": answer})

    except Exception as e:
        print("AI Error:", e)
        return jsonify({"reply": "Sun's AI brain is temporarily unavailable. Please try again."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
