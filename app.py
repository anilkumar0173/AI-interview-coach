import os
import streamlit as st
from google.genai import errors
from coach_engine import InterviewSession

st.set_page_config(page_title="AI Interview Coach", page_icon="🎯", layout="wide")
st.title("🎯 AI Interview Coach")
st.caption("3-Question Mock Interview powered by Gemini | Structured CoT Scoring & Safety Guardrails")

# --- Sidebar Controls & Live Tracker ---
with st.sidebar:
    st.header("Interview Setup")

    env_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input("Gemini API Key", value=env_key, type="password")

    role_option = st.selectbox(
        "Target Role",
        ["Software Engineer", "Product Manager", "Data Analyst", "Marketing Manager", "Custom Role..."],
    )
    if role_option == "Custom Role...":
        role = st.text_input("Enter custom role or topic", value="Python Developer")
    else:
        role = role_option

    if st.button("🚀 Start / Restart Interview", use_container_width=True):
        if not api_key:
            st.error("Please provide a Gemini API key.")
        else:
            with st.spinner("Starting interview..."):
                try:
                    st.session_state.session = InterviewSession(role=role, api_key=api_key)
                    first_q = st.session_state.session.start()
                    st.session_state.chat = [("assistant", first_q)]
                except errors.ServerError:
                    st.session_state.pop("session", None)
                    st.error("Gemini is temporarily unavailable due to high demand. Please wait a moment and click Start / Restart again.")
                except ValueError as exc:
                    st.error(str(exc))
            if "session" in st.session_state:
                st.rerun()

    # Live progress & scorecards
    if "session" in st.session_state:
        sess = st.session_state.session
        st.divider()
        answered = len(sess.scores)
        st.progress(answered / sess.max_questions, text=f"Progress: {answered} / {sess.max_questions} answered")
        st.metric("Total Tokens Used", sess.total_tokens_used)

        if sess.scores:
            st.subheader("Live Scorecards")
            for idx, s in enumerate(sess.scores, 1):
                badge = "✅ Pass" if s.pass_threshold else "❌ Needs Work"
                with st.expander(f"Q{idx} — {badge}", expanded=True):
                    st.write(f"**Clarity:** {s.clarity}/5 | **Correctness:** {s.correctness}/5 | **Completeness:** {s.completeness}/5")
                    st.caption(f"**CoT Reasoning:** {s.reasoning}")

# --- Main Chat Area ---
if "session" not in st.session_state:
    st.info("👈 Select a role in the sidebar and click **Start / Restart Interview** to begin your 3-question mock interview.")
else:
    sess = st.session_state.session
    if "chat" not in st.session_state:
        st.session_state.chat = []

    for sender, text in st.session_state.chat:
        with st.chat_message(sender):
            st.markdown(text)

    if sess.interview_active:
        user_answer = st.chat_input(f"Type your answer for Question {sess.question_count} of {sess.max_questions}...")
        if user_answer:
            st.session_state.chat.append(("user", user_answer))
            with st.chat_message("user"):
                st.markdown(user_answer)

            with st.chat_message("assistant"):
                with st.spinner("Checking safety & scoring your answer..."):
                    try:
                        coach_reply = sess.answer(user_answer)
                    except errors.ServerError:
                        coach_reply = "Gemini is temporarily unavailable due to high demand. Please wait a moment, then retry your answer."
                st.markdown(coach_reply)

            st.session_state.chat.append(("assistant", coach_reply))
            st.rerun()

    else:
        st.divider()
        summary = sess.get_summary()
        result = summary.get("Overall Result", "N/A")

        if result == "PASS":
            st.success("🎉 Interview Complete — Overall Result: **PASS**")
        else:
            st.warning("📋 Interview Complete — Overall Result: **FAIL** (Review feedback above and try again!)")

        cols = st.columns(4)
        cols[0].metric("Avg Clarity", summary["Avg Clarity"])
        cols[1].metric("Avg Correctness", summary["Avg Correctness"])
        cols[2].metric("Avg Completeness", summary["Avg Completeness"])
        cols[3].metric("Questions Passed", summary["Questions Passed"])