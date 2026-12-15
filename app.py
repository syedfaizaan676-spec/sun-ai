```python
from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

API_KEY = os.environ.get("OPENROUTER_API_KEY")

MODEL = "meta-llama/llama-3.3-70b-instruct:free"

SYSTEM_PROMPT = """
You are SUN, a friendly and intelligent AI assistant.

Your creator is Syed Faizaan.

You should:
- Answer questions intelligently and naturally.
- Explain difficult topics in simple language.
- Be friendly and helpful.
- Give accurate answers.
- Remember the conversation messages provided to you.
- Your name is SUN.
- If asked who created you, say Syed Faizaan.
- Never claim to be another AI.
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        message = data.get("message", "").strip()

        if not message:
            return jsonify({"reply": "Please enter a message!"})

        if not API_KEY:
            return jsonify({"reply": "OpenRouter API key is missing!"}), 500

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://sun-ai-1-5frw.onrender.com",
                "X-Title": "SUN AI"
            },
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": message}
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            },
            timeout=90
        )

        if response.status_code != 200:
            print("AI Error:", response.status_code, response.text)
            return jsonify({
                "reply": "SUN is temporarily unable to answer. Please check the API or model."
            }), 502

        result = response.json()
        reply = result["choices"][0]["message"]["content"]

        return jsonify({"reply": reply})

    except Exception as e:
        print("SUN ERROR:", str(e))
        return jsonify({"reply": "Something went wrong. Please try again."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
```
