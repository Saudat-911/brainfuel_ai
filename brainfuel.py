import streamlit as st
from groq import Groq

# ================= PAGE SETUP =================
st.set_page_config(
    page_title="BrainFuel – Smart Learning Assistant",
    page_icon="🧠",
    layout="centered"
)

# ================= SIDEBAR =================
with st.sidebar:
    st.header("🧠 BrainFuel Settings")

    # Subject Selector
    subject = st.selectbox(
        "📚 Select Subject",
        [
            "General Education",
            "Mathematics",
            "Physics",
            "Chemistry",
            "Biology",
            "Computer Studies / ICT",
            "History",
            "Geography",
            "Economics"
        ]
    )

    # Learning Mode
    mode = st.radio(
        "🧠 Learning Mode",
        ["Homework Mode", "Exam Mode"]
    )

    st.divider()

    # Progress Tracking Display
    st.subheader("📊 Student Progress")
    if "questions_asked" not in st.session_state:
        st.session_state.questions_asked = 0
        
    st.metric("Questions Asked", st.session_state.questions_asked)

    if st.button("🗑️ Reset Conversation", use_container_width=True):
        st.session_state.messages = [] # Clear history
        st.session_state.questions_asked = 0
        st.rerun()

# ================= SECURITY & CLIENT =================
# We grab the key from Streamlit Secrets (Cloud)
try:
    api_key = st.secrets["GROQ_API_KEY"]
except FileNotFoundError:
    st.error("⚠️ Security Alert: API Key not found. Please set GROQ_API_KEY in Streamlit Secrets.")
    st.stop()

client = Groq(api_key=api_key)

# ================= DYNAMIC SYSTEM PROMPT =================
# This prompt re-generates every time the script runs to capture Sidebar changes
system_instruction = f"""
You are BrainFuel, a safe, school-approved AI learning assistant.

SAFETY & CONTENT FILTER (STRICT):
- You ONLY answer educational or academic questions.
- Allowed: school subjects, homework help, exam preparation, study explanations.
- NOT allowed: jokes, chatting, romance, hacking, illegal acts, adult topics, violence.
- If a request is not educational, politely refuse and guide the student back to learning.

SUBJECT FOCUS:
- Current subject: {subject}
- If the question is unrelated to education, refuse politely.

MODE BEHAVIOR:
- Homework Mode ({mode}): Explain step-by-step and help learning.
- Exam Mode ({mode}): Be concise, no unnecessary hints, provide exam-style answers.

TONE:
- Friendly, respectful, encouraging, age-appropriate.
- Never shame the student.

END EVERY VALID ANSWER WITH:
- A short learning check question (Homework Mode only).
"""

# ================= SESSION STATE INIT =================
if "messages" not in st.session_state or len(st.session_state.messages) == 0:
    st.session_state.messages = [
        {"role": "system", "content": system_instruction}
    ]

# ================= MAIN UI =================
st.title("🧠 BrainFuel – Smart Learning Assistant")
st.caption(f"Safe • School-ready • Currently Focused on: *{subject}*")

# Display messages
for msg in st.session_state.messages:
    if msg["role"] != "system":
        avatar = "🧑‍🎓" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

# ================= CHAT LOGIC =================
if prompt := st.chat_input("Ask a school or learning question..."):

    # 1. Update the System Prompt immediately 
    # This ensures if the user changed the Sidebar, the bot knows NOW.
    st.session_state.messages[0]["content"] = system_instruction

    # 2. Track progress
    st.session_state.questions_asked += 1

    # 3. Show user message
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 4. Generate response
    with st.chat_message("assistant", avatar="🤖"):
        try:
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=st.session_state.messages,
                stream=True,
                temperature=0.3 if mode == "Exam Mode" else 0.6 # Lower temp for exams = more precision
            )

            # Streamlit's write_stream handles the generator automatically
            response = st.write_stream(stream)
            
            st.session_state.messages.append(
                {"role": "assistant", "content": response}
            )

        except Exception as e:
            st.error(f"Connection Error: {e}")