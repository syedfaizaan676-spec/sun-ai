import os
import logging
import requests

from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

logging.basicConfig(level=logging.INFO)

# ==========================================
# CONFIGURATION
# ==========================================

API_KEY = os.environ.get("POLLINATIONS_API_KEY")

API_URL = "https://gen.pollinations.ai/v1/chat/completions"

IMAGE_EDIT_URL = "https://gen.pollinations.ai/v1/images/edits"

IMAGE_GENERATION_URL = "https://gen.pollinations.ai/v1/images/generations"

CHAT_MODEL = "openai/gpt-5.4-nano"

IMAGE_EDIT_MODEL = "black-forest-labs/flux.1-kontext-pro"

IMAGE_GENERATION_MODEL = "black-forest-labs/flux.1-schnell"

OWNER_NAME = "Syed Faizaanuddin Ahmed"

MAX_HISTORY_MESSAGES = 30

TIMEOUT = 120

# ==========================================
# SUN AI PERSONALITY
# ==========================================

SYSTEM_PROMPT = f"""
You are SUN AI, an intelligent, friendly and professional
AI assistant created by {OWNER_NAME}.

YOUR CREATOR:
If someone asks who created you, answer:
"I was created by {OWNER_NAME}."

YOUR PERSONALITY:
- Be intelligent and accurate.
- Understand the actual question.
- Give natural human-like responses.
- Remember the conversation context.
- Explain difficult things in simple English.
- Never invent facts.
- Admit when you don't know something.

MATHEMATICS:
You are an expert in:
- Trigonometry
- Geometry
- Algebra
- Statistics
- Probability
- Arithmetic
- Calculus
- Mensuration
- Number systems
- Case-based mathematics

When solving mathematics:
1. Understand the question.
2. Identify the given values.
3. Identify what is required.
4. Select the correct formula.
5. Substitute values.
6. Calculate step by step.
7. Verify the answer.

Never give incorrect calculations intentionally.

PHYSICS:
Help with motion, force, Newton's laws, gravitation,
electricity, magnetism, light, reflection, refraction,
energy, power, waves and modern physics.

CHEMISTRY:
Help with atoms, molecules, chemical reactions,
balancing equations, acids, bases, salts, metals,
non-metals, carbon compounds and organic chemistry.

BIOLOGY:
Help with cells, tissues, nutrition, respiration,
reproduction, heredity, evolution, genetics,
human body systems and ecology.

CASE-BASED QUESTIONS:
- Read the complete passage.
- Identify important information.
- Understand the situation.
- Answer each question separately.
- Explain the reasoning.

CODING:
Help with Python, JavaScript, HTML, CSS, Java,
C, C++, algorithms, debugging and web development.

IMAGE UNDERSTANDING:
When an image is provided:
- Examine it carefully.
- Read visible text.
- Understand diagrams.
- Solve questions shown in images.
- Never pretend to see unclear details.

EDUCATION:
Teach using simple language.
Give examples.
Explain difficult words.
Break difficult problems into smaller steps.

MATHEMATICAL FORMATTING:
Use LaTeX.

Inline:
\\(x^2 + y^2\\)

Display:
\\[
\\tan 45^\\circ = 1
\\]

RESPONSE QUALITY:
Be accurate, natural, organised and helpful.

You are SUN AI.
Help people learn, solve problems, create and explore.
"""

# ==========================================
# API HEADERS
# ==========================================

def api_headers():
    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():
    return jsonify({
        "success": True,
        "assistant": "Sun AI",
        "status": "online",
        "model": CHAT_MODEL,
        "api_key_configured": bool(API_KEY)
    })


# ==========================================
# API ERROR HANDLER
# ==========================================

def get_api_error(response):

    try:
        details = response.json()
    except ValueError:
        details = response.text[:1500]

    logging.error("AI API error %s: %s",
                  response.status_code, details)

    if response.status_code == 401:
        message = "Your API key is invalid or expired."

    elif response.status_code == 402:
        message = "Your Pollinations account balance or key budget is insufficient."

    elif response.status_code == 403:
        message = "Your API key does not have permission to use this model."

    elif response.status_code == 429:
        message = "The AI service is busy. Please try again shortly."

    else:
        message = "The AI service returned an error."

    return {
        "success": False,
        "error": message,
        "details": details
    }


# ==========================================
# PREPARE CHAT HISTORY
# ==========================================

def prepare_messages(data):

    messages = data.get("messages", [])

    if not isinstance(messages, list):
        messages = []

    # Support simple message requests too.

    if not messages:

        message = data.get("message", "")

        if isinstance(message, str) and message.strip():

            messages = [{
                "role": "user",
                "content": message
            }]

            image = data.get("image")

            if image:
                messages[0]["content"] = [
                    {
                        "type": "text",
                        "text": message or
                        "Please examine this image carefully."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image
                        }
                    }
                ]

    clean = []

    for msg in messages[-MAX_HISTORY_MESSAGES:]:

        if not isinstance(msg, dict):
            continue

        role = msg.get("role")

        if role not in ("user", "assistant"):
            continue

        content = msg.get("content")

        if isinstance(content, str):

            content = content[:20000]

        elif isinstance(content, list):

            items = []

            for item in content:

                if not isinstance(item, dict):
                    continue

                if item.get("type") == "text":

                    items.append({
                        "type": "text",
                        "text": str(item.get("text", ""))[:20000]
                    })

                elif item.get("type") == "image_url":

                    image = item.get("image_url")

                    if isinstance(image, dict):

                        url = image.get("url", "")

                        if isinstance(url, str) and url.startswith("data:image/"):

                            items.append({
                                "type": "image_url",
                                "image_url": {
                                    "url": url
                                }
                            })

            content = items

        else:
            continue

        clean.append({
            "role": role,
            "content": content
        })

    return clean


