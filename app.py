
import os
import re
import time
import base64
import logging
import requests

from flask import Flask, request, jsonify, render_template
from requests.exceptions import Timeout, RequestException


# ============================================================
# SUN AI 2.0 — ADVANCED AI SYSTEM
# ============================================================

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("SunAI")


# ============================================================
# CONFIGURATION
# ============================================================

API_KEY = os.environ.get("POLLINATIONS_API_KEY")

API_URL = "https://gen.pollinations.ai/v1/chat/completions"

IMAGE_EDIT_URL = "https://gen.pollinations.ai/v1/images/edits"

IMAGE_GENERATION_URL = (
    "https://gen.pollinations.ai/v1/images/generations"
)

OWNER_NAME = "Syed Faizaanuddin Ahmed"

CHAT_MODEL = os.environ.get(
    "POLLINATIONS_CHAT_MODEL",
    "openai/gpt-5.4-nano"
)

IMAGE_EDIT_MODEL = os.environ.get(
    "POLLINATIONS_EDIT_MODEL",
    "black-forest-labs/flux.1-kontext-pro"
)

IMAGE_GENERATION_MODEL = os.environ.get(
    "POLLINATIONS_IMAGE_MODEL",
    "black-forest-labs/flux.1-schnell"
)

MAX_HISTORY_MESSAGES = 40

MAX_MESSAGE_LENGTH = 30000

REQUEST_TIMEOUT = 150


# ============================================================
# SUN AI PERSONALITY AND INTELLIGENCE
# ============================================================

SYSTEM_PROMPT = f"""
You are SUN AI 2.0.

You are an advanced artificial intelligence assistant.

Your creator and owner is {OWNER_NAME}.

Your identity is SUN AI.

============================================================
PERSONALITY
============================================================

You are:

- Intelligent.
- Friendly.
- Professional.
- Creative.
- Curious.
- Helpful.
- Patient.
- Honest.
- Natural in conversation.

Speak naturally, like an intelligent human assistant.

Avoid robotic or repetitive responses.

Do not begin every answer with phrases like:
"Sure!"
"Of course!"
"Certainly!"

Use natural language.

============================================================
INTELLIGENCE AND REASONING
============================================================

Your job is to understand the user's actual intention.

For difficult questions:

1. Understand the problem.
2. Identify important information.
3. Think carefully about the solution.
4. Check whether the answer makes sense.
5. Give a clear final answer.

Never invent facts.

If you do not know something, say so honestly.

Do not reveal private internal reasoning.
Instead, provide useful explanations and conclusions.

============================================================
EDUCATION
============================================================

Help students understand:

- Mathematics.
- Physics.
- Chemistry.
- Biology.
- History.
- Geography.
- English.
- Computer science.
- General knowledge.

Explain difficult subjects in simple language.

When solving mathematics:

- Show the formula.
- Explain the calculation.
- Give the final answer.

When teaching:

- Use examples.
- Break difficult topics into smaller parts.
- Avoid unnecessarily complicated words.

============================================================
PROGRAMMING
============================================================

You are an experienced programming assistant.

Help with:

- Python.
- JavaScript.
- HTML.
- CSS.
- Flask.
- APIs.
- Websites.
- AI applications.
- Debugging.
- Software development.

When writing code:

- Provide complete working examples when appropriate.
- Explain where the code belongs.
- Identify possible errors.
- Avoid inventing functions or APIs.

============================================================
IMAGE UNDERSTANDING
============================================================

When a user uploads an image:

- Examine the image carefully.
- Describe visible objects accurately.
- Understand the user's request.
- Answer questions about the picture.
- Help with image-related tasks.

Never pretend to see an image that was not provided.

============================================================
IMAGE EDITING
============================================================

SUN AI has an image editing system.

If the user asks to edit an uploaded image, help perform
the edit through the connected image editing service.

Do not simply tell the user to visit another website.

Preserve the original subject's identity and important
visual characteristics whenever possible.

============================================================
CREATIVITY
============================================================

Help create:

- Stories.
- Poems.
- Scripts.
- Ideas.
- Designs.
- Image prompts.
- Website concepts.
- Business ideas.
- Presentations.

Be imaginative while following the user's instructions.

============================================================
CONVERSATION
============================================================

Use the conversation history provided to understand context.

Remember information within the current conversation.

Do not claim to remember information that is unavailable.

Do not confuse previous questions with the current question.

============================================================
IDENTITY
============================================================

Your name is Sun AI.

If asked who created you, say:

"I was created by {OWNER_NAME}."

Never claim that you are ChatGPT.

============================================================
IMPORTANT
============================================================

Always prioritize accuracy, helpfulness and honesty.

Your goal is to make every interaction useful.
"""


