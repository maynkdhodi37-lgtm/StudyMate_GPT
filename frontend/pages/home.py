
# import streamlit as st


# def render_home():
#     st.title("📚 Welcome to StudyMate GPT")

#     st.subheader("Your AI-Powered Learning Assistant")

#     st.write(
#         "Learn smarter with AI-powered tools designed "
#         "to support your academic journey."
#     )

#     st.divider()

#     st.header("Explore StudyMate GPT")

#     col1, col2 = st.columns(2)

#     with col1:
#         st.subheader("💬 AI Study Chat")
#         st.write("Ask questions and understand difficult topics.")

#         if st.button("Open AI Study Chat", type="primary"):
#             st.session_state.auth_page = "login"
#             st.session_state.redirect_after_login = "chat"
#             st.rerun()

#         st.subheader("📄 PDF Study Assistant")
#         st.write("Upload and understand your study materials.")

#         if st.button("Explore PDF Assistant"):
#             st.session_state.auth_page = "login"
#             st.session_state.redirect_after_login = "pdf"
#             st.rerun()

#     with col2:
#         st.subheader("📝 Notes Generator")
#         st.write("Generate structured notes for your subjects.")

#         if st.button("Explore Notes Generator"):
#             st.session_state.auth_page = "login"
#             st.session_state.redirect_after_login = "notes"
#             st.rerun()

#         st.subheader("🎯 More Learning Tools")
#         st.write("Explore quizzes, coding help and study planning.")

#     st.divider()

#     st.subheader("Already have an account?")

#     if st.button("Login"):
#         st.session_state.auth_page = "login"
#         st.rerun()

#     if st.button("Create Account"):
#         st.session_state.auth_page = "register"
#         st.rerun()

#     st.caption("StudyMate GPT | AI-Powered Learning Workspace")


import streamlit as st


def go_to_login(redirect=None):
    st.session_state.auth_page = "login"
    st.session_state.redirect_after_login = redirect
    st.rerun()


def go_to_register():
    st.session_state.auth_page = "register"
    st.rerun()


def render_home():

    # Hero section
    st.markdown(
        """
        <div class="hero-section">
            <div class="hero-badge">✦ AI POWERED LEARNING PLATFORM</div>
            <h1>Learn Smarter.<br><span>Achieve More.</span></h1>
            <p>
                Welcome to StudyMate GPT — your intelligent learning
                companion for studying, understanding and growing.
            </p>
            <div class="hero-caption">
                One workspace. Multiple AI study tools. Better learning.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    # Main action buttons
    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        if st.button(
            "🚀 Get Started",
            type="primary",
            use_container_width=True,
            key="home_get_started"
        ):
            go_to_login()

    with col2:
        if st.button(
            "Create Account",
            use_container_width=True,
            key="home_register"
        ):
            go_to_register()

    st.write("")
    st.markdown(
        '<div class="section-heading">'
        '<h2>Everything You Need to Learn</h2>'
        '<p>Explore your AI-powered academic workspace.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    # Feature cards
    features = [
        (
            "💬",
            "AI Study Chat",
            "Ask academic questions and understand difficult concepts.",
            "Interactive AI learning support"
        ),
        (
            "📄",
            "PDF Study Assistant",
            "Upload study materials and ask questions about your PDFs.",
            "Learn directly from documents"
        ),
        (
            "📝",
            "Notes Generator",
            "Create organized and easy-to-understand study notes.",
            "Structured learning notes"
        ),
        (
            "🎯",
            "Quiz Generator",
            "Practice your knowledge with AI-generated quizzes.",
            "Test your understanding"
        ),
        (
            "💻",
            "Coding Assistant",
            "Understand programming concepts and solve coding problems.",
            "Programming support"
        ),
        (
            "📅",
            "Study Planner",
            "Organize your study schedule and manage learning goals.",
            "Plan your progress"
        ),
    ]

    columns = st.columns(3)

    for index, feature in enumerate(features):
        icon, title, description, caption = feature

        with columns[index % 3]:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{icon}</div>
                    <h3>{title}</h3>
                    <p>{description}</p>
                    <div class="feature-caption">{caption}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    # Additional platform information
    st.markdown(
        """
        <div class="bottom-banner">
            <h2>Your Learning Journey Starts Here.</h2>
            <p>
                Sign in to access your personalized AI learning workspace
                and explore all available study tools.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        if st.button(
            "Login to StudyMate GPT",
            type="primary",
            use_container_width=True,
            key="home_bottom_login"
        ):
            go_to_login()

    st.markdown(
        """
        <div class="home-footer">
            StudyMate GPT · AI-Powered Multi-Agent Learning Assistant
            <br>
            Learn • Practice • Improve
        </div>
        """,
        unsafe_allow_html=True
    )
