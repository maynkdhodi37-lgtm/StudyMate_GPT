
import streamlit as st
import requests

from services.ai_service import generate_ai_response
from frontend.utils.api_client import api_request


def render_career_guidance():

    st.title("🎯 Career Guidance")

    if "user" not in st.session_state or not st.session_state.user:
        st.warning("Please login to access Career Guidance.")
        return

    st.write(
        "Discover suitable career paths, required skills "
        "and personalized learning roadmaps with AI."
    )

    st.divider()

    st.subheader("Tell us about yourself")

    with st.form("career_guidance_form"):

        interests = st.text_area(
            "Your Interests",
            placeholder="Example: Programming, AI, web development..."
        )

        skills = st.text_area(
            "Your Current Skills",
            placeholder="Example: Python, JavaScript, HTML, CSS..."
        )

        education_level = st.selectbox(
            "Education Level",
            [
                "12th Pass",
                "Diploma",
                "BCA",
                "B.Tech",
                "MCA",
                "Other"
            ]
        )

        submitted = st.form_submit_button(
            "Generate Career Guidance",
            use_container_width=True
        )

    if submitted:

        if not interests.strip() or not skills.strip():
            st.warning("Please enter your interests and skills.")

        else:

            prompt = f"""
You are an expert career guidance counsellor.

Analyze the following student profile:

Interests: {interests}
Current Skills: {skills}
Education Level: {education_level}

Prepare personalized career guidance using these sections:

1. Suitable Career Options
   Suggest 3-5 realistic career options with explanations.

2. Recommended Career Path
   Explain the best-suited career path and possible job roles.

3. Required Skills and Technologies
   List technical and soft skills the student should develop.

4. Step-by-Step Learning Roadmap
   Create a practical beginner-to-advanced learning roadmap.

5. Projects and Practical Experience
   Suggest projects and practical activities.

6. Job Preparation
   Explain how to prepare for internships, interviews and jobs.

7. Final Recommendation
   Recommend the most suitable option and explain why.

Use simple English, clear headings and bullet points.
Be realistic. Do not guarantee jobs or salaries.
"""

            with st.spinner("AI is analyzing your career profile..."):

                try:

                    career_result = generate_ai_response([
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ])

                    save_response = api_request(
                        "POST",
                        "/career/generate",
                        json={
                            "interests": interests.strip(),
                            "skills": skills.strip(),
                            "education_level": education_level,
                            "career_result": career_result
                        }
                    )

                    st.session_state.career_result = career_result

                    if save_response.status_code == 200:
                        st.success("Career guidance generated and saved!")
                        
                        activity_response = api_request(
                            "POST","/career/activity",
                            json={
                                "title": "Career Guidance Generated",
                                "details": (
                                    f"Interests: {interests.strip()} | "
                                    f"Education: {education_level}"
                                )})
                        if activity_response.status_code != 200:
                            st.warning("Career activity tracking failed.")
                    else:
                        st.warning("Career guidance generated, but database saving failed.")

                except requests.RequestException as error:
                    st.error(f"API connection error: {error}")

                except Exception as error:
                    st.error(f"Career guidance generation failed: {error}")

    if st.session_state.get("career_result"):

        st.divider()
        st.subheader("📋 Your Personalized Career Guidance")

        st.markdown(st.session_state.career_result)

    st.divider()
    render_career_history()

def render_career_history():

    st.subheader("📚 Previous Career Guidance")

    try:
        response = api_request("GET", "/career/history")
        response.raise_for_status()

        history = response.json().get("history", [])

    except requests.RequestException:
        st.error("Unable to load career history.")
        return

    if not history:
        st.info("No career guidance history found.")
        return

    for record in history:

        with st.expander(
            f"Career Guidance #{record['id']} - {record['created_at']}"
        ):

            st.write("**Interests:**", record["interests"])
            st.write("**Skills:**", record["skills"])
            st.write("**Education:**", record["education_level"])

            st.divider()

            st.markdown(record["career_result"])

    st.divider()

    if st.button("🗑️ Clear Career History"):

        try:
            delete_response = api_request(
                "DELETE",
                "/career/history"
            )

            delete_response.raise_for_status()

            st.success("Career history cleared successfully!")
            st.rerun()

        except requests.RequestException:
            st.error("Unable to clear career history.")
        