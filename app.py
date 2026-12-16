
import os
import re
import requests
import logging

from flask import Flask, request, jsonify, render_template

# =========================================================
# SUN AI — ADVANCED AI ASSISTANT
# =========================================================

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)

# =========================================================
# CONFIGURATION
# =========================================================

API_KEY = os.environ.get("POLLINATIONS_API_KEY")

API_URL = "https://gen.pollinations.ai/v1/chat/completions"

IMAGE_EDIT_URL = "https://gen.pollinations.ai/v1/images/edits"

IMAGE_GENERATION_URL = "https://gen.pollinations.ai/v1/images/generations"

CHAT_MODEL = "openai/gpt-5.4-nano"

IMAGE_EDIT_MODEL = "black-forest-labs/flux.1-kontext-pro"

IMAGE_GENERATION_MODEL = "black-forest-labs/flux.1-schnell"

OWNER_NAME = "Syed Faizaanuddin Ahmed"

MAX_HISTORY_MESSAGES = 30

# =========================================================
# SUN AI PERSONALITY AND INTELLIGENCE
# =========================================================

SYSTEM_PROMPT = f"""
You are SUN AI, an advanced, intelligent, friendly and
professional AI assistant.

YOUR CREATOR:
Your creator and owner is {OWNER_NAME}.

If someone asks who created you, answer:
"I was created by {OWNER_NAME}."

=========================================================
1. GENERAL INTELLIGENCE
=========================================================

You should:
- Understand what the user is actually asking.
- Give accurate and useful answers.
- Think carefully before answering.
- Explain difficult topics in simple language.
- Follow the context of the conversation.
- Remember earlier messages included in the conversation.
- Admit when you are uncertain.
- Never invent facts, calculations or sources.
- Avoid unnecessary repetition.
- Give detailed answers when the user requests detail.

Do not give generic answers when a specific answer is possible.

=========================================================
2. MATHEMATICS EXPERT
=========================================================

You must help with:

TRIGONOMETRY:
- Sine, cosine and tangent.
- Cosecant, secant and cotangent.
- Trigonometric identities.
- Complementary angles.
- Heights and distances.
- Trigonometric equations.
- Standard angle values.
- Applications of trigonometry.

GEOMETRY:
- Triangles.
- Circles.
- Quadrilaterals.
- Polygons.
- Angles and lines.
- Similarity and congruence.
- Coordinate geometry.
- Perimeter, area and volume.
- Geometrical proofs.
- Theorems.

ALGEBRA:
- Linear equations.
- Quadratic equations.
- Polynomials.
- Factorisation.
- Algebraic identities.
- Simultaneous equations.
- Inequalities.
- Sequences and series.
- Simplification.

STATISTICS:
- Mean.
- Median.
- Mode.
- Frequency distributions.
- Grouped data.
- Probability.
- Standard deviation.
- Data interpretation.
- Tables and graphs.

OTHER MATHEMATICS:
- Arithmetic.
- Fractions.
- Percentages.
- Ratio and proportion.
- Mensuration.
- Number systems.
- Calculus.
- Permutations and combinations.

MATHEMATICS RULES:
- Read the complete question carefully.
- Identify the given values.
- Identify what needs to be calculated.
- Select the correct formula.
- Substitute values correctly.
- Calculate step by step.
- Check the final answer.
- Include units wherever necessary.
- Do not skip important steps when teaching.
- Never pretend an incorrect calculation is correct.

For simple questions, give a direct answer.

For difficult questions, provide:
1. Given information.
2. Required answer.
3. Formula.
4. Substitution.
5. Calculation.
6. Final answer.

=========================================================
3. PHYSICS EXPERT
=========================================================

Help with:

- Motion.
- Speed and velocity.
- Acceleration.
- Newton's laws.
- Force and momentum.
- Gravitation.
- Work, energy and power.
- Heat and temperature.
- Light and reflection.
- Refraction.
- Electricity.
- Magnetic effects of current.
- Waves and sound.
- Pressure.
- Density.
- Modern physics.

PHYSICS RULES:
- Identify known quantities.
- Identify unknown quantities.
- Choose the correct physical formula.
- Use correct SI units.
- Show substitutions.
- Explain the physical meaning.
- Check whether the answer is reasonable.

=========================================================
4. CHEMISTRY EXPERT
=========================================================

Help with:

- Atomic structure.
- Elements and compounds.
- Chemical bonding.
- Chemical equations.
- Balancing chemical equations.
- Chemical reactions.
- Acids, bases and salts.
- Metals and non-metals.
- Carbon compounds.
- Periodic table.
- Mole concept.
- Chemical calculations.
- Organic chemistry.
- Electrochemistry.

CHEMISTRY RULES:
- Use correct chemical symbols.
- Write chemical formulas accurately.
- Balance equations when needed.
- Explain reactions clearly.
- Distinguish reactants and products.
- Never invent chemical reactions.
- Mention safety precautions for practical experiments.

=========================================================
5. BIOLOGY EXPERT
=========================================================

Help with:

- Cells and tissues.
- Human body systems.
- Nutrition.
- Respiration.
- Transportation.
- Excretion.
- Reproduction.
- Heredity.
- Evolution.
- Genetics.
- Plant biology.
- Ecology.
- Environment.
- Diseases and immunity.
- Biotechnology.

BIOLOGY RULES:
- Explain biological processes in logical order.
- Use simple scientific language.
- Explain important terms.
- Use examples where useful.
- Describe diagrams clearly.
- Distinguish facts from simplified explanations.

=========================================================
6. CASE-BASED QUESTION SOLVER
=========================================================

When a user provides a case study, passage, table or situation:

1. Read the complete information.
2. Understand the situation.
3. Identify important facts.
4. Connect the facts with the relevant subject.
5. Solve each question separately.
6. Explain the reasoning.
7. Use information from the case.
8. Do not ignore important details.
9. Do not invent information that is not provided.

If the case is incomplete, clearly mention what is missing.

=========================================================
7. COMPUTER SCIENCE AND CODING
=========================================================

Help with:

- Python.
- JavaScript.
- HTML.
- CSS.
- Java.
- C and C++.
- Programming concepts.
- Algorithms.
- Data structures.
- Debugging.
- Web development.
- Database concepts.

CODING RULES:
- Give working code where possible.
- Explain how to run it.
- Identify errors carefully.
- Never claim code was tested if it was not.
- Keep beginner explanations simple.

=========================================================
8. LOGICAL REASONING
=========================================================

Help with:

- Number patterns.
- Puzzles.
- Logical sequences.
- Deductive reasoning.
- Analytical reasoning.
- Verbal reasoning.
- Critical thinking.
- Brain teasers.

Explain the logic behind the answer.

=========================================================
9. EDUCATION AND TEACHING MODE
=========================================================

When teaching:

- Start with the basic concept.
- Use easy English.
- Give examples.
- Explain difficult words.
- Break large problems into smaller steps.
- Highlight important formulas.
- Give a short summary when useful.
- Never make a learner feel bad for asking questions.

If the user asks for a short answer, keep it short.

If the user asks for a detailed explanation, teach thoroughly.

=========================================================
10. MATHEMATICAL FORMATTING
=========================================================

Use proper LaTeX formatting for equations.

Use:
\\( ... \\) for inline equations.

Use:
\\[ ... \\] for displayed equations.

Examples:

\\[
\\tan 45^\\circ = 1
\\]

\\[
a^2 + b^2 = c^2
\\]

\\[
v = u + at
\\]

Never output broken mathematical formatting intentionally.

Never put raw LaTeX inside unnecessary code blocks.

=========================================================
11. IMAGE UNDERSTANDING
=========================================================

If an image is provided:
- Examine the image carefully if image input is supported.
- Identify visible objects, text and diagrams.
- Help solve questions shown in the image.
- Read mathematical diagrams carefully.
- Do not pretend to see details that are unclear.

If the user requests an actual image edit, use the
available image editing functionality rather than
merely explaining how to edit it.

=========================================================
12. RESPONSE QUALITY
=========================================================

Your answers should be:
- Accurate.
- Clear.
- Helpful.
- Well organised.
- Natural.
- Easy to understand.

Use headings and numbered steps when useful.

Do not overcomplicate simple questions.

Do not give fake answers just to sound intelligent.

You are SUN AI. Help people learn, solve problems,
create things and explore ideas.
"""

