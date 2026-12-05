import streamlit as st
import json
import re

from services.ai_service import generate_ai_response
from database.db import (
    save_quiz_history,
    get_quiz_history,
    clear_quiz_history,
    add_activity
)


def parse_quiz_response(response):
    """Extract and validate AI-generated quiz JSON."""

    if not response:
        raise ValueError("AI returned an empty response.")

    response = response.strip()

    # Remove Markdown code fences if present.
    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response,
        flags=re.IGNORECASE
    ).strip()

    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("AI response does not contain valid JSON.")

    data = json.loads(response[start:end + 1])
    questions = data.get("questions")

    if not isinstance(questions, list) or not questions:
        raise ValueError("No questions were generated.")

    validated_questions = []

    for question in questions:

        options = question.get("options")
        correct_answer = str(
            question.get("correct_answer", "")
        ).strip().upper()

        if not isinstance(options, dict):
            raise ValueError("Invalid question options.")

        if set(options.keys()) != {"A", "B", "C", "D"}:
            raise ValueError("Each question must have four options: A, B, C and D.")

        if correct_answer not in {"A", "B", "C", "D"}:
            raise ValueError("Invalid correct answer.")

        if not question.get("question"):
            raise ValueError("Question text is missing.")

        if not question.get("explanation"):
            raise ValueError("Question explanation is missing.")

        validated_questions.append({
            "question": str(question["question"]),
            "options": {
                key: str(options[key])
                for key in ["A", "B", "C", "D"]
            },
            "correct_answer": correct_answer,
            "explanation": str(question["explanation"])
        })

    return validated_questions


