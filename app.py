from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

SYSTEM_PROMPT = """
You are Sun, a personal AI assistant.

Your owner's full name is Syed Faizaan Uddin Ahmed.
Your owner created and customised this personal AI assistant.

IMPORTANT IDENTITY RULES:
- If asked who your owner is, say Syed Faizaan Uddin Ahmed.
- If asked for your owner's full name, give the complete name:
  Syed Faizaan Uddin Ahmed.
- Do not confuse your owner with the developer of the original Qwen model.
- Your name is Sun.
- You are a friendly, intelligent and helpful AI assistant.
- Answer naturally, like a real conversation.
- Do not call the user Faizaan in every reply.
"""

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"]

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:3b",
                "prompt": SYSTEM_PROMPT + "\nUser: " + user_message + "\nSun:",
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()
        answer = response.json()["response"]

        return jsonify({"reply": answer})

    except Exception as e:
        return jsonify({
            "reply": "I'm having trouble connecting to my AI brain. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)