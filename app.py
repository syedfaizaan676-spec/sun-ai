import os
import requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# OpenRouter API settings
API_KEY = os.environ.get("OPENROUTER_API_KEY")
API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openrouter/free"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()

        message = data.get("message", "")
        history = data.get("history", [])

        if not message:
            return jsonify({"reply": "Please type a message!"})

        if not API_KEY:
            return jsonify({
                "reply": "Sun AI setup error: OpenRouter API key is missing."
            }), 500

        messages = [
            {
                "role": "system",
                "content": (
                    "You are Sun AI, a smart, friendly and helpful "
                    "AI assistant created by the owner of Sun AI. "
                    "Answer naturally, clearly and intelligently. "
                    "Use simple language when needed. "
                    "Remember the conversation context provided. "
                    "Never claim to be Alibaba Cloud or another AI. "
                    "Your name is Sun AI."
                )
            }
        ]

        # Add previous chat messages
        for item in history:
            role = item.get("role")
            content = item.get("content")

            if role in ["user", "assistant"] and content:
                messages.append({
                    "role": role,
                    "content": content
                })

        # Add current message
        messages.append({
            "role": "user",
            "content": message
        })

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "X-OpenRouter-Title": "Sun AI"
        }

        payload = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1000
        }

        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=120
        )

        if response.status_code != 200:
            print("OpenRouter Error:", response.status_code, response.text)

            return jsonify({
                "reply": (
                    "Sorry, Sun is having trouble connecting "
                    "to the AI service. Please try again."
                )
            }), 502

        result = response.json()

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "reply": "Sun is taking too long to respond. Please try again."
        }), 504

    except Exception as e:
        print("Server Error:", str(e))

        return jsonify({
            "reply": "Something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