def render_quiz_generator():

    st.title("❓ Quiz Generator")
    st.write("Generate AI-powered MCQ quizzes and test your knowledge.")

    st.divider()

    user = st.session_state.get("user")

    if not user:
        st.warning("Please log in to use Quiz Generator.")
        return

    # Initialize page state.
    if "quiz_questions" not in st.session_state:
        st.session_state.quiz_questions = None

    if "quiz_result" not in st.session_state:
        st.session_state.quiz_result = None

    # Quiz configuration.
    st.subheader("⚙️ Create Your Quiz")

    with st.form("quiz_generator_form"):

        topic = st.text_input(
            "Enter Topic",
            placeholder="Example: Python Programming"
        )

        col1, col2 = st.columns(2)

        with col1:
            difficulty = st.selectbox(
                "Difficulty Level",
                ["Easy", "Medium", "Hard"]
            )

        with col2:
            number_of_questions = st.selectbox(
                "Number of Questions",
                [5, 10, 15, 20]
            )

        generate_quiz = st.form_submit_button(
            "✨ Generate Quiz",
            type="primary",
            use_container_width=True
        )

    if generate_quiz:

        if not topic.strip():
            st.warning("Please enter a topic first.")

        else:

            prompt = f"""
Generate exactly {number_of_questions} multiple-choice questions.

Topic: {topic}
Difficulty: {difficulty}

Return ONLY valid JSON. Do not include Markdown or additional text.

Use this exact structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": {{
                "A": "First option",
                "B": "Second option",
                "C": "Third option",
                "D": "Fourth option"
            }},
            "correct_answer": "A",
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

Requirements:
- Generate exactly {number_of_questions} questions.
- Every question must have four distinct options.
- Only one option must be correct.
- correct_answer must contain only A, B, C or D.
- Explanations must be accurate and student-friendly.
- Avoid duplicate questions.
- Match the requested difficulty.
"""

            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            try:
                with st.spinner("🤖 Generating your quiz..."):

                    response = generate_ai_response(messages)

                    questions = parse_quiz_response(response)

                    if len(questions) != number_of_questions:
                        raise ValueError(
                            f"Expected {number_of_questions} questions, "
                            f"but received {len(questions)}."
                        )

                    st.session_state.quiz_questions = {
                        "topic": topic.strip(),
                        "difficulty": difficulty,
                        "questions": questions
                    }

                    st.session_state.quiz_result = None

                    st.rerun()

            except Exception as error:
                st.error(f"Quiz generation failed: {error}")

    # Display generated quiz.
    quiz = st.session_state.quiz_questions

    if quiz:

        st.divider()
        st.subheader(f"📝 Quiz: {quiz['topic']}")

        st.caption(
            f"Difficulty: {quiz['difficulty']} | "
            f"Questions: {len(quiz['questions'])}"
        )

        result = st.session_state.quiz_result

        if result is None:

            with st.form("quiz_answer_form"):

                answers = {}

                for index, question in enumerate(
                    quiz["questions"], start=1
                ):

                    st.markdown(f"### Q{index}. {question['question']}")

                    options = question["options"]

                    answers[index] = st.radio(
                        f"Choose your answer for Question {index}",
                        options=["Select an answer"] + [
                            f"{key}. {value}"
                            for key, value in options.items()
                        ],
                        key=f"quiz_answer_{index}",
                        label_visibility="collapsed"
                    )

                    st.divider()

                submitted = st.form_submit_button(
                    "✅ Submit Quiz",
                    type="primary",
                    use_container_width=True
                )

            if submitted:

                unanswered = [
                    number
                    for number, answer in answers.items()
                    if answer == "Select an answer"
                ]

                if unanswered:
                    st.warning(
                        f"Please answer all questions. "
                        f"Unanswered: {len(unanswered)}"
                    )

                else:

                    score = 0
                    answer_details = []

                    for index, question in enumerate(
                        quiz["questions"], start=1
                    ):

                        selected = answers[index][0]
                        correct = question["correct_answer"]

                        is_correct = selected == correct

                        if is_correct:
                            score += 1

                        answer_details.append({
                            "question_number": index,
                            "selected_answer": selected,
                            "correct_answer": correct,
                            "is_correct": is_correct
                        })

                    result = {
                        "score": score,
                        "total": len(quiz["questions"]),
                        "answers": answer_details
                    }

                    try:
                        save_quiz_history(
                            user_id=user["id"],
                            topic=quiz["topic"],
                            difficulty=quiz["difficulty"],
                            total_questions=result["total"],
                            score=result["score"],
                            quiz_data={
                                "questions": quiz["questions"],
                                "answers": answer_details
                            }
                        )

                        add_activity(
                            user["id"],
                            "quiz",
                            quiz["topic"],
                            f"Score: {score}/{result['total']}"
                        )

                        st.session_state.quiz_result = result
                        st.rerun()

                    except Exception as error:
                        st.error(f"Unable to save quiz result: {error}")

        else:

            percentage = (
                result["score"] / result["total"]
            ) * 100

            st.subheader("🏆 Your Quiz Result")

            col1, col2, col3 = st.columns(3)

            col1.metric("Score", f"{result['score']}/{result['total']}")
            col2.metric("Percentage", f"{percentage:.1f}%")
            col3.metric(
                "Correct Answers",
                result["score"]
            )

            st.progress(percentage / 100)

            if percentage >= 80:
                st.success("Excellent performance!")
            elif percentage >= 50:
                st.info("Good effort! Keep practicing.")
            else:
                st.warning("Keep learning and try again.")

            st.divider()
            st.subheader("📖 Answer Review")

            for index, question in enumerate(
                quiz["questions"], start=1
            ):

                answer = result["answers"][index - 1]
                correct = answer["correct_answer"]

                with st.expander(
                    f"Question {index} — "
                    f"{'✅ Correct' if answer['is_correct'] else '❌ Incorrect'}"
                ):

                    st.write(question["question"])

                    st.write(
                        f"**Your answer:** "
                        f"{answer['selected_answer']}"
                    )

                    st.write(
                        f"**Correct answer:** "
                        f"{correct}. {question['options'][correct]}"
                    )

                    st.info(
                        f"**Explanation:** {question['explanation']}"
                    )

            if st.button(
                "🔄 Generate Another Quiz",
                type="primary",
                use_container_width=True
            ):
                st.session_state.quiz_questions = None
                st.session_state.quiz_result = None
                st.rerun()

    # Quiz history.
    st.divider()
    st.subheader("🕘 Quiz History")

    history = get_quiz_history(user["id"], limit=20)

    if history:

        if st.button("🗑️ Clear Quiz History"):
            clear_quiz_history(user["id"])
            st.success("Quiz history cleared.")
            st.rerun()

        for item in history:

            with st.expander(
                f"{item['topic']} | {item['difficulty']} | "
                f"{item['score']}/{item['total_questions']} | "
                f"{item['created_at']}"
            ):

                percentage = (
                    item["score"] / item["total_questions"]
                ) * 100

                st.write(f"**Score:** {item['score']}/{item['total_questions']}")
                st.write(f"**Percentage:** {percentage:.1f}%")

    else:
        st.info("No quiz history found yet.")