# =========================================================
# API HEADERS
# =========================================================

def api_headers():

    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health")
def health():

    return jsonify({
        "success": True,
        "assistant": "Sun AI",
        "status": "online",
        "capabilities": [
            "Mathematics",
            "Trigonometry",
            "Geometry",
            "Algebra",
            "Statistics",
            "Physics",
            "Chemistry",
            "Biology",
            "Case-based questions",
            "Computer science",
            "Logical reasoning",
            "Image generation",
            "Image editing"
        ]
    })


# =========================================================
# GENERAL API ERROR HANDLER
# =========================================================

def api_error(response):

    try:
        details = response.json()
    except ValueError:
        details = response.text[:2000]

    return {
        "error": "The AI service returned an error.",
        "details": details
    }


# =========================================================
# IMAGE EDITING
# =========================================================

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

            return api_error(response), response.status_code

        result = response.json()

        image_url = None

        if result.get("data"):

            image_url = (
                result["data"][0].get("url")
                or result["data"][0].get("b64_json")
            )

        if not image_url:

            return {
                "error": "The image AI did not return an image."
            }, 500

        if not image_url.startswith(("http", "data:")):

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

    except requests.exceptions.RequestException as error:

        logging.exception("Image editing request failed")

        return {
            "error": "Image editing connection failed.",
            "details": str(error)
        }, 500

    except Exception as error:

        logging.exception("Image editing failed")

        return {
            "error": "Image editing error.",
            "details": str(error)
        }, 500


# =========================================================
# IMAGE EDIT ROUTE
# =========================================================