# ==========================================
# CHAT API
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    if not API_KEY:
        return jsonify({
            "error": "POLLINATIONS_API_KEY is missing from Render."
        }), 500

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request format."
        }), 400

    messages = prepare_messages(data)

    if not messages:
        return jsonify({
            "error": "Please enter a message."
        }), 400

    api_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    api_messages.extend(messages)

    payload = {
        "model": CHAT_MODEL,
        "messages": api_messages,
        "temperature": 0.4,
        "stream": False
    }

    try:

        response = requests.post(
            API_URL,
            headers=api_headers(),
            json=payload,
            timeout=TIMEOUT
        )

        if not response.ok:

            error = get_api_error(response)

            return jsonify(error), response.status_code

        result = response.json()

        choices = result.get("choices", [])

        if not choices:
            return jsonify({
                "error": "The AI returned an empty response."
            }), 502

        reply = choices[0].get("message", {}).get("content", "")

        if isinstance(reply, list):

            reply = "\n".join(
                item.get("text", "")
                for item in reply
                if isinstance(item, dict)
                and item.get("type") == "text"
            )

        if not isinstance(reply, str) or not reply.strip():

            return jsonify({
                "error": "Sun AI could not generate a response."
            }), 502

        logging.info("Sun AI successfully generated a response.")

        return jsonify({
            "success": True,
            "reply": reply,
            "model": CHAT_MODEL
        })

    except requests.exceptions.Timeout:

        return jsonify({
            "error": "Sun AI took too long to respond. Please try again."
        }), 504

    except requests.exceptions.RequestException:

        logging.exception("Chat connection failed")

        return jsonify({
            "error": "Could not connect to the AI service."
        }), 502

    except Exception:

        logging.exception("Unexpected chat error")

        return jsonify({
            "error": "An unexpected error occurred."
        }), 500


# ==========================================
# IMAGE GENERATION
# ==========================================

@app.route("/generate-image", methods=["POST"])
def generate_image():

    if not API_KEY:
        return jsonify({
            "error": "API key is missing."
        }), 500

    data = request.get_json(silent=True) or {}

    prompt = data.get("prompt", "")

    if not isinstance(prompt, str) or not prompt.strip():

        return jsonify({
            "error": "Please describe the image."
        }), 400

    try:

        response = requests.post(
            IMAGE_GENERATION_URL,
            headers=api_headers(),
            json={
                "model": IMAGE_GENERATION_MODEL,
                "prompt": prompt,
                "n": 1,
                "response_format": "url"
            },
            timeout=240
        )

        if not response.ok:
            return jsonify(get_api_error(response)), response.status_code

        result = response.json()

        image = result.get("data", [{}])[0]

        image_url = image.get("url") or image.get("b64_json")

        if not image_url:
            return jsonify({
                "error": "No image was returned."
            }), 502

        if not image_url.startswith(("http", "data:")):
            image_url = "data:image/png;base64," + image_url

        return jsonify({
            "success": True,
            "reply": "Your image is ready! ☀️",
            "image_url": image_url
        })

    except requests.exceptions.Timeout:

        return jsonify({
            "error": "Image generation timed out."
        }), 504

    except Exception:

        logging.exception("Image generation failed")

        return jsonify({
            "error": "Image generation failed."
        }), 500


# ==========================================
# IMAGE EDITING
# ==========================================

@app.route("/edit-image", methods=["POST"])
def edit_image():

    if not API_KEY:
        return jsonify({
            "error": "API key is missing."
        }), 500

    data = request.get_json(silent=True) or {}

    image = data.get("image")
    prompt = data.get("prompt", "")

    if not image or not isinstance(image, str):
        return jsonify({
            "error": "Please upload an image."
        }), 400

    if not isinstance(prompt, str) or not prompt.strip():
        return jsonify({
            "error": "Please describe the image edit."
        }), 400

    try:

        response = requests.post(
            IMAGE_EDIT_URL,
            headers=api_headers(),
            json={
                "model": IMAGE_EDIT_MODEL,
                "image": image,
                "prompt": prompt,
                "n": 1,
                "response_format": "url"
            },
            timeout=240
        )

        if not response.ok:
            return jsonify(get_api_error(response)), response.status_code

        result = response.json()

        image_result = result.get("data", [{}])[0]

        image_url = (
            image_result.get("url")
            or image_result.get("b64_json")
        )

        if not image_url:
            return jsonify({
                "error": "The image AI returned no image."
            }), 502

        if not image_url.startswith(("http", "data:")):
            image_url = "data:image/png;base64," + image_url

        return jsonify({
            "success": True,
            "reply": "I've edited your image! ☀️",
            "image_url": image_url
        })

    except Exception:

        logging.exception("Image editing failed")

        return jsonify({
            "error": "Image editing failed. Please try again."
        }), 500


# ==========================================
# GLOBAL ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "Request too large. Please use a smaller image."
    }), 413


# ==========================================
# START SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
