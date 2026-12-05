import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

def render_login():
    st.title("📚 StudyMate_GPT")
    st.subheader("Welcome back")
    st.write("Sign in to your learning workspace.")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login", type="primary")

    if submit:
        try:
            response = requests.post(
                f"{API_URL}/auth/login",
                json={"email": email, "password": password},
                timeout=10
            )
            if response.ok:
                data = response.json()

                st.session_state.user = data["user"]
                st.session_state.access_token = data["access_token"]
                st.session_state.authenticated = True
                
                redirect = st.session_state.get("redirect_after_login")
                
                module_map = {
                    "chat" : "💬 AI Study Chat",
                    "pdf" : "📄 PDF Study Assistant",
                    "notes" : "📄 PDF Study Assistant",
                }
                
                st.session_state.selected_module = module_map.get(redirect, "🏠 Dashboard")
                
                st.session_state.redirect_after_login = None
                st.rerun()
            else:
                st.error(response.json().get("detail", "Login failed."))

        except requests.exceptions.RequestException:
            st.error(
                "Unable to connect to the server. "
                "Please check whether FastAPI is running."
            )
            
    st.divider()

    col1,col2 = st.columns(2)

    with col1:
        if st.button("Create a new account",use_container_width=True):
            st.session_state.auth_page = "register"
            st.rerun()
    with col2:
        if st.button("← Back to Home", use_container_width=True):
            st.session_state.auth_page = "home"
            st.session_state.redirect_after_login = None
            st.rerun()