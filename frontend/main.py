
import streamlit as st

from config import APP_TITLE, APP_SUBTITLE
from services.api_client import APIClient


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)


def login():
    st.title("Sanad")
    st.caption(APP_SUBTITLE)
    st.divider()

    _, center, _ = st.columns([1, 1.2, 1])

    with center:
        st.subheader("Welcome Back")
        st.write("Sign in to access your support dashboard.")

        with st.form("login_form"):
            email = st.text_input(
                "Email Address",
                placeholder="employee@kemetmarket.com"
            )

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if submitted:
            if not email or not password:
                st.warning("Please enter your email and password.")
                return

            try:
                client = APIClient()

                response = client.post(
                    "/api/v1/auth/login",
                    json={
                        "email": email,
                        "password": password
                    }
                )

                st.session_state["access_token"] = response["access_token"]
                st.rerun()

            except RuntimeError as error:
                st.error(str(error))

            except (KeyError, TypeError):
                st.error("Unexpected login response from the API.")


def get_current_user():
    client = APIClient(
        token=st.session_state["access_token"]
    )

    try:
        return client.get("/api/v1/auth/me")

    except RuntimeError as error:
        st.error(f"Authentication verification failed: {error}")
        st.session_state.clear()
        st.rerun()


def dashboard(user):
    st.title("Sanad Dashboard")
    st.caption(APP_SUBTITLE)

    st.sidebar.title("Sanad")
    st.sidebar.caption("Customer Support Intelligence")
    st.sidebar.divider()

    st.sidebar.success("Authenticated")

    st.sidebar.write(f"**Name:** {user['full_name']}")
    st.sidebar.write(f"**Role:** {user['role'].replace('_', ' ').title()}")

    st.sidebar.write(
        f"**Account:** {'Active' if user['is_active'] else 'Inactive'}"
    )

    st.sidebar.divider()

    page = st.sidebar.radio(
        "Navigation",
        [
            "Overview",
            "Tickets",
            "AI Recommendations",
            "Knowledge Base"
        ]
    )

    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    st.subheader(f"Welcome, {user['full_name']}!")

    if not user["is_active"]:
        st.error("Your account is inactive.")
        return

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Account Status", "Active")

    with col2:
        st.metric("User Role", user["role"].replace("_", " ").title())

    with col3:
        st.metric("User ID", user["id"])

    st.divider()

    if page == "Overview":
        st.subheader("Overview")
        st.info("Your support workspace is ready.")

    elif page == "Tickets":
        st.subheader("Ticket Management")
        st.info("Ticket dashboard will be implemented next.")

    elif page == "AI Recommendations":
        st.subheader("AI Recommendations")
        st.info("AI recommendation management will be implemented next.")

    elif page == "Knowledge Base":
        st.subheader("Knowledge Base")
        st.info("Knowledge Base management will be implemented next.")


def main():
    if "access_token" not in st.session_state:
        login()
        return

    user = get_current_user()

    if user:
        dashboard(user)


if __name__ == "__main__":
    main()
