
import os
import requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# ==========================================
# SUN AI SETTINGS
# ==========================================

API_KEY = os.environ.get("OPENROUTER_API_KEY")

API_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "openrouter/free"

OWNER_NAME = "Syed Faizaanuddin Ahmed"

SYSTEM_PROMPT = f"""
You are Sun AI, a powerful, intelligent, friendly,
professional AI assistant created by OpenAI-style
chat technology.

Your owner and creator is {OWNER_NAME}.

If anyone asks who created you, who owns you,
or who made you, tell them:
"I was created by {OWNER_NAME}."

You are helpful, smart, polite, creative,
and conversational.

You can help with:
- General knowledge
- Coding and programming
- Education
- Writing
- Mathematics
- Creative ideas
- Problem solving

Always give useful and clear answers.

Never claim to generate images unless
an image generation service actually does so.
"""

# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# AI CHAT
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    try:

        if not API_KEY:
            return jsonify({
                "reply": "OpenRouter API key is missing. Please configure OPENROUTER_API_KEY in Render Environment.",
                "error": "OPENROUTER_API_KEY missing"
            }), 500

        data = request.get_json(silent=True) or {}

        user_messages = data.get("messages")

        if not user_messages:

            message = data.get("message", "").strip()

            if not message:
                return jsonify({
                    "reply": "Please enter a message.",
                    "error": "Empty message"
                }), 400

            user_messages = [{
                "role": "user",
                "content": message
            }]

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        for msg in user_messages:

            if not isinstance(msg, dict):
                continue

            role = msg.get("role")

            if role not in ["user", "assistant"]:
                continue

            content = msg.get("content")

            if content is None:
                continue

            messages.append({
                "role": role,
                "content": content
            })

        response = requests.post(
            API_URL,
            headers={
                "Authorization": "Bearer " + API_KEY,
                "Content-Type": "application/json",
                "HTTP-Referer": "https://sun-ai-1-5frw.onrender.com",
                "X-Title": "Sun AI"
            },
            json={
                "model": MODEL,
                "messages": messages
            },
            timeout=120
        )

        # OpenRouter error reporting

        if response.status_code != 200:

            try:
                error_data = response.json()
            except Exception:
                error_data = response.text

            print("OPENROUTER ERROR:", error_data)

            return jsonify({
                "reply": "Sun AI could not get a response from OpenRouter.",
                "error": error_data,
                "details": error_data
            }), 502

        result = response.json()

        if not result.get("choices"):
            return jsonify({
                "reply": "The AI returned an empty response.",
                "error": result
            }), 502

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply,
            "response": reply,
            "success": True
        })

    except requests.exceptions.Timeout:

        return jsonify({
            "reply": "Sun AI is taking too long. Please try again.",
            "error": "OpenRouter request timed out"
        }), 504

    except requests.exceptions.RequestException as e:

        print("NETWORK ERROR:", str(e))

        return jsonify({
            "reply": "Sun AI cannot connect to OpenRouter right now.",
            "error": str(e)
        }), 502

    except Exception as e:

        print("CHAT ERROR:", str(e))

        return jsonify({
            "reply": "An internal Sun AI error occurred.",
            "error": str(e)
        }), 500


# ==========================================
# IMAGE GENERATION
# ==========================================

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


# ==========================================
# IMAGE UPLOAD
# ==========================================

@app.route("/upload-image", methods=["POST"])
def upload_image():

    try:

        if "image" not in request.files:

            return jsonify({
                "error": "Please upload an image."
            }), 400

        image = request.files["image"]

        if not image.filename:

            return jsonify({
                "error": "No image selected."
            }), 400

        allowed_types = [
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/gif"
        ]

        if image.mimetype not in allowed_types:

            return jsonify({
                "error": "Unsupported image format."
            }), 400

        image_data = image.read()

        if len(image_data) > 10 * 1024 * 1024:

            return jsonify({
                "error": "Image must be smaller than 10 MB."
            }), 400

        import base64

        encoded = base64.b64encode(
            image_data
        ).decode("utf-8")

        image_url = (
            f"data:{image.mimetype};base64,{encoded}"
        )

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


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    return jsonify({
        "status": "online",
        "name": "Sun AI",
        "creator": OWNER_NAME,
        "chat": "enabled",
        "image_generation": "enabled"
    })


# ==========================================
# RENDER SERVER
# ==========================================

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 10000))

    app.run(
        host="0.0.0.0",
        port=port
    )
