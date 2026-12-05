
import streamlit as st
import requests
from datetime import date

from frontend.utils.api_client import api_request


def render_study_planner():

    st.title("📅 Study Planner")
    st.caption(
        "Organize your subjects, manage study tasks "
        "and track your progress."
    )

    st.divider()

    # Check user session
    user = st.session_state.get("user")

    if not user:
        st.warning("User session not found.")
        return

    # Load tasks from backend
    try:
        response = api_request("GET", "/planner/tasks")
        response.raise_for_status()

        tasks = response.json()["tasks"]

        if not isinstance(tasks, list):
            st.error("Invalid task data received.")
            return

    except requests.exceptions.RequestException:
        st.error("Unable to load study tasks.")
        return

    except (KeyError, ValueError, TypeError):
        st.error("Invalid Study Planner response.")
        return

    # Task statistics
    total = len(tasks)
    completed = sum(
        1 for task in tasks
        if task["status"] == "Completed"
    )
    pending = total - completed

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total)
    col2.metric("Completed", completed)
    col3.metric("Pending", pending)

    st.progress(
        completed / total if total else 0
    )

    st.divider()

    # Add new task
    st.subheader("➕ Add New Study Task")

    with st.form("add_study_task_form"):

        subject = st.text_input(
            "Subject",
            placeholder="Example: Artificial Intelligence"
        )

        topic = st.text_input(
            "Topic",
            placeholder="Example: Machine Learning"
        )

        due_date = st.date_input(
            "Due Date",
            value=date.today()
        )

        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High"],
            index=1
        )

        submitted = st.form_submit_button(
            "Add Study Task",
            use_container_width=True
        )

        if submitted:

            if not subject.strip() or not topic.strip():
                st.warning(
                    "Please enter both subject and topic."
                )

            else:
                try:
                    response = api_request(
                        "POST",
                        "/planner/tasks",
                        json={
                            "subject": subject.strip(),
                            "topic": topic.strip(),
                            "due_date": due_date.isoformat(),
                            "priority": priority
                        }
                    )

                    response.raise_for_status()

                    st.success("Study task added successfully.")
                    st.rerun()

                except requests.exceptions.RequestException:
                    st.error("Unable to add study task.")

    st.divider()

    # Study task list
    st.subheader("📚 Your Study Tasks")

    if not tasks:
        st.info(
            "No study tasks yet. "
            "Add your first task above."
        )
        return

    # Edit selected task
    edit_task = st.session_state.get("planner_edit_task")

    if edit_task:

        st.subheader("✏️ Edit Study Task")

        with st.form("edit_study_task_form"):

            edit_subject = st.text_input(
                "Subject",
                value=edit_task["subject"],
                key="edit_subject"
            )

            edit_topic = st.text_input(
                "Topic",
                value=edit_task["topic"],
                key="edit_topic"
            )

            edit_due_date = st.date_input(
                "Due Date",
                value=date.fromisoformat(edit_task["due_date"]),
                key="edit_due_date"
            )

            priorities = ["Low", "Medium", "High"]

            edit_priority = st.selectbox(
                "Priority",
                priorities,
                index=priorities.index(edit_task["priority"]),
                key="edit_priority"
            )

            statuses = ["Pending", "Completed"]

            edit_status = st.selectbox(
                "Status",
                statuses,
                index=statuses.index(edit_task["status"]),
                key="edit_status"
            )

            save_edit = st.form_submit_button(
                "Save Changes",
                use_container_width=True
            )

            cancel_edit = st.form_submit_button(
                "Cancel",
                use_container_width=True
            )

            if save_edit:

                if not edit_subject.strip() or not edit_topic.strip():
                    st.warning("Subject and topic are required.")

                else:
                    try:
                        response = api_request(
                            "PUT",
                            f"/planner/tasks/{edit_task['id']}",
                            json={
                                "subject": edit_subject.strip(),
                                "topic": edit_topic.strip(),
                                "due_date": edit_due_date.isoformat(),
                                "priority": edit_priority,
                                "status": edit_status
                            }
                        )

                        response.raise_for_status()

                        st.session_state.pop(
                            "planner_edit_task",
                            None
                        )

                        st.success("Task updated successfully.")
                        st.rerun()

                    except requests.exceptions.RequestException:
                        st.error("Unable to update task.")

            if cancel_edit:
                st.session_state.pop(
                    "planner_edit_task",
                    None
                )
                st.rerun()

        st.divider()

    # Display tasks
    for task in tasks:

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown(f"**{task['subject']}**")
                st.write(task["topic"])

                st.caption(
                    f"Due: {task['due_date']} | "
                    f"Priority: {task['priority']} | "
                    f"Status: {task['status']}"
                )

            with col2:

                if task["status"] == "Completed":
                    st.success("Completed")
                else:
                    st.warning("Pending")

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "✏️ Edit",
                    key=f"edit_task_{task['id']}",
                    use_container_width=True
                ):
                    st.session_state.planner_edit_task = task
                    st.rerun()

            with col2:

                if st.button(
                    "🗑️ Delete",
                    key=f"delete_task_{task['id']}",
                    use_container_width=True
                ):

                    try:
                        response = api_request(
                            "DELETE",
                            f"/planner/tasks/{task['id']}"
                        )

                        response.raise_for_status()

                        st.success("Task deleted successfully.")
                        st.rerun()

                    except requests.exceptions.RequestException:
                        st.error("Unable to delete task.")
