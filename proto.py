import streamlit as st
import pandas as pd
import random

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(layout="wide")

# ---------------------------
# SESSION INIT
# ---------------------------
if "users" not in st.session_state:
    st.session_state.users = {}

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "history" not in st.session_state:
    st.session_state.history = []

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user" not in st.session_state:
    st.session_state.current_user = None

# ---------------------------
# SIDEBAR NAVIGATION
# ---------------------------
st.sidebar.title("🔗 Navigation")
page = st.sidebar.radio("Go to", [
    "Login",
    "Register Volunteer",
    "Add Task",
    "Dashboard",
    "Smart Matching"
])

# ---------------------------
# LOGIN PAGE
# ---------------------------
if page == "Login":
    st.title("🔐 Login")

    name = st.text_input("Enter your name")

    if st.button("Login"):
        if name in st.session_state.users:
            st.session_state.logged_in = True
            st.session_state.current_user = name
            st.success("Logged in successfully!")
        else:
            st.error("User not found. Please register first.")

# ---------------------------
# REGISTER VOLUNTEER
# ---------------------------
elif page == "Register Volunteer":
    st.title("👤 Register Volunteer")

    with st.form("register"):
        name = st.text_input("Name")
        skills = st.text_input("Skills")
        location = st.text_input("Location")
        availability = st.selectbox("Availability", ["Weekdays", "Weekends", "Full-time"])

        submitted = st.form_submit_button("Register")

        if submitted:
            st.session_state.users[name] = {
                "name": name,
                "skills": skills,
                "location": location,
                "availability": availability
            }
            st.success("✅ Volunteer Registered!")

# ---------------------------
# ADD TASK
# ---------------------------
elif page == "Add Task":
    st.title("➕ Add Task")

    with st.form("task_form"):
        task_name = st.text_input("Task Name")
        location = st.text_input("Location")
        skill = st.text_input("Required Skill")
        urgency = st.selectbox("Urgency", ["Low", "Medium", "High"])

        submitted = st.form_submit_button("Create Task")

        if submitted:
            st.session_state.tasks.append({
                "task": task_name,
                "location": location,
                "skill": skill,
                "urgency": urgency
            })
            st.success("✅ Task Created!")

# ---------------------------
# DASHBOARD
# ---------------------------
elif page == "Dashboard":

    if not st.session_state.logged_in:
        st.warning("⚠️ Please login first!")
        st.stop()

    user = st.session_state.users.get(st.session_state.current_user)

    st.title("📊 Dashboard")
    st.subheader(f"Welcome {user['name']} 👋")

    col1, col2 = st.columns(2)
    col1.metric("👥 Volunteers", len(st.session_state.users))
    col2.metric("📌 Tasks", len(st.session_state.tasks))

    # Show tasks
    st.markdown("### 📋 Available Tasks")
    if st.session_state.tasks:
        st.write(pd.DataFrame(st.session_state.tasks))
    else:
        st.info("No tasks available")

    # ---------------------------
    # MATCHING LOGIC
    # ---------------------------
    def calculate_score(user, task):
        score = 0

        if task["skill"].lower() in user["skills"].lower():
            score += 50

        if task["location"].lower() == user["location"].lower():
            score += 30

        if task["urgency"] == "High":
            score += 30
        elif task["urgency"] == "Medium":
            score += 15

        return score

    # ---------------------------
    # TASK ASSIGNMENT
    # ---------------------------
    if st.button("🎯 Get Best Task"):
        if st.session_state.tasks:
            scored_tasks = []

            for t in st.session_state.tasks:
                score = calculate_score(user, t)
                scored_tasks.append((t, score))

            # sort by score
            scored_tasks.sort(key=lambda x: x[1], reverse=True)

            best_task, best_score = scored_tasks[0]

            st.success("✅ Task Assigned!")

            st.markdown(f"""
            ### 📌 Task: {best_task['task']}
            📍 Location: {best_task['location']}  
            ⚡ Urgency: {best_task['urgency']}  
            🧠 Skill: {best_task['skill']}  
            ⭐ Match Score: {best_score}%
            """)

            st.session_state.history.append(best_task)

            # show top 3
            st.markdown("### 🥇 Top Matches")
            for i, (task_item, score) in enumerate(scored_tasks[:3], 1):
                st.write(f"{i}. {task_item['task']} — Score: {score}")

        else:
            st.warning("No tasks available")

    # ---------------------------
    # HISTORY
    # ---------------------------
    st.markdown("### 📜 Assignment History")
    if st.session_state.history:
        st.write(pd.DataFrame(st.session_state.history))

# ---------------------------
# SMART MATCHING PAGE
# ---------------------------
elif page == "Smart Matching":

    st.title("🧠 Smart Matching System")

    task_input = st.text_area("Enter Task Description")

    if st.button("Find Matches"):

        if not task_input:
            st.warning("Enter a task description")
        else:
            if st.session_state.users:

                results = []

                for v in st.session_state.users.values():
                    score = 0

                    if v["location"].lower() in task_input.lower():
                        score += 30

                    if any(skill.strip().lower() in task_input.lower() for skill in v["skills"].split(",")):
                        score += 50

                    if v["availability"] == "Full-time":
                        score += 20

                    results.append((v["name"], score))

                results.sort(key=lambda x: x[1], reverse=True)

                st.success("Top Matches:")

                for name, score in results:
                    st.write(f"👤 {name} — Match Score: {score}")

            else:
                st.warning("No volunteers registered yet")

# ---------------------------
# MOTIVATION
# ---------------------------
if st.sidebar.button("🎲 Motivation"):
    quotes = [
        "Your help can save lives ❤️",
        "Small actions create big impact 🌍",
        "Be the reason someone smiles today 😊"
    ]
    st.sidebar.success(random.choice(quotes))

# ---------------------------
# FOOTER
# ---------------------------
st.markdown("---")
st.caption("Smart Resource Allocation System 🤝")