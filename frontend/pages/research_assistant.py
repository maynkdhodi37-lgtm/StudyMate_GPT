import streamlit as st
import requests

from services.ai_service import generate_ai_response
from frontend.utils.api_client import api_request


def render_research_assistant():
    st.title("🔬 Research Assistant")

    if "user" not in st.session_state or not st.session_state.user:
        st.warning("Please login to access Research Assistant.")
        return

    st.write(
        "Research, summarize and understand academic material."
    )
    st.divider()

    research_mode = st.selectbox(
        "Choose Research Mode",
        [
            "Research a Topic",
            "Explain a Concept",
            "Summarize Research",
            "Compare Two Topics",
            "Prepare Academic Notes"
        ]
    )

    topic = st.text_input(
        "Research Topic",
        placeholder="Example: Artificial Intelligence in Education"
    )

    st.divider()

    # Load research history
    if "research_messages" not in st.session_state:
        try:
            response = api_request(
                "GET",
                "/research/history"
            )
            response.raise_for_status()

            history = response.json()["history"]

            st.session_state.research_messages = [
                {
                    "role": item["role"],
                    "content": item["message"],
                    "topic": item["topic"]
                }
                for item in history
            ]

        except requests.exceptions.RequestException:
            st.error("Unable to load research history.")
            return

        except (KeyError, ValueError, TypeError):
            st.error("Invalid research history response.")
            return

    # Sidebar options
    with st.sidebar:
        st.subheader("🔬 Research Options")

        if st.button(
            "🗑️ Clear Research History",
            use_container_width=True
        ):
            try:
                response = api_request(
                    "DELETE",
                    "/research/history"
                )
                response.raise_for_status()

                st.session_state.research_messages = []

                st.success("Research history cleared.")
                st.rerun()

            except requests.exceptions.RequestException:
                st.error("Unable to clear research history.")

        st.divider()
        st.caption("🤖 AI Model")
        st.write("GPT OSS 120B")
        st.caption("Powered by Groq + LangChain")

            # Display previous research messages
    for message in st.session_state.research_messages:

        with st.chat_message(message["role"]):
            st.caption(f"Topic: {message['topic']}")
            st.markdown(message["content"])

    # Research question input
    prompt = st.chat_input(
        "Ask your research question..."
    )

    if not prompt:
        return

    prompt = prompt.strip()

    if not prompt:
        return

    if not topic.strip():
        st.warning("Please enter a research topic first.")
        return

    if len(prompt) > 10000:
        st.warning(
            "Your question is too long. "
            "Please keep it under 10,000 characters."
        )
        return

    mode_instructions = {
        "Research a Topic": (
            "Research the topic in detail with clear explanations."
        ),
        "Explain a Concept": (
            "Explain the concept step by step with simple examples."
        ),
        "Summarize Research": (
            "Provide a concise summary with important findings."
        ),
        "Compare Two Topics": (
            "Compare the relevant concepts using clear points."
        ),
        "Prepare Academic Notes": (
            "Prepare structured academic notes with headings and bullet points."
        )
    }

    user_prompt = f"""
You are StudyMate_GPT Research Assistant.

Research Topic: {topic}
Selected Mode: {research_mode}

Instructions:
{mode_instructions[research_mode]}

Requirements:
- Use clear, student-friendly language.
- Organize the answer with headings.
- Explain difficult terms simply.
- Give relevant examples where useful.
- Do not invent facts, statistics, studies or references.
- Clearly mention uncertainty when information is uncertain.

Student Question:
{prompt}
"""

    # Save user message
    try:
        response = api_request(
            "POST",
            "/research/messages",
            json={
                "role": "user",
                "topic": topic.strip(),
                "message": prompt
            }
        )
        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.error("Unable to save your research question.")
        return

    user_message = {
        "role": "user",
        "content": prompt,
        "topic": topic.strip()
    }

    st.session_state.research_messages.append(user_message)

    with st.chat_message("user"):
        st.caption(f"Topic: {topic.strip()}")
        st.markdown(prompt)

    # Generate AI research response
    with st.chat_message("assistant"):

        with st.spinner("🤖 StudyMate_GPT is researching your topic..."):

            messages = []

            # Include recent conversation context
            for item in st.session_state.research_messages[:-1][-10:]:

                messages.append({
                    "role": item["role"],
                    "content": item["content"]
                })

            # Add current research instructions
            messages.append({
                "role": "user",
                "content": user_prompt
            })

            try:
                answer = generate_ai_response(messages)

                if not answer or not isinstance(answer, str):
                    answer = "Sorry, I couldn't generate a research response."

                st.markdown(answer)

            except Exception:
                st.error(
                    "AI service is temporarily unavailable. "
                    "Please try again later."
                )
                return

            assistant_message = {
                "role": "assistant",
                "content": answer,
                "topic": topic.strip()}
            st.session_state.research_messages.append(
                assistant_message
            )
            # Save AI response in database
        try:
            response = api_request(
            "POST",
            "/research/messages",
            json={
                "role": "assistant",
                "topic": topic.strip(),
                "message": answer
                })
            
            response.raise_for_status()
        except requests.exceptions.RequestException:
            st.warning(
            "Response generated, but it could not be saved."
        )
            # Record research activity
            try:
                response = api_request(
                    "POST",
                    "/research/activity",
                    json={
                        "title": prompt[:80],
                        "details": f"Research Assistant - {research_mode}"
                        })
                response.raise_for_status()
            except requests.exceptions.RequestException:
                st.warning("Research activity could not be recorded.")
