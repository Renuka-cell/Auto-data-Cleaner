'''
import streamlit as st
import pandas as pd
import numpy as np

from src.cleaning import suggest_improvements, apply_cleaning_pipeline, df_stats
from src.codegen import generate_python_script
from src.db import save_upload_record, get_user_records
from src.utils import to_bytes_download
from src.auth import login_user, register_user, get_current_user

st.set_page_config(page_title="Auto Data Cleaner", layout="wide")

# =============================
# Sidebar: Authentication
# =============================
st.sidebar.title("🔑 Authentication")

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    choice = st.sidebar.radio("Login / Register", ["Login", "Register"])
    if choice == "Login":
        username = st.sidebar.text_input("Username")
        password = st.sidebar.text_input("Password", type="password")
        if st.sidebar.button("Login"):
            user = login_user(username, password)
            if user:
                st.session_state.user = user
                st.sidebar.success(f"Welcome back, {username}!")
            else:
                st.sidebar.error("Invalid credentials.")
    else:
        username = st.sidebar.text_input("New username")
        password = st.sidebar.text_input("New password", type="password")
        if st.sidebar.button("Register"):
            if register_user(username, password):
                st.sidebar.success("Registration successful. Please login.")
            else:
                st.sidebar.error("Username already exists.")
    st.stop()

# =============================
# Main Application
# =============================
user = st.session_state.user
st.title("📊 Auto Data Cleaner & Explainer")

uploaded = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if uploaded:
    if uploaded.name.endswith(".csv"):
        df = pd.read_csv(uploaded)
    else:
        df = pd.read_excel(uploaded)

    st.subheader("Data Preview")
    st.dataframe(df.head(200))

    with st.expander("Column summary (dtypes / missing / uniques)"):
        st.dataframe(df_stats(df))

    # Suggested cleaning steps
    st.subheader("Suggested cleaning steps")
    suggestions = suggest_improvements(df)
    options = {}
    for s in suggestions:
        key = s["id"]
        default = s.get("default", True)
        options[key] = st.checkbox(s["label"], value=default)
        if "columns" in s:
            options[f"{key}_cols"] = s["columns"]

    options["normalize_colnames"] = st.checkbox(
        "Normalize column names to snake_case", value=True
    )

    if st.button("Apply cleaning"):
        with st.spinner("Applying cleaning steps..."):
            cleaned_df, log, before_stats, after_stats = apply_cleaning_pipeline(df, options)
        st.success("Cleaning applied.")

        # Log
        st.subheader("Cleaning action log")
        for entry in log:
            st.write(f"- **{entry['step']}** — {entry['method']}: {entry['details']}")

        # Before/After stats
        st.subheader("Before / After column stats snapshot")
        combined = before_stats.join(
            after_stats, lsuffix="_before", rsuffix="_after", how="outer"
        ).fillna("")
        st.dataframe(combined)

        st.subheader("Cleaned data (preview)")
        st.dataframe(cleaned_df.head(200))

        # Persist history
        record_id = save_upload_record(
            user_id=user["id"], filename=uploaded.name, cleaned=True, log=log
        )

        # Download buttons
        original_name = uploaded.name
        file_type = "csv" if original_name.lower().endswith(".csv") else "xlsx"
        data_bytes = to_bytes_download(cleaned_df, file_type)
        dl_name = f"cleaned_{original_name}"
        st.download_button("Download cleaned dataset", data=data_bytes, file_name=dl_name)

        script = generate_python_script(log, uploaded.name, file_type)
        st.download_button(
            "Download reproducible Python script",
            data=script,
            file_name="repro_cleaning_script.py",
        )

        # Visualization suggestions
        st.subheader("Visualization suggestions (auto-generated)")
        nums = cleaned_df.select_dtypes(include=[np.number]).columns.tolist()
        if nums:
            st.write(f"Histogram suggestion for: **{nums[0]}**")
        if len(nums) >= 2:
            st.write(f"Scatter suggestion: **{nums[0]} vs {nums[1]}**")

# =============================
# Sidebar: History
# =============================
st.sidebar.subheader("📜 Your history")
records = get_user_records(user_id=user["id"])
if records:
    for r in records[-10:][::-1]:
        st.sidebar.write(f"{r['created_at']} - {r['filename']} - cleaned:{r['cleaned']}")
else:
    st.sidebar.write("No records yet.")
'''

import streamlit as st
import pandas as pd
import numpy as np

from src.cleaning import suggest_improvements, apply_cleaning_pipeline, df_stats
from src.codegen import generate_python_script
from src.db import save_upload_record, get_user_records
from src.utils import to_bytes_download
from src.auth import login_user, register_user  # auth.py should handle hashing

