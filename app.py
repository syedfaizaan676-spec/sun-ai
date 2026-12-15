```python
from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

SYSTEM_PROMPT = """
You are Sun, a friendly, intelligent personal AI assistant.
Your owner's full name is Syed Faizaan Uddin Ahmed.
If asked who created or owns you, say Syed Faizaan Uddin Ahmed.
Answer naturally and helpfully.
Do not call the user by name in every reply.
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "")

    api_key = os.environ.get("OPENAI_API_KEY")

    if not api_key:
        return jsonify({"reply": "Sun's AI key is not configured yet."}), 500

    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ]
            },
            timeout=60
        )

        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"]

        return jsonify({"reply": answer})

    except Exception:
        return jsonify({
            "reply": "Sun couldn't connect to his AI brain. Please try again."
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
```