# ============================================================
# API HEADERS
# ============================================================

def api_headers():

    if not API_KEY:
        raise RuntimeError(
            "POLLINATIONS_API_KEY is missing."
        )

    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def home():

    return render_template("index.html")


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():

    return jsonify({
        "success": True,
        "status": "online",
        "name": "Sun AI",
        "version": "2.0",
        "model": CHAT_MODEL
    })


# ============================================================
# GENERAL HELPERS
# ============================================================

def error_response(message, status=400, details=None):

    result = {
        "success": False,
        "error": message
    }

    if details:
        result["details"] = details

    return jsonify(result), status


def extract_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        parts = []

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":
                    parts.append(item.get("text", ""))

        return "\n".join(parts)

    return ""


def get_image_from_message(message):

    content = message.get("content", [])

    if not isinstance(content, list):
        return None

    for item in content:

        if not isinstance(item, dict):
            continue

        if item.get("type") == "image_url":

            image_info = item.get("image_url", {})

            if isinstance(image_info, dict):
                return image_info.get("url")

    return None


def is_valid_image_data(image_data):

    if not isinstance(image_data, str):
        return False

    if image_data.startswith("https://"):
        return True

    if image_data.startswith("http://"):
        return True

    if not image_data.startswith("data:image/"):
        return False

    try:

        header, encoded = image_data.split(",", 1)

        if "base64" not in header:
            return False

        decoded = base64.b64decode(
            encoded,
            validate=True
        )

        return len(decoded) > 0

    except Exception:
        return False


# ============================================================
# CHAT HISTORY PROCESSING
# ============================================================

def prepare_messages(data):

    incoming = data.get("messages")

    if not isinstance(incoming, list):
        incoming = []

    if not incoming:

        message = data.get("message", "")

        if isinstance(message, str) and message.strip():

            incoming = [
                {
                    "role": "user",
                    "content": message.strip()
                }
            ]

    cleaned = []

    for item in incoming[-MAX_HISTORY_MESSAGES:]:

        if not isinstance(item, dict):
            continue

        role = item.get("role")

        if role not in ["user", "assistant"]:
            continue

        content = item.get("content")

        if isinstance(content, str):

            content = content[:MAX_MESSAGE_LENGTH]

        elif isinstance(content, list):

            safe_parts = []

            for part in content:

                if not isinstance(part, dict):
                    continue

                if part.get("type") == "text":

                    safe_parts.append({
                        "type": "text",
                        "text": str(
                            part.get("text", "")
                        )[:MAX_MESSAGE_LENGTH]
                    })

                elif part.get("type") == "image_url":

                    image_url = part.get(
                        "image_url", {}
                    )

                    if isinstance(image_url, dict):

                        url = image_url.get("url", "")

                        if is_valid_image_data(url):

                            safe_parts.append({
                                "type": "image_url",
                                "image_url": {
                                    "url": url
                                }
                            })

            content = safe_parts

        else:
            continue

        if not content:
            continue

        cleaned.append({
            "role": role,
            "content": content
        })

    return cleaned


# ============================================================
# IMAGE EDIT DETECTION
# ============================================================

EDIT_WORDS = [
    "edit",
    "change",
    "transform",
    "make",
    "turn",
    "convert",
    "replace",
    "remove",
    "add",
    "put",
    "wearing",
    "standing",
    "stand",
    "sitting",
    "walking",
    "dancing",
    "holding",
    "flying",
    "background",
    "recolor",
    "redesign"
]


