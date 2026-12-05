
import streamlit as st
import requests

from services.ai_service import generate_ai_response
from frontend.utils.api_client import api_request


def render_coding_assistant():

    st.title("💻 Coding Assistant")
    st.caption(
        "Your AI programming partner — learn, write, "
        "understand and debug code."
    )

    st.divider()

    user = st.session_state.get("user")

    if not user:
        st.warning("User session not found.")
        return

    # Coding modes
    mode = st.selectbox(
        "Choose Coding Mode",
        [   
            "Ask Programming Question",
            "Generate Code",
            "Debug Code",
            "Explain Code"
        ]
    )

    # Programming language
    language = st.selectbox(
        "Programming Language",
        [
            "Python",
            "Java",
            "C",
            "C++",
            "JavaScript",
            "HTML",
            "CSS",
            "SQL",
            "Other"
        ]
    )

    st.divider()

    # Load coding history
    if "coding_messages" not in st.session_state:

        try:
            response = api_request(
                "GET",
                "/coding/history"
            )

            response.raise_for_status()

            history = response.json()["history"]

            st.session_state.coding_messages = [
                {
                    "role": item["role"],
                    "content": item["message"]
                }
                for item in history
            ]

        except requests.exceptions.RequestException:
            st.error("Unable to load coding history.")
            return

        except (KeyError, ValueError, TypeError):
            st.error("Invalid coding history response.")
            return

    # Sidebar options
    with st.sidebar:

        st.subheader("💻 Coding Options")

        if st.button(
            "🗑️ Clear Coding History",
            use_container_width=True
        ):

            try:
                response = api_request(
                    "DELETE",
                    "/coding/history"
                )

                response.raise_for_status()

                st.session_state.coding_messages = []

                st.success("Coding history cleared.")
                st.rerun()

            except requests.exceptions.RequestException:
                st.error("Unable to clear coding history.")

        st.divider()

        st.caption("🤖 AI Model")
        st.write("GPT OSS 120B")

        st.caption("Powered by Groq + LangChain")

    # Display previous messages
    for message in st.session_state.coding_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    prompt = st.chat_input(
        "Ask a programming question or paste your code..."
    )
    if not prompt:
        return

    prompt = prompt.strip()

    if not prompt:
        return
    
    if len(prompt) > 10000:
        st.warning(
            "Your prompt is too long. "
            "Please keep it under 10,000 characters."
        )
        return

    mode_instructions = {
        "Ask Programming Question": (
            "Answer the programming question clearly. "
            "Explain concepts using simple language and examples."
        ),

        "Generate Code": (
            "Generate clean, readable and properly formatted code. "
            "Explain how the code works and include an example."
        ),

        "Debug Code": (
            "Analyze the provided code and error. "
            "Identify the problem, explain why it occurs, "
            "and provide corrected code."
        ),

        "Explain Code": (
            "Explain the provided code step by step. "
            "Describe important statements and their purpose."
        )
    }

    user_prompt = f"""
You are StudyMate_GPT Coding Assistant.

Selected Mode: {mode}

Programming Language: {language}

Instructions:
{mode_instructions[mode]}

Additional Requirements:
- Use beginner-friendly language.
- Provide accurate programming explanations.
- Format code using Markdown code blocks.
- Explain important changes when correcting code.
- Do not invent error messages or program output.
- If information is missing, ask for clarification.
- Encourage the student to understand the solution.

Student Request:
{prompt}
"""

    user_message = {
        "role": "user",
        "content": prompt
    }

    # Save user message
    try:

        response = api_request(
            "POST",
            "/coding/messages",
            json={
                "role": "user",
                "message": prompt
            }
        )

        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.error("Unable to save your coding question.")
        return

    st.session_state.coding_messages.append(user_message)

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("🤖 StudyMate_GPT is solving your coding question..."):

            messages = []
            
            # Include recent conversation context
            for item in st.session_state.coding_messages[:-1][-10:]:
                
                messages.append({
                    "role": item["role"],
                    "content": item["content"]
                })
            # Add current request with coding instructions
            messages.append({
                "role": "user",
                "content": user_prompt
            })
            try:
                answer = generate_ai_response(messages)
                if not answer or not isinstance(answer, str):
                    answer = "Sorry, I couldn't generate a response."
                    
                st.markdown(answer)
            except Exception as e:
                st.error("AI service is temporarily unavailable. "
                        "Please try again later."
                    )
                return

    assistant_message = {
        "role": "assistant",
        "content": answer
    }

    st.session_state.coding_messages.append(
        assistant_message
    )

    # Save AI response
    try:

        response = api_request(
            "POST",
            "/coding/messages",
            json={
                "role": "assistant",
                "message": answer
            }
        )

        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.warning(
            "Response generated, but it could not be saved."
        )

    # Record activity
    try:

        response = api_request(
            "POST",
            "/coding/activity",
            json={
                "title": prompt[:80],
                "details": f"Coding Assistant - {mode}"
            }
        )

        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.warning("Coding activity could not be recorded.")