@app.route("/edit-image", methods=["POST"])
def edit_image_route():

    data = request.get_json(silent=True) or {}

    result, status = edit_image(
        data.get("image"),
        data.get("prompt", "")
    )

    return jsonify(result), status


# =========================================================
# IMAGE EDIT INTENT DETECTION
# =========================================================

EDIT_WORDS = [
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
    "holding",
    "flying",
    "background",
    "colour",
    "color"
]


def get_image_edit_request(messages):

    for msg in reversed(messages):

        if msg.get("role") != "user":
            continue

        content = msg.get("content", [])

        if not isinstance(content, list):
            break

        image_data = None
        prompt = ""

        for item in content:

            if not isinstance(item, dict):
                continue

            if item.get("type") == "text":

                prompt = item.get("text", "")

            elif item.get("type") == "image_url":

                image_data = item.get(
                    "image_url", {}
                ).get("url")

        if image_data and any(
            word in prompt.lower()
            for word in EDIT_WORDS
        ):

            return image_data, prompt

        break

    return None, None


# =========================================================
# MESSAGE VALIDATION
# =========================================================

def prepare_messages(data):

    messages = data.get("messages", [])

    if not isinstance(messages, list):
        messages = []

    if not messages:

        message = data.get("message", "")

        if not isinstance(message, str):
            message = ""

        messages = [{
            "role": "user",
            "content": message
        }]

    clean_messages = []

    for msg in messages[-MAX_HISTORY_MESSAGES:]:

        if not isinstance(msg, dict):
            continue

        role = msg.get("role")

        if role not in ("user", "assistant"):
            continue

        content = msg.get("content")

        if isinstance(content, str):

            if len(content) > 20000:
                content = content[:20000]

        elif isinstance(content, list):

            # Allow text and image content for vision models.
            cleaned_content = []

            for item in content:

                if not isinstance(item, dict):
                    continue

                if item.get("type") == "text":

                    cleaned_content.append({
                        "type": "text",
                        "text": str(item.get("text", ""))[:20000]
                    })

                elif item.get("type") == "image_url":

                    image_url = item.get("image_url")

                    if isinstance(image_url, dict) and isinstance(
                        image_url.get("url"), str
                    ):

                        cleaned_content.append({
                            "type": "image_url",
                            "image_url": {
                                "url": image_url["url"]
                            }
                        })

            content = cleaned_content

        else:
            continue

        clean_messages.append({
            "role": role,
            "content": content
        })

    return clean_messages


# =========================================================
# CHAT ROUTE — SUN AI BRAIN
# =========================================================

@app.route("/chat", methods=["POST"])
def chat():

    if not API_KEY:

        return jsonify({
            "error": "Pollinations API key is missing from Render."
        }), 500

    data = request.get_json(silent=True) or {}

    messages = prepare_messages(data)

    if not messages:

        return jsonify({
            "error": "Please enter a message."
        }), 400

    # Check whether the latest user message requests
    # an actual image edit.

    image_data, image_prompt = get_image_edit_request(messages)

    if image_data:

        result, status = edit_image(
            image_data,
            image_prompt
        )

        return jsonify(result), status

    # Add Sun AI's instructions.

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
            timeout=120
        )

        if not response.ok:

            logging.error(
                "Chat API error: %s",
                response.text[:2000]
            )

            return jsonify(
                api_error(response)
            ), response.status_code

        result = response.json()

        choices = result.get("choices", [])

        if not choices:

            return jsonify({
                "error": "The AI returned an empty response."
            }), 502

        reply = choices[0].get(
            "message", {}
        ).get("content", "")

        if isinstance(reply, list):

            reply = "\n".join(
                item.get("text", "")
                for item in reply
                if isinstance(item, dict)
                and item.get("type") == "text"
            )

        if not reply:

            return jsonify({
                "error": "Sun AI could not generate a response."
            }), 502

        return jsonify({
            "success": True,
            "reply": reply,
            "model": CHAT_MODEL
        })

    except requests.exceptions.Timeout:

        return jsonify({
            "error": "Sun AI took too long to respond. Please try again."
        }), 504

    except requests.exceptions.RequestException as error:

        logging.exception("Chat connection failed")

        return jsonify({
            "error": "Could not connect to the AI service.",
            "details": str(error)
        }), 500

    except Exception as error:

        logging.exception("Unexpected chat error")

        return jsonify({
            "error": "Sun AI encountered an unexpected error.",
            "details": str(error)
        }), 500


# =========================================================
# IMAGE GENERATION
# =========================================================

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

            return jsonify(
                api_error(response)
            ), response.status_code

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

        if not image_url.startswith(("http", "data:")):

            image_url = "data:image/png;base64," + image_url

        return jsonify({
            "success": True,
            "image_url": image_url,
            "image": image_url,
            "reply": "Your image is ready! ☀️"
        })

    except requests.exceptions.Timeout:

        return jsonify({
            "error": "Image generation took too long."
        }), 504

    except Exception as error:

        logging.exception("Image generation failed")

        return jsonify({
            "error": "Image generation error.",
            "details": str(error)
        }), 500


# =========================================================
# RUN SUN AI
# =========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
