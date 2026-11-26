import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import pickle
import hashlib
import secrets
import matplotlib.pyplot as plt

try:
    from pypdf import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

st.set_page_config(page_title="AI Career Guidance System", page_icon="🎓", layout="wide")

st.markdown("""
<style>
.stApp {background: linear-gradient(135deg, #eef2ff 0%, #f8fafc 55%, #f3e8ff 100%);}
[data-testid="stSidebar"] {background: linear-gradient(180deg, #312e81, #5b21b6);}
[data-testid="stSidebar"] * {color: white !important;}
.main-title {font-size: 34px; font-weight: 800; color: #312e81;}
.stButton > button {border-radius: 10px; font-weight: 600; min-height: 42px;}
</style>
""", unsafe_allow_html=True)

USERS_FILE = "users.json"
MODEL_FILE = "placement_model.pkl"

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4)

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()
    return f"{salt}${digest}"

def verify_password(password, saved):
    if isinstance(saved, str) and "$" in saved:
        salt, digest = saved.split("$", 1)
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()
        return secrets.compare_digest(check, digest)
    if isinstance(saved, str) and len(saved) == 64:
        return secrets.compare_digest(hashlib.sha256(password.encode()).hexdigest(), saved)
    return secrets.compare_digest(str(saved), password)

def load_model():
    if not os.path.exists(MODEL_FILE):
        return None, f"{MODEL_FILE} not found. Keep it in the same folder as app.py."
    try:
        with open(MODEL_FILE, "rb") as f:
            return pickle.load(f), None
    except Exception as e:
        return None, str(e)

def home():
    st.markdown('<div class="main-title">🎓 AI Career Guidance Dashboard</div>', unsafe_allow_html=True)
    st.write("Welcome! Explore career paths, assess skills and prepare for placements.")
    a, b, c = st.columns(3)
    a.metric("Career Guidance", "Available")
    b.metric("Placement Prediction", "Ready" if os.path.exists(MODEL_FILE) else "Model needed")
    c.metric("Learning Support", "Available")
    st.info("Choose a module from the sidebar.")

def placement_prediction():
    st.header("🎯 Placement Prediction")
    st.caption("Educational estimate only; this is not a placement guarantee.")
    cgpa = st.number_input("CGPA (0–10)", 0.0, 10.0, 7.0, 0.1, key="pred_cgpa")
    aptitude = st.number_input("Aptitude Score (0–100)", 0, 100, 70, key="pred_aptitude")
    communication = st.number_input("Communication Score (0–100)", 0, 100, 70, key="pred_communication")
    if st.button("Predict Placement", key="predict_button"):
        model, error = load_model()
        if error:
            st.error(error)
            st.info("Run train_model.py first.")
            return
        try:
            x = pd.DataFrame([[cgpa, aptitude, communication]],
                             columns=["CGPA", "Aptitude", "Communication"])
            result = model.predict(x)[0]
            st.write("Model output:", result)
            if int(result) == 1:
                st.success("The model estimates that you may be placement-ready.")
            else:
                st.warning("The model suggests improving your preparation.")
            if hasattr(model, "predict_proba"):
                probability = model.predict_proba(x)[0][-1] * 100
                st.write(f"Estimated model score for class 1: {probability:.1f}%")
        except Exception as e:
            st.error(f"Prediction failed: {e}")

