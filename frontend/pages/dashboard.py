import streamlit as st
import requests
from frontend.pages.chatbot import render_chat
from frontend.pages.pdf_assistant import render_pdf_assistant
from frontend.pages.notes_generator import render_notes_generator
from frontend.utils.api_client import api_request
from frontend.pages.quiz_generator import render_quiz_generator
from frontend.pages.coding_assistant import render_coding_assistant
from frontend.pages.study_planner import render_study_planner
from frontend.pages.research_assistant import render_research_assistant
from frontend.pages.career_guidance import render_career_guidance
MODULES = {
    "💬 AI Study Chat": "AI Chat",
    "📄 PDF Study Assistant": "PDF Assistant",
    "📝 Notes Generator": "Notes Generator",
    "❓ Quiz Generator": "Quiz Generator",
    "💻 Coding Assistant": "Coding Assistant",
    "📅 Study Planner": "Study Planner",
    "🔬 Research Assistant": "Research Assistant",
    "🎯 Career Guidance": "Career Guidance",
}

def render_dashboard():
    if "user" not in st.session_state:

        st.session_state.user = None

    user = st.session_state.user

    if user is None:

        st.warning(
            "Please log in first."
        )

        st.stop()
    if "selected_module" not in st.session_state:

        st.session_state.selected_module = ("🏠 Dashboard")
    with st.sidebar:

        st.title("📚 StudyMate_GPT")

        st.caption(f"👤 {user['name']}")

        st.caption(f"📧 {user['email']}")

        st.caption(f"🎓 {user['role']}")

        st.divider()

        menu_items = [
            "🏠 Dashboard",
            "💬 AI Study Chat",
            "📄 PDF Study Assistant",
            "📝 Notes Generator",
            "❓ Quiz Generator",
            "💻 Coding Assistant",
            "📅 Study Planner",
            "🔬 Research Assistant",
            "🎯 Career Guidance",
            "⚙️ Settings",
        ]
        if (st.session_state.selected_module
            in menu_items):

            current_index = menu_items.index(st.session_state.selected_module)
        else:

            current_index = 0

        menu = st.radio(
            "Navigation",
            menu_items,
            index=current_index,
        )
        st.session_state.selected_module = menu

        st.divider()

        if st.button("🚪 Logout",use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.pop("access_token",None)
            st.session_state.auth_page = "login"
            st.session_state.pop("selected_module",None)
            st.session_state.pop("chat_messages",None)
            st.rerun()

    if menu == "🏠 Dashboard":

        st.title("🏠 Study Dashboard")

        st.write(f"Welcome back, **{user['name']}** 👋")

        st.write("Your AI-Powered Learning Workspace.")

        st.divider()

        try:
            response = api_request("GET", "/dashboard/stats")
            response.raise_for_status()
            stats = response.json()["stats"]
        
        except requests.exceptions.RequestException:
            st.error("Unable to load dashboard statistics. Please check the API server.")
            return
        
        except (KeyError, ValueError):
            st.error("Invalid dashboard statistics response.")
            return

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("💬 AI Chats",stats["chats"])

        with col2:
            st.metric("📄 PDF Files",stats["pdfs"])

        with col3:
            st.metric("❓ Quizzes",stats["quizzes"])

        with col4:
            st.metric("⏱️ Study Hours",stats["study_hours"])
        st.divider()

        st.subheader("🚀 Quick Actions")

        col1, col2 = st.columns(2)

        with col1:

            if st.button("💬 Ask StudyMate AI",use_container_width=True):

                st.session_state.selected_module = ("💬 AI Study Chat")

                st.rerun()

            if st.button("📄 Upload & Study PDF",use_container_width=True):

                st.session_state.selected_module = ("📄 PDF Study Assistant")
                st.rerun()
        with col2:

            if st.button("📝 Generate Notes",use_container_width=True):

                st.session_state.selected_module = ("📝 Notes Generator")
                st.rerun()

            if st.button("❓ Generate Quiz",use_container_width=True):

                st.session_state.selected_module = ("❓ Quiz Generator")
                st.rerun()
        st.divider()

        st.subheader("🧠 StudyMate Modules")

        module_col1, module_col2 = st.columns(2)

        modules = list(MODULES.keys())
        

        for index, module in enumerate(modules):

            current_col = (
                module_col1
                if index % 2 == 0
                else module_col2
            )

            with current_col:

                if st.button(module,use_container_width=True):

                    st.session_state.selected_module = (module)
                    st.rerun()
        st.divider()

        st.subheader("📊 Recent Activity")

        try:
            response = api_request("GET", "/dashboard/activity")
            response.raise_for_status()
            activities = response.json()["activities"]
        
        except requests.exceptions.RequestException:
            st.error("Unable to load recent activity.")
            return
        
        except (KeyError, ValueError):
            st.error("Invalid recent activity response.")
            return

        if activities:
            for activity in activities:

                title = activity.get("title","Study Activity")

                activity_type = activity.get("activity_type","activity")

                details = activity.get("details","")

                created_at = activity.get("created_at","")

                st.write(f"**{title}**")

                st.caption(f"{activity_type} • " f"{created_at}")

                if details:

                    st.write(details)
                st.divider()

        else:

            st.info(
                "No activity yet. "
                "Start using StudyMate_GPT "
                "to see your activity here."
            )
    elif menu == "💬 AI Study Chat":
        render_chat()

    elif menu == "📄 PDF Study Assistant":
        render_pdf_assistant()
    elif menu == "📝 Notes Generator":
        render_notes_generator()

    elif menu == "❓ Quiz Generator":
        render_quiz_generator()

    elif menu == "💻 Coding Assistant":
        render_coding_assistant()

    elif menu == "📅 Study Planner":
        render_study_planner()
    elif menu == "🔬 Research Assistant":
        render_research_assistant()
    elif menu == "🎯 Career Guidance":
        render_career_guidance()
    elif menu == "⚙️ Settings":

        st.title(
            "⚙️ Settings"
        )
        st.subheader(
            "👤 Account"
        )

        st.write(
            f"**Name:** {user['name']}"
        )

        st.write(
            f"**Email:** {user['email']}"
        )

        st.write(
            f"**Role:** {user['role']}"
        )

        st.divider()

        st.subheader(
            "🔐 Security"
        )

        st.success(
            "Authentication is handled by the "
            "secure FastAPI authentication service."
        )

        st.write(
            "Your password is stored as a secure "
            "bcrypt hash."
        )

        st.write(
            "Email verification uses OTP authentication."
        )

        st.divider()

        st.subheader(
            "ℹ️ StudyMate_GPT"
        )

        st.write(
            "AI-Powered Multi-Agent Learning Assistant"
        )

        st.caption(
            "Semester 5 AIOT Minor Project"
        )