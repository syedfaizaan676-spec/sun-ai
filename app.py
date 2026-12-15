
import os
import requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# =====================================
# SUN AI SETTINGS
# =====================================

API_KEY = os.environ.get("POLLINATIONS_API_KEY")

API_URL = "https://gen.pollinations.ai/v1/chat/completions"

MODEL = "openai/gpt-5.4-nano"

OWNER_NAME = "Syed Faizaanuddin Ahmed"

SYSTEM_PROMPT = f"""
You are Sun AI, a friendly, intelligent,
professional AI assistant.

Your creator and owner is {OWNER_NAME}.

If someone asks who created or owns you,
answer that you were created by {OWNER_NAME}.

You help with coding, education, writing,
general knowledge, creativity and problem solving.

Answer naturally, clearly and helpfully.
"""


# =====================================
# HOME PAGE
# =====================================

@app.route("/")
def home():
    return render_template("index.html")


# =====================================
# AI CHAT
# =====================================

@app.route("/chat", methods=["POST"])
def chat():

    try:
        if not API_KEY:
            return jsonify({
                "reply": "Pollinations API key is missing in Render.",
                "error": "Missing POLLINATIONS_API_KEY"
            }), 500

        data = request.get_json(silent=True) or {}

        user_messages = data.get("messages")

        if not user_messages:
            message = data.get("message", "").strip()

            if not message:
                return jsonify({
                    "reply": "Please enter a message."
                }), 400

            user_messages = [
                {
                    "role": "user",
                    "content": message
                }
            ]

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        for msg in user_messages:
            if msg.get("role") in ["user", "assistant"]:
                messages.append({
                    "role": msg["role"],
                    "content": msg.get("content", "")
                })

        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": MODEL,
                "messages": messages,
                "stream": False
            },
            timeout=120
        )

        if response.status_code != 200:
            print("POLLINATIONS ERROR:", response.text)

            return jsonify({
                "reply": "Pollinations AI returned an error.",
                "error": response.text
            }), 502

        result = response.json()

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply,
            "response": reply,
            "success": True
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "reply": "Sun AI timed out. Please try again.",
            "error": "Request timeout"
        }), 504

    except Exception as e:
        print("SUN AI ERROR:", str(e))

        return jsonify({
            "reply": "Sun AI encountered an error.",
            "error": str(e)
        }), 500


# =====================================
# IMAGE GENERATION
# =====================================

@app.route("/generate-image", methods=["POST"])
def generate_image():

    try:
        data = request.get_json(silent=True) or {}

        prompt = data.get("prompt", "").strip()

        if not prompt:
            return jsonify({
                "error": "Please enter an image prompt."
            }), 400

        image_url = (
            "https://gen.pollinations.ai/image/"
            + requests.utils.quote(prompt)
            + "?model=flux"
        )

        return jsonify({
            "success": True,
            "image_url": image_url,
            "url": image_url,
            "prompt": prompt
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


# =====================================
# HEALTH CHECK
# =====================================

@app.route("/health")
def health():

    return jsonify({
        "status": "online",
        "name": "Sun AI",
        "creator": OWNER_NAME,
        "provider": "Pollinations"
    })


# =====================================
# START SERVER
# =====================================

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port
    )
