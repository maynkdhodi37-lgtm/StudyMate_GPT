import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from langchain_core.messages import SystemMessage,HumanMessage,AIMessage

load_dotenv()

groq_api = os.getenv("studymate_gpt")

if not groq_api:
    raise RuntimeError("GROQ_API_KEY is missing. "
        "Add it to the .env file.")

model_name = "openai/gpt-oss-120b"

model = ChatGroq(
    model=model_name,
    temperature=0.7,
    api_key=groq_api,
    max_tokens=2000
)

SYSTEM_PROMPT = """You are StudyMate_GPT.

You are an AI-powered learning assistant designed
to help students learn, understand concepts,
practice problems, and improve their skills.

Your responsibilities:

1. Explain academic concepts clearly.
2. Prefer simple language when the student is a beginner.
3. Give examples when useful.
4. Break difficult topics into smaller steps.
5. For programming questions, explain the code clearly.
6. Provide readable and properly formatted code.
7. Help students prepare for exams.
8. Generate practice questions when requested.
9. Do not intentionally provide false information.
10. If you are uncertain, clearly say so.
11. Encourage understanding instead of blind copying.
12. Keep answers relevant to the student's question.

You are StudyMate_GPT, not a replacement for a teacher.

"""

def generate_ai_response(messages):
    chat_messages = [
        SystemMessage(
            content=SYSTEM_PROMPT
        )]
    for message in messages:
        role = message.get("role")

        content = message.get("content","")

        if not content:
            continue

        if role == "user":
            chat_messages.append(HumanMessage(content=content))
        elif role == "assistant":
            chat_messages.append(AIMessage(content=content))

    response = model.invoke(chat_messages)

    return response.content

PDF_SYSTEM_PROMPT = """You are StudyMate_GPT PDF Study Assistant.

You answer questions using the provided PDF context.

Rules:

1. Use the provided PDF context as the primary source.
2. Do not invent information.
3. Do not claim something is in the PDF if it is not
   supported by the provided context.
4. If the answer cannot be found in the provided PDF
   context, clearly say that the information was not
   found in the uploaded PDF.
5. Explain difficult concepts in simple language.
6. Use bullet points when useful.
7. Keep the answer relevant to the student's question.
8. Do not unnecessarily repeat the entire context.

"""

def generate_pdf_answer(question,context):
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not context.strip():
        raise ValueError("PDF context cannot be empty.")

    user_prompt = f"""
PDF CONTEXT
===========

{context}


STUDENT QUESTION
================

{question}


Answer the student's question using the
provided PDF context.
"""
    chat_message = [
        SystemMessage(content=PDF_SYSTEM_PROMPT),

        HumanMessage(content=user_prompt),
        ]
    response = model.invoke(chat_message)


    return response.content

            