
import os
import base64
from pathlib import Path

from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

# Load Spider background
image_path = BASE_DIR / "photos" / "spider.jpg"

if image_path.exists():
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")
    background = f"url('data:image/jpeg;base64,{image_data}')"
else:
    background = "none"


HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MANINDRAAM THE KING</title>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: Arial, sans-serif;
    color: white;
    background:
      linear-gradient(rgba(0,0,0,.72),rgba(0,0,0,.82)),
      {{ background }};
    background-color: #090014;
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

.container {
    max-width: 850px;
    margin: auto;
    padding: 25px 16px;
}

h1 {
    text-align: center;
    text-shadow: 0 0 10px red, 0 0 30px red;
}

.subtitle {
    text-align: center;
    color: #ffbaba;
}

.chat-box {
    height: 60vh;
    overflow-y: auto;
    padding: 15px;
    border: 1px solid #ff3333;
    border-radius: 18px;
    background: rgba(0,0,0,.55);
    box-shadow: 0 0 20px rgba(255,0,0,.25);
}

.message {
    padding: 13px;
    margin: 12px 0;
    border-radius: 13px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    line-height: 1.5;
}

.user {
    background: rgba(100,0,0,.75);
    border: 1px solid #ff4444;
}

.bot {
    background: rgba(20,20,50,.85);
    border: 1px solid #7777ff;
}

.controls {
    display: flex;
    gap: 10px;
    margin-top: 15px;
}

input {
    flex: 1;
    min-width: 0;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid red;
    background: #171020;
    color: white;
    font-size: 16px;
}

button {
    padding: 12px 18px;
    border-radius: 12px;
    border: 1px solid red;
    background: #850000;
    color: white;
    cursor: pointer;
}

button:hover {
    background: red;
}

#status {
    color: #ffaaaa;
    text-align: center;
    padding: 10px;
}

footer {
    text-align: center;
    margin-top: 25px;
    text-shadow: 0 0 10px red;
}
</style>
</head>

<body>
<div class="container">

<h1>🤖 MANINDRAAM THE KING</h1>
<p class="subtitle">
🔥 YOUR PERSONAL AI ASSISTANT | POWERED BY GEMINI AI
</p>

<div class="chat-box" id="chatBox"></div>

<div id="status"></div>

<div class="controls">
    <input id="userInput"
           placeholder="Ask anything from Manindraam..."
           autocomplete="off">
    <button id="sendBtn" onclick="sendMessage()">SEND</button>
</div>

<div style="text-align:center;margin-top:15px">
    <button onclick="clearChat()">🗑️ CLEAR CHAT</button>
</div>

<footer>
MADE WITH ❤️ BY MANINDRAAM P
<br><br>
👑 MANINDRAAM THE KING
</footer>

</div>

<script>
let history = [];

const chatBox = document.getElementById("chatBox");
const input = document.getElementById("userInput");
const statusText = document.getElementById("status");
const sendBtn = document.getElementById("sendBtn");

function addMessage(role, content) {
    const div = document.createElement("div");
    div.className = "message " + role;
    div.textContent = content;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const prompt = input.value.trim();

    if (!prompt || sendBtn.disabled) return;

    history.push({role: "user", content: prompt});
    addMessage("user", prompt);

    input.value = "";
    sendBtn.disabled = true;
    statusText.textContent = "🔥 Gemini AI is thinking...";

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({history: history})
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed");
        }

        history.push({
            role: "assistant",
            content: data.answer
        });

        addMessage("bot", data.answer);

    } catch (error) {
        addMessage("bot", "Error: " + error.message);
        history.pop();
    }

    statusText.textContent = "";
    sendBtn.disabled = false;
    input.focus();
}

function clearChat() {
    history = [];
    chatBox.innerHTML = "";
    statusText.textContent = "";
}

input.addEventListener("keydown", function(e) {
    if (e.key === "Enter") sendMessage();
});
</script>

</body>
</html>
"""


@app.route("/", methods=["GET"])
def home():
    return render_template_string(
        HTML,
        background=background
    )


@app.route("/chat", methods=["POST"])
def chat():
    try:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            return jsonify({
                "error": "Gemini API key is missing."
            }), 500

        data = request.get_json(silent=True) or {}
        messages = data.get("history", [])

        if not isinstance(messages, list) or not messages:
            return jsonify({"error": "No message provided."}), 400

        conversation = []

        for message in messages[-20:]:
            role = message.get("role", "")
            content = str(message.get("content", ""))[:5000]

            if role in ("user", "assistant"):
                name = "User" if role == "user" else "Assistant"
                conversation.append(f"{name}: {content}")

        context = "\n\n".join(conversation)

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=context
        )

        answer = response.text

        if not answer:
            answer = "Sorry, I couldn't generate a response."

        return jsonify({"answer": answer})

    except Exception as e:
        print("Gemini Error:", str(e))
        return jsonify({
            "error": "Gemini API Error: " + str(e)
        }), 500


@app.route("/health")
def health():
    return jsonify({"status": "running"})


if __name__ == "__main__":
    app.run(debug=True)