st.set_page_config(page_title="Auto Data Cleaner", layout="wide")

# =============================
# Sidebar: Authentication
# =============================
st.sidebar.title("🔑 Authentication")

# Initialize session user
if "user" not in st.session_state:
    st.session_state.user = None

# -----------------------------
# Show login/register form if not logged in
# -----------------------------
if st.session_state.user is None:
    choice = st.sidebar.radio("Login / Register", ["Login", "Register"])
    
    if choice == "Login":
        username = st.sidebar.text_input("Username")
        password = st.sidebar.text_input("Password", type="password")
        if st.sidebar.button("Login"):
            user = login_user(username, password)
            if user:
                st.session_state.user = user
                st.sidebar.success(f"Welcome back, {username}!")
            else:
                st.sidebar.error("Invalid credentials.")
    
    elif choice == "Register":
        username = st.sidebar.text_input("New username")
        password = st.sidebar.text_input("New password", type="password")
        if st.sidebar.button("Register"):
            if register_user(username, password):
                st.sidebar.success("Registration successful. Please login.")
            else:
                st.sidebar.error("Username already exists.")
    
    st.stop()  # stop app here if user is not logged in

# =============================
# Main Application UI (for logged-in users)
# =============================
user = st.session_state.user
st.title("📊 Auto Data Cleaner & Explainer")

# -----------------------------
# File upload section
# -----------------------------
uploaded = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if uploaded:
    if uploaded.name.endswith(".csv"):
        df = pd.read_csv(uploaded)
    else:
        df = pd.read_excel(uploaded)

    st.subheader("Data Preview")
    st.dataframe(df.head(200))

    with st.expander("Column summary (dtypes / missing / uniques)"):
        st.dataframe(df_stats(df))

    # -----------------------------
    # Suggested cleaning steps
    # -----------------------------
    st.subheader("Suggested cleaning steps")
    suggestions = suggest_improvements(df)
    options = {}
    for s in suggestions:
        key = s["id"]
        default = s.get("default", True)
        options[key] = st.checkbox(s["label"], value=default)
        if "columns" in s:
            options[f"{key}_cols"] = s["columns"]

    options["normalize_colnames"] = st.checkbox(
        "Normalize column names to snake_case", value=True
    )

    # -----------------------------
    # Apply cleaning pipeline
    # -----------------------------
    if st.button("Apply cleaning"):
        with st.spinner("Applying cleaning steps..."):
            cleaned_df, log, before_stats, after_stats = apply_cleaning_pipeline(df, options)
        st.success("Cleaning applied.")

        # Action log
        st.subheader("Cleaning action log")
        for entry in log:
            st.write(f"- **{entry['step']}** — {entry['method']}: {entry['details']}")

        # Before/After stats
        st.subheader("Before / After column stats snapshot")
        combined = before_stats.join(
            after_stats, lsuffix="_before", rsuffix="_after", how="outer"
        ).fillna("")
        st.dataframe(combined)

        # Cleaned data preview
        st.subheader("Cleaned data (preview)")
        st.dataframe(cleaned_df.head(200))

        # Persist history
        save_upload_record(user_id=user["id"], filename=uploaded.name, cleaned=True, log=log)

        # -----------------------------
        # Download cleaned dataset
        # -----------------------------
        file_type = "csv" if uploaded.name.lower().endswith(".csv") else "xlsx"
        data_bytes = to_bytes_download(cleaned_df, file_type)
        st.download_button("Download cleaned dataset", data=data_bytes, file_name=f"cleaned_{uploaded.name}")

        # -----------------------------
        # Generate reusable Python script
        # -----------------------------
        script = generate_python_script(log, uploaded.name, file_type)
        st.download_button(
            "Download reproducible Python script",
            data=script,
            file_name="repro_cleaning_script.py",
        )

        # -----------------------------
        # Visualization suggestions
        # -----------------------------
        st.subheader("Visualization suggestions (auto-generated)")
        nums = cleaned_df.select_dtypes(include=[np.number]).columns.tolist()
        if nums:
            st.write(f"Histogram suggestion for: **{nums[0]}**")
        if len(nums) >= 2:
            st.write(f"Scatter suggestion: **{nums[0]} vs {nums[1]}**")

# =============================
# Sidebar: History of uploaded files
# =============================
st.sidebar.subheader("📜 Your history")
records = get_user_records(user_id=user["id"])
if records:
    for r in records[-10:][::-1]:
        st.sidebar.write(f"{r['created_at']} - {r['filename']} - cleaned:{r['cleaned']}")
else:
    st.sidebar.write("No records yet.")
