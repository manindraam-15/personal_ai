
import streamlit as st
import os
import base64
from dotenv import load_dotenv
from google import genai

# --------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        API_KEY = None

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="MANINDRAAM THE KING",
    page_icon="🤖",
    layout="centered"
)

# --------------------------------
# GEMINI API CONFIGURATION
# --------------------------------

if not API_KEY:
    st.error("Gemini API key not found! Check your .env file.")
    st.stop()

client = genai.Client(
    api_key=API_KEY,
    http_options={"api_version": "v1beta"}
)

MODEL_NAME = "gemini-3.5-flash-lite"

# --------------------------------
# LOAD SPIDER BACKGROUND IMAGE
# --------------------------------

image_path = os.path.join("photos", "spider.jpg")

if os.path.exists(image_path):

    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(
            image_file.read()
        ).decode()

    background_css = f"""
    background:
        linear-gradient(
            rgba(0, 0, 0, 0.55),
            rgba(0, 0, 0, 0.70)
        ),
        url("data:image/jpeg;base64,{encoded_image}");
    """

else:
    background_css = """
    background: linear-gradient(
        -45deg,
        #090014,
        #101033,
        #1a0640,
        #001b35
    );
    """

# --------------------------------
# CUSTOM CSS DESIGN
# --------------------------------

st.markdown(f"""
<style>

/* Spider Background */

.stApp {{
    {background_css}
    background-size: cover !important;
    background-position: center center !important;
    background-repeat: no-repeat !important;
    background-attachment: fixed !important;
}}

/* Main Content */

.main .block-container {{
    padding-top: 2rem;
    padding-bottom: 2rem;
}}

/* Glowing Title */

h1 {{
    color: #ffffff !important;
    text-align: center;

    text-shadow:
        0 0 10px #ff0000,
        0 0 25px #ff3333,
        0 0 45px #990000;
}}

/* Caption */

.stApp p {{
    color: #ffffff;
}}

/* Glass Chat Messages */

[data-testid="stChatMessage"] {{
    background: rgba(0, 0, 0, 0.55);
    backdrop-filter: blur(15px);

    border: 1px solid rgba(255, 50, 50, 0.4);
    border-radius: 18px;

    padding: 15px;
    margin-bottom: 15px;

    box-shadow: 0 0 20px rgba(255, 0, 0, 0.15);

    transition: all 0.3s ease;
}}

/* Chat Hover Effect */

[data-testid="stChatMessage"]:hover {{
    transform: translateY(-3px);

    border-color: #ff3333;

    box-shadow:
        0 0 25px rgba(255, 0, 0, 0.4);
}}

/* Chat Input */

[data-testid="stChatInput"] {{
    border: 1px solid #ff3333;
    border-radius: 20px;

    box-shadow:
        0 0 15px rgba(255, 0, 0, 0.3);
}}

/* Buttons */

.stButton button {{
    background: rgba(120, 0, 0, 0.65);
    color: white;
    border: 1px solid #ff3333;
    border-radius: 12px;
    transition: 0.3s;
}}

.stButton button:hover {{
    background: #990000;
    color: white;
    box-shadow: 0 0 15px #ff0000;
}}

/* Divider */

hr {{
    border-color: rgba(255, 50, 50, 0.4);
}}

</style>
""", unsafe_allow_html=True)

# --------------------------------
# APPLICATION HEADER
# --------------------------------

st.title("🤖 MANINDRAAM THE KING")

st.caption("🔥 YOUR PERSONAL AI ASSISTANT | POWERED BY GEMINI AI")

st.divider()

# --------------------------------
# INITIALIZE CHAT HISTORY
# --------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------
# CLEAR CHAT BUTTON
# --------------------------------

if st.button("🗑️ CLEAR CHAT"):
    st.session_state.messages = []
    st.rerun()

# --------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --------------------------------
# CHAT INPUT
# --------------------------------

prompt = st.chat_input("Ask anything from Manindraam...")

if prompt:

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Gemini AI Response
    with st.chat_message("assistant"):

        with st.spinner("🔥 Genix AI is thinking..."):

            try:

                # Prepare conversation history
                conversation = []

                for message in st.session_state.messages:

                    role = (
                        "User"
                        if message["role"] == "user"
                        else "Assistant"
                    )

                    conversation.append(
                        f"{role}: {message['content']}"
                    )

                context = "\n\n".join(conversation)

                # Gemini Interactions API
                response = client.interactions.create(
                    model=MODEL_NAME,
                    input=context
                )

                answer = response.output_text

                if not answer:
                    answer = "Sorry, I couldn't generate a response."

                # Display AI response
                st.markdown(answer)

                # Save AI response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(f"Gemini API Error: {e}")

                # Remove failed user message
                st.session_state.messages.pop()

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:white;
        text-shadow:0 0 10px red;
        padding:10px;
    ">
        MADE WITH ❤️ BY MANINDRAAM P
        <br>
        👑 MANINDRAAM THE KING
    </div>
    """,
    unsafe_allow_html=True
)
