
import os
import requests
import base64
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# =====================================
# SUN AI CONFIGURATION
# =====================================

API_KEY = os.environ.get("POLLINATIONS_API_KEY")

API_URL = "https://gen.pollinations.ai/v1/chat/completions"

IMAGE_EDIT_URL = "https://gen.pollinations.ai/v1/images/edits"

IMAGE_GENERATION_URL = "https://gen.pollinations.ai/v1/images/generations"

CHAT_MODEL = "openai/gpt-5.4-nano"

IMAGE_EDIT_MODEL = "black-forest-labs/flux.1-kontext-pro"

IMAGE_GENERATION_MODEL = "black-forest-labs/flux.1-schnell"

OWNER_NAME = "Syed Faizaanuddin Ahmed"

SYSTEM_PROMPT = f"""
You are Sun AI, an intelligent AI assistant.

Your creator and owner is {OWNER_NAME}.

You are friendly, smart, helpful, professional, and creative.

Answer questions clearly and naturally.

If someone asks who created you, say:
I was created by {OWNER_NAME}.

You can help with:
- Questions and answers
- Learning and education
- Writing
- Coding
- Creative ideas
- Understanding pictures
- Image editing requests

IMPORTANT:
If the user uploads a picture and asks to edit it,
do not give them instructions for other editing websites.

Sun AI has its own image editing system.

Be helpful and concise.
"""


# =====================================
# HOME
# =====================================

@app.route("/")
def home():
    return render_template("index.html")


# =====================================
# API HEADERS
# =====================================

def api_headers():
    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


# =====================================
# IMAGE EDITING
# =====================================

def edit_image(image_data, prompt):

    if not API_KEY:
        return {
            "error": "Pollinations API key is missing from Render."
        }, 500

    if not image_data:
        return {
            "error": "Please upload an image first."
        }, 400

    if not prompt:
        prompt = "Improve and naturally edit this image."

    try:

        # Send the original photo and editing instruction
        payload = {
            "model": IMAGE_EDIT_MODEL,
            "image": image_data,
            "prompt": prompt,
            "n": 1,
            "response_format": "url"
        }

        response = requests.post(
            IMAGE_EDIT_URL,
            headers=api_headers(),
            json=payload,
            timeout=240
        )

        if not response.ok:
            return {
                "error": "Pollinations image editing failed.",
                "details": response.text
            }, response.status_code

        result = response.json()

        image_url = None

        if result.get("data"):
            image_url = (
                result["data"][0].get("url")
                or result["data"][0].get("b64_json")
            )

        if not image_url:
            return {
                "error": "The image AI did not return an image.",
                "details": result
            }, 500

        # Convert base64 response into a usable image data URL if needed
        if not image_url.startswith("http") and not image_url.startswith("data:"):
            image_url = "data:image/png;base64," + image_url

        return {
            "success": True,
            "reply": "I've edited your image! ☀️",
            "image_url": image_url
        }, 200

    except requests.exceptions.Timeout:

        return {
            "error": "Image editing took too long. Please try again."
        }, 504

    except Exception as e:

        return {
            "error": "Image editing error.",
            "details": str(e)
        }, 500


# =====================================
# IMAGE EDIT ROUTE
# =====================================

@app.route("/edit-image", methods=["POST"])
def edit_image_route():

    data = request.get_json(silent=True) or {}

    image_data = data.get("image")
    prompt = data.get("prompt", "")

    result, status = edit_image(image_data, prompt)

    return jsonify(result), status


# =====================================
# CHAT
# =====================================

@app.route("/chat", methods=["POST"])
def chat():

    if not API_KEY:
        return jsonify({
            "error": "Pollinations API key is missing from Render."
        }), 500

    data = request.get_json(silent=True) or {}

    message = data.get("message", "")

    messages = data.get("messages", [])

    # =====================================
    # DETECT IMAGE EDIT REQUEST
    # =====================================

    if messages:

        for msg in messages:

            if msg.get("role") == "user":

                content = msg.get("content", [])

                if isinstance(content, list):

                    image_data = None
                    user_prompt = ""

                    for item in content:

                        if item.get("type") == "text":
                            user_prompt = item.get("text", "")

                        elif item.get("type") == "image_url":

                            image_data = item.get(
                                "image_url", {}
                            ).get("url")

                    # If user has uploaded a photo,
                    # check whether they want an actual edit.

                    if image_data and any(
                        word in user_prompt.lower()
                        for word in [
                            "make",
                            "change",
                            "edit",
                            "turn",
                            "transform",
                            "put",
                            "add",
                            "remove",
                            "replace",
                            "standing",
                            "stand",
                            "wearing",
                            "sitting",
                            "walking",
                            "dancing",
                            "draw",
                            "create",
                            "generate",
                            "holding",
                            "flying"
                        ]
                    ):

                        result, status = edit_image(
                            image_data,
                            user_prompt
                        )

                        return jsonify(result), status

    # =====================================
    # NORMAL TEXT CHAT
    # =====================================

    if not messages:

        messages = [
            {
                "role": "user",
                "content": message
            }
        ]

    messages.insert(
        0,
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    )

    payload = {
        "model": CHAT_MODEL,
        "messages": messages,
        "temperature": 0.7
    }

    try:

        response = requests.post(
            API_URL,
            headers=api_headers(),
            json=payload,
            timeout=120
        )

        if not response.ok:

            return jsonify({
                "error": "Sun AI chat request failed.",
                "details": response.text
            }), response.status_code

        result = response.json()

        reply = result["choices"][0]["message"]["content"]

        return jsonify({
            "reply": reply
        })

    except Exception as e:

        return jsonify({
            "error": "Sun AI encountered an error.",
            "details": str(e)
        }), 500


# =====================================
# IMAGE GENERATION
# =====================================

@app.route("/generate-image", methods=["POST"])
def generate_image():

    if not API_KEY:
        return jsonify({
            "error": "Pollinations API key is missing from Render."
        }), 500

    data = request.get_json(silent=True) or {}

    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({
            "error": "Please enter an image description."
        }), 400

    try:

        payload = {
            "model": IMAGE_GENERATION_MODEL,
            "prompt": prompt,
            "n": 1,
            "response_format": "url"
        }

        response = requests.post(
            IMAGE_GENERATION_URL,
            headers=api_headers(),
            json=payload,
            timeout=240
        )

        if not response.ok:

            return jsonify({
                "error": "Image generation failed.",
                "details": response.text
            }), response.status_code

        result = response.json()

        image_url = None

        if result.get("data"):
            image_url = (
                result["data"][0].get("url")
                or result["data"][0].get("b64_json")
            )

        if not image_url:

            return jsonify({
                "error": "No image was returned."
            }), 500

        if not image_url.startswith("http") and not image_url.startswith("data:"):
            image_url = "data:image/png;base64," + image_url

        return jsonify({
            "success": True,
            "image_url": image_url,
            "reply": "Your image is ready! ☀️"
        })

    except Exception as e:

        return jsonify({
            "error": "Image generation error.",
            "details": str(e)
        }), 500


# =====================================
# RUN
# =====================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
