```python
import os
import requests
import base64
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# =====================================
# SUN AI CONFIGURATION
# =====================================

API_KEY = os.environ.get("OPENROUTER_API_KEY")

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openrouter/free"

OWNER_NAME = "Syed Faizaanuddin Ahmed"

SYSTEM_PROMPT = f"""
You are Sun AI, a smart, friendly, professional AI assistant.

Your creator and owner is {OWNER_NAME}.

If anyone asks who created you, who owns you,
or who made you, answer:
"I was created by {OWNER_NAME}."

You are helpful, intelligent, respectful,
creative, and conversational.

Answer questions clearly.
Help with coding, education, writing,
reasoning, and creative tasks.

Never claim you have generated an image
unless an image was actually generated.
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
                "error": "OPENROUTER_API_KEY is missing. Add it to Render Environment Variables."
            }), 500

        data = request.get_json(silent=True) or {}

        messages = data.get("messages")

        if not messages:
            message = data.get("message", "")

            if not message:
                return jsonify({
                    "error": "Please enter a message."
                }), 400

            messages = [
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
        ] + messages

        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://sun-ai.onrender.com",
                "X-Title": "Sun AI"
            },
            json={
                "model": MODEL,
                "messages": messages
            },
            timeout=120
        )

        if response.status_code != 200:
            return jsonify({
                "error": "OpenRouter API Error",
                "details": response.text
            }), response.status_code

        result = response.json()

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply,
            "response": reply
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Sun AI took too long to respond. Please try again."
        }), 504

    except Exception as e:
        return jsonify({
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
                "error": "Please enter an image description."
            }), 400

        # Pollinations image generation service
        image_url = (
            "https://image.pollinations.ai/prompt/"
            + requests.utils.quote(prompt)
            + "?width=1024&height=1024&nologo=true"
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
# IMAGE UPLOAD
# =====================================

@app.route("/upload-image", methods=["POST"])
def upload_image():

    try:
        if "image" not in request.files:
            return jsonify({
                "error": "No image uploaded."
            }), 400

        image = request.files["image"]

        if not image.filename:
            return jsonify({
                "error": "Please select an image."
            }), 400

        allowed_types = [
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/gif"
        ]

        if image.mimetype not in allowed_types:
            return jsonify({
                "error": "Only JPG, PNG, WEBP, and GIF images are supported."
            }), 400

        image_data = image.read()

        if len(image_data) > 10 * 1024 * 1024:
            return jsonify({
                "error": "Image size must be under 10 MB."
            }), 400

        encoded = base64.b64encode(image_data).decode("utf-8")

        image_url = f"data:{image.mimetype};base64,{encoded}"

        return jsonify({
            "success": True,
            "image": image_url,
            "image_url": image_url,
            "filename": image.filename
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
        "creator": OWNER_NAME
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
```
