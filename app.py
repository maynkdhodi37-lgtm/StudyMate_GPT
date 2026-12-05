import streamlit as st
from pathlib import Path
from frontend.pages.home import render_home
from frontend.pages.login import render_login
from frontend.pages.register import render_register
from frontend.pages.dashboard import render_dashboard
from frontend.pages.admin_dashboard import render_admin_dashboard

def load_css():
    css_file = Path(__file__).parent / "frontend" / "assets" / "style.css"

    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as file:
            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )

st.set_page_config(
    page_title="StudyMate_GPT",
    page_icon="📚",
    layout="wide",
)
load_css()
#initialize session state

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False


if "user" not in st.session_state:
    st.session_state.user = None


if "auth_page" not in st.session_state:
    st.session_state.auth_page = "home"

if "redirect_after_login" not in st.session_state:
    st.session_state.redirect_after_login = None

#reset invalid authentication state
if st.session_state.authenticated and st.session_state.user is None:
    st.session_state.authenticated = False
    st.session_state.auth_page = "home"

#Main navigation

if st.session_state.authenticated:
    user = st.session_state.user

    if user.get("role") == "Admin":
        render_admin_dashboard()
    else:
        render_dashboard()

elif st.session_state.auth_page == "login":
    render_login()

elif st.session_state.auth_page == "register":
    render_register()
else:

    render_home()