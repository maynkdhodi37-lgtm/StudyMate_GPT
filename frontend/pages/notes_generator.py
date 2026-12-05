
import streamlit as st

from services.ai_service import generate_ai_response
from database.db import (
    save_notes_history,
    get_notes_history,
    clear_notes_history
)


def render_notes_generator():

    st.title("📚 Notes Generator")
    st.write("Generate student-friendly notes using AI.")

    st.divider()

    topic = st.text_input(
        "Enter Topic",
        placeholder="Example: Artificial Intelligence"
    )

    col1, col2 = st.columns(2)

    with col1:
        notes_type = st.selectbox(
            "Notes Type",
            ["Short", "Medium", "Detailed"]
        )

    with col2:
        length = st.selectbox(
            "Notes Length",
            ["Short", "Medium", "Detailed"]
        )

    if st.button(
        "✨ Generate Notes",
        type="primary",
        use_container_width=True
    ):

        if not topic.strip():
            st.warning("Please enter a topic first.")

        else:

            prompt = f"""
Generate {notes_type.lower()} notes for the following topic:

Topic:
{topic}

Notes Length:
{length}

Requirements:
- Use simple student-friendly language.
- Organize notes with clear headings.
- Use bullet points where appropriate.
- Explain important concepts clearly.
- Include examples when useful.
- Highlight important exam points.
- Do not add unrelated information.
"""

            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            with st.spinner(
                "🤖 StudyMate_GPT is generating notes..."
            ):

                notes = generate_ai_response(messages)

                if notes:

                    user = st.session_state.get("user")

                    if user:
                        save_notes_history(
                            user_id=user["id"],
                            topic=topic,
                            notes_type=notes_type,
                            length=length,
                            notes=notes
                        )

                    st.subheader("📖 Generated Notes")
                    st.markdown(notes)

                else:
                    st.error("Unable to generate notes.")

    st.divider()

    st.subheader("🕘 Notes History")

    user = st.session_state.get("user")

    if user:

        user_id = user["id"]

        history = get_notes_history(
            user_id=user_id,
            limit=20
        )

        if history:

            if st.button(
                "🗑️ Clear Notes History",
                type="secondary"
            ):
                clear_notes_history(user_id=user_id)
                st.success("Notes history cleared successfully.")
                st.rerun()

            for item in history:

                with st.expander(
                    f"📚 {item['topic']} • "
                    f"{item['notes_type']} • "
                    f"{item['create_at']}"
                ):

                    st.write(f"**Length:** {item['length']}")
                    st.markdown("### 📖 Notes")
                    st.markdown(item["notes"])

        else:
            st.info("No generated notes history found.")

    else:
        st.warning("User session not found.")
