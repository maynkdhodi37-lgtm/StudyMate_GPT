
import streamlit as st
import requests

from services.ai_service import generate_ai_response
from frontend.utils.api_client import api_request


def render_chat():

    # Check logged-in user
    user = st.session_state.get("user")

    if not user:
        st.warning("Please log in first.")
        return

    st.title("💬 AI Study Chat")
    st.caption("Your personal AI learning assistant.")

    st.divider()

    # Initialize chat session
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Sidebar options
    with st.sidebar:

        st.subheader("💬 Chat Options")

        if st.button(
            "🗑️ Clear Chat",
            use_container_width=True
        ):
            try:
                response = api_request(
                    "DELETE",
                    "/chat/history"
                )
                response.raise_for_status()

                st.session_state.chat_messages = []

                st.success("Chat history cleared.")
                st.rerun()

            except requests.exceptions.RequestException:
                st.error("Unable to clear chat history.")

        st.divider()

        st.caption("🤖 Model")
        st.write("GPT OSS 120B")
        st.caption("Powered by Groq + LangChain")

    # Load chat history outside sidebar
    if "chat_history_loaded" not in st.session_state:

        try:
            response = api_request(
                "GET",
                "/chat/history"
            )
            response.raise_for_status()

            database_messages = response.json()["messages"]

            st.session_state.chat_messages = [
                {
                    "role": msg["role"],
                    "content": msg["message"]
                }
                for msg in database_messages
            ]

            st.session_state.chat_history_loaded = True

        except requests.exceptions.RequestException as e:
            st.error(f"Unable to load chat history: {e}")
            return

        except (KeyError, ValueError, TypeError):
            st.error("Invalid chat history response.")
            return

    # Display previous messages
    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    chat = st.chat_input(
        "Ask StudyMate_GPT anything..."
    )

    if not chat:
        return

    chat = chat.strip()

    if not chat:
        return

    if len(chat) > 10000:
        st.warning(
            "Your message is too long. "
            "Please keep it under 10,000 characters."
        )
        return

    # Save user message
    try:
        response = api_request(
            "POST",
            "/chat/messages",
            json={
                "role": "user",
                "message": chat
            }
        )
        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.error("Unable to save your message. Please try again.")
        return

    user_message = {
        "role": "user",
        "content": chat
    }

    st.session_state.chat_messages.append(user_message)

    with st.chat_message("user"):
        st.markdown(chat)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("🤖 StudyMate_GPT is thinking..."):

            try:
                answer = generate_ai_response(
                    st.session_state.chat_messages[-11:]
                )

                if not answer or not isinstance(answer, str):
                    answer = "Sorry, I couldn't generate a response."

                st.markdown(answer)

            except Exception:
                st.error(
                    "AI service is temporarily unavailable. "
                    "Please try again later."
                )
                return

    # Save assistant response
    assistant_message = {
        "role": "assistant",
        "content": answer
    }

    st.session_state.chat_messages.append(assistant_message)

    try:
        response = api_request(
            "POST",
            "/chat/messages",
            json={
                "role": "assistant",
                "message": answer
            }
        )
        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.warning(
            "AI response generated, but it could not be saved."
        )

    # Record chat activity
    try:
        response = api_request(
            "POST",
            "/chat/activity",
            json={
                "title": chat[:80],
                "details": "AI Study Chat interaction"
            }
        )
        response.raise_for_status()

    except requests.exceptions.RequestException:
        st.warning("Chat activity could not be recorded.")
