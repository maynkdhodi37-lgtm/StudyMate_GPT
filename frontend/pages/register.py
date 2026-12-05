import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

def render_register():
    st.title("📝 Create StudyMate_GPT Account")
    st.write("Verify your email before creating your account.")

    if "registration_email" not in st.session_state:
        st.session_state.registration_email = ""
    if "otp_verified" not in st.session_state:
        st.session_state.otp_verified = False

    with st.form("registration_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")
        role = st.selectbox("Role", ["Student", "Teacher"])
        
        send_otp = st.form_submit_button("Send OTP", type="primary")

    if send_otp:
        if password != confirm:
            st.error("Passwords do not match.")
        elif not name or not email:
            st.error("Please fill all fields.")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/auth/send-otp",
                    json={"email": email},
                    timeout=15
                )
                if response.ok:
                    st.session_state.registration_email = email
                    st.session_state.pending_registration = {
                        "name": name,
                        "email": email,
                        "password": password,
                        "role": role,
                    }
                    st.success("OTP sent to your email.")
                else:
                    st.error(response.json().get("detail", "Unable to send OTP."))
            except requests.RequestException:
                st.error("Authentication server is not running.")

    if st.session_state.registration_email:
        st.divider()
        st.subheader("Verify Email")

        otp = st.text_input("6-digit OTP", max_chars=6)

        if st.button("Verify OTP"):
            try:
                response = requests.post(
                    f"{API_URL}/auth/verify-otp",
                    json={
                        "email": st.session_state.registration_email,
                        "otp": otp
                    },
                    timeout=10
                )
                if response.ok:
                    st.session_state.otp_verified = True
                    st.success("Email verified.")
                else:
                    st.error(response.json().get("detail", "Invalid OTP."))
            except requests.RequestException:
                st.error("Authentication server is not running.")

    if st.session_state.otp_verified:
        if st.button("Complete Registration", type="primary"):
            data = st.session_state.pending_registration
            try:
                response = requests.post(
                    f"{API_URL}/auth/register",
                    json=data,
                    timeout=10
                )
                if response.ok:
                    st.success("Registration successful. You can now login.")
                    st.session_state.registration_email = ""
                    st.session_state.otp_verified = False
                    st.session_state.auth_page = "login"
                    st.rerun()
                else:
                    st.error(response.json().get("detail", "Registration failed."))
            except requests.RequestException:
                st.error("Authentication server is not running.")

    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Already have an account? Login", use_container_width=True):
            st.session_state.auth_page = "login"
            st.rerun()
            
    with col2:
        if st.button("← Back to Home", use_container_width=True):
            st.session_state.auth_page = "home"
            st.session_state.redirect_after_login = None
            st.rerun()