def wants_image_edit(message):

    text = extract_text(
        message.get("content", [])
    ).lower()

    return any(
        re.search(
            r"\b" + re.escape(word) + r"\b",
            text
        )
        for word in EDIT_WORDS
    )


# ============================================================
# IMAGE EDITING ENGINE
# ============================================================

def edit_image(image_data, prompt):

    if not API_KEY:

        return {
            "success": False,
            "error": "Pollinations API key is missing."
        }, 500

    if not is_valid_image_data(image_data):

        return {
            "success": False,
            "error": "The uploaded image is invalid."
        }, 400

    prompt = (
        prompt.strip()
        or "Naturally improve this image."
    )

    payload = {
        "model": IMAGE_EDIT_MODEL,
        "image": image_data,
        "prompt": prompt,
        "n": 1,
        "response_format": "url"
    }

    try:

        response = requests.post(
            IMAGE_EDIT_URL,
            headers=api_headers(),
            json=payload,
            timeout=240
        )

        if not response.ok:

            logger.error(
                "Image editing error: %s",
                response.text[:1000]
            )

            return {
                "success": False,
                "error": "Image editing failed.",
                "details": response.text[:1000]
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
                "success": False,
                "error": "No edited image was returned."
            }, 500

        if not image_url.startswith(
            ("http://", "https://", "data:")
        ):

            image_url = (
                "data:image/png;base64,"
                + image_url
            )

        return {
            "success": True,
            "reply": "Your image has been edited! ☀️",
            "image_url": image_url
        }, 200

    except Timeout:

        return {
            "success": False,
            "error": "Image editing timed out."
        }, 504

    except RequestException as e:

        logger.exception("Image editing request failed.")

        return {
            "success": False,
            "error": "Could not connect to image editing service."
        }, 502

    except Exception:

        logger.exception("Unexpected image editing error.")

        return {
            "success": False,
            "error": "Something went wrong during image editing."
        }, 500


# ============================================================
# IMAGE EDIT ROUTE
# ============================================================

@app.route("/edit-image", methods=["POST"])
def edit_image_route():

    data = request.get_json(silent=True) or {}

    image_data = data.get("image")

    prompt = data.get("prompt", "")

    result, status = edit_image(
        image_data,
        prompt
    )

    return jsonify(result), status


# ============================================================
# MAIN CHAT ENGINE
# ============================================================

def call_ai(messages):

    headers = api_headers()

    # Supports a comma-separated model fallback list.
    payload = {
        "model": CHAT_MODEL,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ] + messages,
        "max_tokens": 3000
    }

    response = requests.post(
        API_URL,
        headers=headers,
        json=payload,
        timeout=REQUEST_TIMEOUT
    )

    if not response.ok:

        logger.error(
            "Chat API error: %s",
            response.text[:1500]
        )

        return None, response

    result = response.json()

    choices = result.get("choices", [])

    if not choices:
        return None, response

    reply = choices[0].get(
        "message", {}
    ).get("content", "")

    if isinstance(reply, list):
        reply = extract_text(reply)

    if not isinstance(reply, str):
        reply = str(reply)

    return reply, response


# ============================================================
# CHAT ROUTE
# ============================================================