def career_recommendation():
    st.header("🚀 Career Recommendation")
    st.write("Choose your interests and skills to explore matching career paths.")
    interests = st.multiselect("Choose Your Interests", [
        "Artificial Intelligence", "Data Science", "Programming", "Web Development",
        "Cloud Computing", "Cyber Security", "Data Analysis", "UI/UX Design"
    ], key="career_interests")
    skills = st.multiselect("Choose Your Skills", [
        "Python", "SQL", "Machine Learning", "Statistics", "Excel", "HTML", "CSS",
        "JavaScript", "Java", "C++", "Communication", "Problem Solving", "Linux", "Networking"
    ], key="career_skills")
    if st.button("Recommend My Career", key="recommend_button"):
        if not interests and not skills:
            st.warning("Please select at least one interest or skill.")
            return
        rules = [
            ({"Data Science", "Data Analysis"}, {"Python", "SQL", "Statistics", "Excel"},
             "Data Analyst / Data Scientist", "Learn Python, SQL, statistics, data cleaning and visualisation."),
            ({"Artificial Intelligence"}, {"Python", "Machine Learning", "Statistics"},
             "AI / Machine Learning Engineer", "Learn Python, machine learning, model evaluation and deep learning basics."),
            ({"Programming"}, {"Python", "Java", "C++", "Problem Solving"},
             "Software Developer", "Practise data structures, algorithms, Git and software development."),
            ({"Web Development"}, {"HTML", "CSS", "JavaScript"},
             "Web Developer", "Build responsive websites and learn JavaScript and a frontend framework."),
            ({"Cloud Computing"}, {"Linux", "Networking", "Python"},
             "Cloud / DevOps Associate", "Learn Linux, networking, cloud fundamentals and deployment."),
            ({"Cyber Security"}, {"Linux", "Networking"},
             "Cyber Security Analyst", "Study networking, Linux and security fundamentals."),
            ({"UI/UX Design"}, set(), "UI/UX Designer", "Practise user research, wireframing and prototyping.")
        ]
        matches = []
        for interest_set, skill_set, role, advice in rules:
            if set(interests) & interest_set or set(skills) & skill_set:
                matches.append((role, advice))
        if not matches:
            matches.append(("Foundation pathway", "Start with programming fundamentals, communication and problem-solving."))
        st.subheader("Suggested career paths")
        for role, advice in matches:
            with st.container(border=True):
                st.markdown(f"**💼 {role}**")
                st.write(advice)
        st.caption("Exploratory suggestions only; not a formal career assessment.")

def skill_gap_analysis():
    st.header("📚 Skill Gap Analysis")
    skill_names = ["Python", "SQL", "Statistics", "Machine Learning", "Communication", "Problem Solving", "Excel"]
    ratings = {}
    left, right = st.columns(2)
    for i, skill in enumerate(skill_names):
        with (left if i % 2 == 0 else right):
            ratings[skill] = st.slider(f"{skill} (your level)", 1, 5, 2, key=f"rate_{skill}")
    target = st.select_slider("Target level", options=[2, 3, 4, 5], value=4, key="target_level")
    if st.button("Analyze Skill Gaps", key="gap_button"):
        gaps = [(name, target - score) for name, score in ratings.items() if score < target]
        if not gaps:
            st.success("All selected skills meet your target level.")
        else:
            st.subheader("Skills to improve")
            st.dataframe(pd.DataFrame(gaps, columns=["Skill", "Levels to improve"]), use_container_width=True)

def resume_analyzer():
    st.header("📄 Resume Analyzer")
    if not PDF_AVAILABLE:
        st.error("Install PDF support using: pip install pypdf")
        return
    file = st.file_uploader("Upload your resume (PDF)", type=["pdf"], key="resume_pdf")
    if file:
        try:
            reader = PdfReader(file)
            text = " ".join(page.extract_text() or "" for page in reader.pages).lower()
            if not text.strip():
                st.warning("No selectable text found. The PDF may be scanned.")
                return
            words = ["python", "sql", "machine learning", "data analysis", "pandas",
                     "numpy", "excel", "communication", "project", "internship", "streamlit"]
            found = [w for w in words if w in text]
            missing = [w for w in words if w not in text]
            st.success(f"Read {len(reader.pages)} page(s).")
            st.metric("Matched keywords", f"{len(found)} / {len(words)}")
            st.write("**Found:**", ", ".join(found) if found else "None")
            st.write("**Not detected:**", ", ".join(missing) if missing else "None")
            st.caption("Basic keyword check only; not an ATS score or resume-quality judgement.")
        except Exception as e:
            st.error(f"Could not read PDF: {e}")

def chatbot():
    st.header("🤖 Career Guidance Chatbot")
    question = st.text_input("Ask about careers, resumes, Python or placements", key="chat_question")
    if st.button("Get Answer", key="chat_button"):
        q = question.lower().strip()
        if not q:
            st.warning("Type a question first.")
        elif "resume" in q or "cv" in q:
            st.info("Keep your resume concise. Include education, skills, projects, internships and measurable achievements.")
        elif "interview" in q or "placement" in q:
            st.info("Practise aptitude, core subjects, coding basics and explaining your projects. Prepare a short self-introduction.")
        elif "python" in q or "coding" in q:
            st.info("Start with variables, conditions, loops, functions, lists and dictionaries. Then solve problems and build projects.")
        elif "data" in q:
            st.info("Learn Python, SQL, statistics, data cleaning and visualisation. Build projects with documented datasets.")
        elif "skill" in q or "learn" in q:
            st.info("Choose a target role, compare job requirements with your skills and follow a weekly practice plan.")
        else:
            st.info("I can answer basic questions about resumes, interviews, Python, data science and placements.")
        st.caption("This is a rule-based demo chatbot, not a generative AI model.")

