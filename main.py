import streamlit as st
import requests
import time

# CONFIG
BASE_URL = "http://localhost:8000"  # FastAPI backend URL

st.set_page_config(page_title="PICTOGRAM", page_icon="📤", layout="centered")
st.title("📸 PICTOGRAM")

# USER REGISTRATION
st.subheader("📝 Register")

with st.form("register_form"):
    reg_email = st.text_input("Email")
    reg_password = st.text_input("Password", type="password")
    reg_submit = st.form_submit_button("Register")

    if reg_submit:
        payload = {
            "email": reg_email,
            "password": reg_password,
        }
        try:
            resp = requests.post(f"{BASE_URL}/auth/register", json=payload)
            if resp.status_code == 201:
                st.success("✅ Registered successfully! You can now log in.")
            elif resp.status_code == 400 and "exists" in resp.text.lower():
                st.warning("⚠️ User already exists. Please log in instead.")
            else:
                st.error(f"❌ Registration failed: {resp.text}")
        except Exception as e:
            st.error(f"Connection error: {e}")

st.divider()


# LOGIN SECTION
st.subheader("🔐 Login")

email = st.text_input("Login Email")
password = st.text_input("Login Password", type="password")

if st.button("Login"):
    try:
        data = {"username": email, "password": password}
        resp = requests.post(f"{BASE_URL}/auth/jwt/login", data=data)
        if resp.status_code == 200:
            token = resp.json().get("access_token")
            st.session_state["token"] = token
            st.success("✅ Login successful!")
            time.sleep(1)
            st.rerun()  # Refresh the app after login
        else:
            st.error(f"❌ Login failed: {resp.text}")
    except Exception as e:
        st.error(f"Error: {e}")


# LOGOUT SECTION
if "token" in st.session_state:
    if st.button("Logout"):
        del st.session_state["token"]
        st.success("✅ Logged out successfully.")
        time.sleep(1)
        st.rerun()

# UPLOAD SECTION
if "token" in st.session_state:
    headers = {"Authorization": f"Bearer {st.session_state['token']}"}

    st.divider()
    st.subheader("📷 Upload a new post")

    uploaded_file = st.file_uploader(
        "Choose an image or video", type=["jpg", "jpeg", "png", "mp4", "mpeg4"]
    )
    caption = st.text_input("Caption")

    if st.button("Upload"):
        if uploaded_file:
            files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
            data = {"caption": caption}
            try:
                resp = requests.post(
                    f"{BASE_URL}/upload", files=files, data=data, headers=headers
                )
                if resp.status_code == 200:
                    st.success("✅ Uploaded successfully!")
                    time.sleep(1)
                    st.rerun()  # Refresh feed automatically
                elif resp.status_code == 401:
                    st.error("❌ Unauthorized. Please log in again.")
                else:
                    st.error(f"Upload failed: {resp.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")
        else:
            st.warning("Please select a file to upload.")


    # FEED SECTION
    st.divider()
    st.subheader("📰 Feed")

    def load_feed():
        try:
            resp = requests.get(f"{BASE_URL}/feed", headers=headers)
            if resp.status_code == 200:
                posts = resp.json().get("posts", [])
                if not posts:
                    st.info("No posts yet.")
                else:
                    for post in posts:
                        st.markdown(f"**👤 {post['email']}**")
                        st.caption(post["caption"])
                        if post["file_type"] == "image":
                            st.image(post["url"], use_container_width=True)
                        elif post["file_type"] == "video":
                            st.video(post["url"])
                        st.write("---")
            elif resp.status_code == 401:
                st.error("❌ Unauthorized. Please log in again.")
            else:
                st.error(f"Could not load feed: {resp.text}")
        except Exception as e:
            st.error(f"Error loading feed: {e}")

    # Load feed by default
    load_feed()

    # Option to manually refresh
    if st.button("🔄 Refresh Feed"):
        st.rerun()

else:
    st.info("🔑 Please log in to upload or view posts.")
