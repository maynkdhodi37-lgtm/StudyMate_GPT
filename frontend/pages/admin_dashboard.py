import streamlit as st
import requests
from frontend.utils.api_client import api_request
import html
import pandas as pd
def render_admin_dashboard():

    user = st.session_state.get("user")

    if not user or user.get("role") != "Admin":
        st.error("Access denied. Admin account required.")
        st.stop()

    st.title("🛡️ Admin Dashboard")
    st.caption("StudyMate GPT | Administration Panel")

    st.divider()

    # Dashboard statistics
    try:
        response = api_request("GET", "/admin/stats")
        response.raise_for_status()
        state = response.json()["stats"]

    except requests.exceptions.RequestException:
        st.error("Unable to load dashboard statistics. Please check the API server.")
        return

    except (KeyError,ValueError):
        st.error("Invalid response received from the server.")
        return
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Users", state["total_users"])
    col2.metric("Students", state["students"])
    col3.metric("Teachers", state["teachers"])
    col4.metric("Admins", state["admins"])

    st.divider()

    st.subheader("📊 Platform Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Activities", state["total_activities"])

    with col2:
        st.metric("Registered Users", state["total_users"])

    st.divider()

    # Registered users
    st.subheader("👥 Registered Users")

    try:
        response = api_request("GET", "/admin/users")
        response.raise_for_status()
        users = response.json()["users"]
        
    except requests.exceptions.RequestException:
        st.error("Unable to load registered users.")
        return
    except (KeyError, ValueError):
        st.error("Invalid users response received from the server.")
        return
    if users:
        # Convert API users data into a DataFrame
        users_df = pd.DataFrame(users)
        
        # Generate a properly structured HTML table
        table_html = users_df.to_html(
            index=False,
            escape=True,
            border=0,
            classes="sm-admin-table"
        )
        st.markdown(
            f'<div class="sm-admin-table-wrap">{table_html}</div>',
            unsafe_allow_html=True
        )
        


        st.divider()

        # Select user
        st.subheader("✏️ Edit User")

        selected_user = st.selectbox(
            "Select a user",
            users,
            format_func=lambda item: (
                f"{item['name']} | {item['role']} | ID: {item['id']}"
            ),
            key="admin_selected_user"
        )

        roles = ["Student", "Teacher", "Admin"]

        with st.form("edit_user_form"):

            new_name = st.text_input(
                "User Name",
                value=selected_user["name"]
            )

            new_role = st.selectbox(
                "User Role",
                roles,
                index=roles.index(selected_user["role"])
            )

            update_button = st.form_submit_button(
                "Update User",
                type="primary"
            )

            if update_button:
                try:
                    response = api_request(
                        "PUT",f"/admin/users/{selected_user['id']}",
                        json={
                            "name" : new_name,
                            "role" : new_role
                        })
                    
                    response.raise_for_status()
                
                except requests.exceptions.HTTPError as exc:
                    try:
                        message = exc.response.json().get("detail","Unable To Update User.")

                    except (ValueError,AttributeError):
                        message = "Unable To Update User."

                    st.error(message)
                except requests.exceptions.RequestException:
                    st.error("Unable To Connect To The API Server.")
        st.divider()

        # Delete user
        st.subheader("🗑️ Delete User")

        st.warning(
            "Deleting a user also permanently deletes their "
            "related chat, PDF, notes and activity history."
        )

        confirm_delete = st.checkbox(
            f"I confirm deletion of {selected_user['name']}",
            key="confirm_delete_user"
        )

        if st.button(
            "Delete Selected User",
            type="secondary",
            disabled=not confirm_delete
        ):
            try:
                response = api_request(
                    "DELETE",f"/admin/users/{selected_user['id']}"
                )

                response.raise_for_status()

                st.success(
                response.json().get(
                    "message",
                    "User Deleted Successfully."))

                st.rerun()
            except requests.exceptions.HTTPError as exc:
                try:
                    message = exc.response.json().get(
                        "detail", 
                        "Unable To Delete User."
                    )
                except (ValueError,AttributeError):
                    message = "Unable To Delete User."

                st.error(message)
            except requests.exceptions.RequestException:
                st.error("Unable To Connect To The API Server.")
    else:
        st.info("No users found.")

    st.divider()

    # Logout
    if st.button("🚪 Logout", type="primary"):

        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.pop("access_token",None)
        st.session_state.auth_page = "login"
        st.session_state.pop("selected_module", None)
        st.session_state.pop("redirect_after_login", None)
        st.rerun()