def analytics():
    st.header("📊 Placement Analytics")
    st.caption("Demonstration data only — these are not actual college placement statistics.")
    data = pd.DataFrame({
        "Department": ["CSE", "AIDS", "ECE", "IT", "EEE"],
        "Placed Students": [78, 72, 60, 70, 48],
        "Average Package (LPA)": [4.2, 4.5, 3.8, 4.0, 3.4]
    })
    a, b = st.columns(2)
    a.metric("Sample departments", len(data))
    b.metric("Sample average package", f"{data['Average Package (LPA)'].mean():.1f} LPA")
    fig, ax = plt.subplots()
    ax.bar(data["Department"], data["Placed Students"])
    ax.set_title("Sample placement count")
    ax.set_ylabel("Students")
    st.pyplot(fig)
    plt.close(fig)
    st.dataframe(data, use_container_width=True)

def roadmap():
    st.header("🗺️ Learning Roadmap")
    role = st.selectbox("Choose target role", [
        "Data Analyst", "Data Scientist", "AI / ML Engineer", "Software Developer", "Web Developer"
    ], key="roadmap_role")
    plans = {
        "Data Analyst": ["Excel basics", "SQL queries and joins", "Python and Pandas", "Statistics and visualisation", "Complete an analysis project"],
        "Data Scientist": ["Python, NumPy and Pandas", "Statistics and probability", "SQL and data cleaning", "Machine learning basics", "Build an end-to-end ML project"],
        "AI / ML Engineer": ["Python and mathematics", "Data handling and visualisation", "Machine learning algorithms", "Model evaluation and deployment", "Build an AI/ML project"],
        "Software Developer": ["Choose a programming language", "Data structures and algorithms", "Object-oriented programming", "Git, databases and APIs", "Build and deploy a software project"],
        "Web Developer": ["HTML and CSS", "JavaScript", "Frontend framework", "Backend and database basics", "Build and deploy a web app"]
    }
    st.subheader(f"Roadmap for {role}")
    for i, item in enumerate(plans[role], 1):
        st.checkbox(f"Step {i}: {item}", key=f"road_{role}_{i}")

# ---------------- LOGIN / REGISTER ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

if not st.session_state.logged_in:
    st.markdown('<div class="main-title">🎓 AI-Based Career Guidance System</div>', unsafe_allow_html=True)
    st.write("Sign in or create an account to continue.")
    login_tab, register_tab = st.tabs(["🔐 Login", "📝 Register"])

    with login_tab:
        st.subheader("Welcome Back")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", key="login_button", use_container_width=True):
            users = load_users()
            name = username.strip()
            if not name or not password:
                st.warning("Enter both username and password.")
            elif name not in users:
                st.error("User not found. Please register first.")
            elif verify_password(password, users[name]):
                st.session_state.logged_in = True
                st.session_state.username = name
                st.rerun()
            else:
                st.error("Incorrect password.")

    with register_tab:
        st.subheader("Create Your Account")
        new_name = st.text_input("Create Username", key="new_username")
        new_password = st.text_input("Create Password", type="password", key="new_password")
        confirm = st.text_input("Confirm Password", type="password", key="confirm_password")
        if st.button("Register", key="register_button", use_container_width=True):
            users = load_users()
            name = new_name.strip()
            if not name or not new_password or not confirm:
                st.warning("Fill in all fields.")
            elif name in users:
                st.error("Username already exists.")
            elif len(new_password) < 6:
                st.warning("Password must contain at least 6 characters.")
            elif new_password != confirm:
                st.error("Passwords do not match.")
            else:
                users[name] = hash_password(new_password)
                save_users(users)
                st.success("Registration successful. Please log in.")

else:
    with st.sidebar:
        st.title("🎓 Career Guide")
        st.write(f"Signed in as **{st.session_state.username}**")
        page = st.radio("Choose a module", [
            "Home", "Placement Prediction", "Career Recommendation",
            "Skill Gap Analysis", "Resume Analyzer", "Career Chatbot",
            "Placement Analytics", "Learning Roadmap"
        ])
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    if page == "Home":
        home()
    elif page == "Placement Prediction":
        placement_prediction()
    elif page == "Career Recommendation":
        career_recommendation()
    elif page == "Skill Gap Analysis":
        skill_gap_analysis()
    elif page == "Resume Analyzer":
        resume_analyzer()
    elif page == "Career Chatbot":
        chatbot()
    elif page == "Placement Analytics":
        analytics()
    elif page == "Learning Roadmap":
        roadmap()
