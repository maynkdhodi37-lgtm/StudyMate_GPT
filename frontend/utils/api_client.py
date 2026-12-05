import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL","http://127.0.0.1:8000").rstrip("/")

def get_auth_headers():
    token = st.session_state.get("access_token")

    if not token:
        return {}

    return {"Authorization" : f"Bearer {token}"}

def api_request(method,endpoint, **kwargs):
    url = f"{API_URL}/{endpoint.lstrip('/')}"

    headers = kwargs.pop("headers", {})
    headers.update(get_auth_headers())

    kwargs.setdefault("timeout",15)

    return requests.request(
        method=method,
        url=url,
        headers=headers,
        **kwargs
    )