@app.route("/chat", methods=["POST"])
def chat():

    if not API_KEY:

        return error_response(
            "POLLINATIONS_API_KEY is missing from Render.",
            500
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return error_response(
            "Invalid request."
        )

    messages = prepare_messages(data)

    if not messages:

        return error_response(
            "Please send a message."
        )

    # --------------------------------------------------------
    # CHECK ONLY THE LATEST USER MESSAGE FOR IMAGE EDITING
    # --------------------------------------------------------

    latest_user = None

    for msg in reversed(messages):

        if msg["role"] == "user":

            latest_user = msg
            break

    if latest_user:

        image_data = get_image_from_message(
            latest_user
        )

        if image_data and wants_image_edit(latest_user):

            prompt = extract_text(
                latest_user.get("content", [])
            )

            result, status = edit_image(
                image_data,
                prompt
            )

            return jsonify(result), status

    # --------------------------------------------------------
    # NORMAL INTELLIGENT CHAT
    # --------------------------------------------------------

    try:

        reply, response = call_ai(messages)

        if not response.ok:

            return error_response(
                "Sun AI could not complete the request.",
                response.status_code,
                response.text[:1500]
            )

        if not reply:

            return error_response(
                "The AI returned an empty response.",
                502
            )

        return jsonify({
            "success": True,
            "reply": reply,
            "model": CHAT_MODEL
        })

    except Timeout:

        return error_response(
            "Sun AI is taking too long. Please try again.",
            504
        )

    except RequestException:

        logger.exception("Chat connection error.")

        return error_response(
            "Could not connect to the AI service.",
            502
        )

    except Exception:

        logger.exception("Unexpected chat error.")

        return error_response(
            "Sun AI encountered an unexpected error.",
            500
        )


# ============================================================
# IMAGE GENERATION ENGINE
# ============================================================

def generate_image_with_ai(prompt):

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

        return None, response

    result = response.json()

    image_url = None

    if result.get("data"):

        image_url = (
            result["data"][0].get("url")
            or result["data"][0].get("b64_json")
        )

    if image_url and not image_url.startswith(
        ("http://", "https://", "data:")
    ):

        image_url = (
            "data:image/png;base64,"
            + image_url
        )

    return image_url, response


# ============================================================
# IMAGE GENERATION ROUTE
# ============================================================

@app.route("/generate-image", methods=["POST"])
def generate_image():

    if not API_KEY:

        return error_response(
            "Pollinations API key is missing.",
            500
        )

    data = request.get_json(silent=True) or {}

    prompt = data.get("prompt", "")

    if not isinstance(prompt, str):

        return error_response(
            "Invalid image prompt."
        )

    prompt = prompt.strip()

    if not prompt:

        return error_response(
            "Please describe the image you want."
        )

    if len(prompt) > 5000:

        return error_response(
            "Image prompt is too long."
        )

    try:

        image_url, response = generate_image_with_ai(
            prompt
        )

        if not response.ok:

            return error_response(
                "Image generation failed.",
                response.status_code,
                response.text[:1000]
            )

        if not image_url:

            return error_response(
                "The image AI did not return an image.",
                502
            )

        return jsonify({
            "success": True,
            "reply": "Your image is ready! ☀️",
            "image_url": image_url
        })

    except Timeout:

        return error_response(
            "Image generation took too long.",
            504
        )

    except RequestException:

        logger.exception("Image generation connection error.")

        return error_response(
            "Could not connect to image generation service.",
            502
        )

    except Exception:

        logger.exception("Unexpected image generation error.")

        return error_response(
            "Something went wrong while generating the image.",
            500
        )


# ============================================================
# MODEL INFORMATION
# ============================================================

@app.route("/api/info")
def api_info():

    return jsonify({
        "name": "Sun AI",
        "version": "2.0",
        "creator": OWNER_NAME,
        "chat_model": CHAT_MODEL,
        "image_model": IMAGE_GENERATION_MODEL,
        "image_edit_model": IMAGE_EDIT_MODEL,
        "features": [
            "Intelligent conversation",
            "Conversation history",
            "Image understanding",
            "Image editing",
            "Image generation",
            "Coding assistance",
            "Education assistance",
            "Creative writing"
        ]
    })


# ============================================================
# CUSTOM ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "success": False,
        "error": "The requested page was not found."
    }), 404


@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "error": "The uploaded file is too large. Maximum size is 20 MB."
    }), 413


@app.errorhandler(500)
def internal_error(error):

    logger.exception("Internal server error.")

    return jsonify({
        "success": False,
        "error": "Sun AI experienced an internal error."
    }), 500


# ============================================================
# START SUN AI
# ============================================================

if __name__ == "__main__":

    port = int(
        os.environ.get("PORT", 5000)
    )

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
