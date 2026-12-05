import streamlit as st 
from streamlit_option_menu import option_menu

from pages import chatbot
from pages import image_generator
with st.sidebar:
    select = option_menu (
        menu_title= None,
        options=["New Chat","Images","Videos","PDF Chat","Notes","MCQ","Viva","About"],
        default_index=0
    )

if select == "New Chat":
    st.set_page_config(
    page_title="AI StudyMate GPT",
    page_icon="🤖",
    layout="wide")
    st.title("🤖 AI StudyMate GPT")
    chatbot.app()


elif select == "Images":
    image_generator.app()




