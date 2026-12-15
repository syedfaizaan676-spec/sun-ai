from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

# SUN AI SETTINGS
API_URL = "https://router.huggingface.co/v1/chat/completions"

API_KEY = (
    os.environ.get("HF_TOKEN")
    or os.environ.get("HUGGINGFACE_API_KEY")
    or os.environ.get("HUGGINGFACEHUB_API_TOKEN")
)

MODEL = "deepseek-ai/DeepSeek-V4.1-Flash:fastest"

# SUN AI PERSONALITY
SYSTEM_PROMPT = """
You are SUN, a smart, friendly and intelligent AI assistant.

Your creator and owner is Syed Faizaan.

You should:
- Answer questions intelligently and naturally.
- Explain difficult topics in simple language.
- Be friendly and helpful.
- Give clear and accurate answers.
- Remember the conversation messages provided to you.
- Never claim to be Alibaba Cloud or another AI.
- Your name is SUN.
- If someone asks who created you, say Syed Faizaan created you.
- If you don't know an answer, be honest.
- Always try your best to help the user.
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
            return jsonify({
                "reply": "SUN AI API key is missing. Please configure HF_TOKEN in Render."
            }), 500

        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            },
            timeout=90
        )

        if response.status_code != 200:
            print("AI Error:", response.status_code, response.text)

            return jsonify({
                "reply": "SUN is temporarily unable to answer. Please try again."
            }), 502

        result = response.json()

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply
        })

    except Exception as e:

        print("SUN ERROR:", str(e))

        return jsonify({
            "reply": "Something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
