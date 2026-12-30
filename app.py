"""
Online Examination System (Streamlit)
-----------------------------------
A lightweight, open-source online exam portal built with Python and Streamlit.
Features:
- Take timed exams filtered by topic and difficulty with instant grading & explanations.
- Admin panel to add/view/delete questions in a local JSON question bank.
- Analytics dashboard showing attempt history, score distributions, and topic performance.
- Works out of the box with pre-loaded sample data in data/questions.json and data/results.csv.
"""

import json
import os
import time
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------
# Configuration & File Paths
# -----------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
QUESTIONS_FILE = os.path.join(DATA_DIR, "questions.json")
RESULTS_FILE = os.path.join(DATA_DIR, "results.csv")
os.makedirs(DATA_DIR, exist_ok=True)

st.set_page_config(
    page_title="Online Examination System",
    page_icon="📝",
    layout="wide",
)

# -----------------------------
# Data Helper Functions
# -----------------------------
def load_questions() -> list:
    """Load questions from the local JSON bank."""
    if not os.path.exists(QUESTIONS_FILE):
        return []
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_questions(questions: list) -> None:
    """Persist questions back to the local JSON bank."""
    with open(QUESTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2)


def load_results() -> pd.DataFrame:
    """Load historical exam attempts from CSV."""
    cols = [
        "attempt_id", "student_name", "exam_topic", "difficulty",
        "score", "total", "percentage", "time_taken_sec", "timestamp"
    ]
    if not os.path.exists(RESULTS_FILE) or os.path.getsize(RESULTS_FILE) == 0:
        return pd.DataFrame(columns=cols)
    return pd.read_csv(RESULTS_FILE)


def save_result(student_name: str, topic: str, difficulty: str, score: int, total: int, elapsed_sec: float) -> None:
    """Append a completed exam attempt to the results CSV."""
    df = load_results()
    next_id = int(df["attempt_id"].max()) + 1 if not df.empty else 1
    pct = round((score / total) * 100, 2) if total > 0 else 0.0
    new_row = pd.DataFrame([{
        "attempt_id": next_id,
        "student_name": student_name.strip() or "Anonymous",
        "exam_topic": topic,
        "difficulty": difficulty,
        "score": score,
        "total": total,
        "percentage": pct,
        "time_taken_sec": int(round(elapsed_sec)),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(RESULTS_FILE, index=False)


# -----------------------------
# Session State Initialization
# -----------------------------
for key, default in {
    "exam_active": False,
    "exam_questions": [],
    "exam_start_time": None,
    "exam_meta": {},
    "exam_submitted": False,
    "last_submission": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# -----------------------------
# Sidebar Navigation
# -----------------------------
st.sidebar.title("📝 Online Exam System")
page = st.sidebar.radio(
    "Navigate",
    ["Take Exam", "Question Bank (Admin)", "Analytics Dashboard"],
)
st.sidebar.markdown("---")
st.sidebar.caption("100% local & open-source • Built with Streamlit, Pandas & Plotly")


# -----------------------------
# Page 1: Take Exam
# -----------------------------
if page == "Take Exam":
    st.title("Online Examination Portal")
    questions = load_questions()

    if not questions:
        st.warning("No questions found. Add questions in the Question Bank (Admin) tab.")
        st.stop()

    topics = ["All Topics"] + sorted(list({q["topic"] for q in questions}))
    difficulties = ["All", "Easy", "Medium", "Hard"]

    # Exam setup screen
    if not st.session_state.exam_active and not st.session_state.exam_submitted:
        st.subheader("Configure Your Exam")
        col1, col2, col3 = st.columns(3)
        with col1:
            student_name = st.text_input("Student Name", placeholder="Enter your full name")
        with col2:
            selected_topic = st.selectbox("Topic", topics)
        with col3:
            selected_diff = st.selectbox("Difficulty", difficulties)

        # Filter pool
        pool = [
            q for q in questions
            if (selected_topic == "All Topics" or q["topic"] == selected_topic)
            and (selected_diff == "All" or q["difficulty"] == selected_diff)
        ]

        st.info(f"**{len(pool)}** matching question(s) available in the bank.")
        num_q = st.slider(
            "Number of Questions",
            min_value=1,
            max_value=max(1, len(pool)),
            value=min(5, max(1, len(pool))),
            disabled=len(pool) == 0,
        )

        if st.button("Start Exam", type="primary", disabled=len(pool) == 0):
            st.session_state.exam_questions = pool[:num_q]
            st.session_state.exam_start_time = time.time()
            st.session_state.exam_meta = {
                "student_name": student_name.strip() or "Anonymous",
                "topic": selected_topic,
                "difficulty": selected_diff,
            }
            st.session_state.exam_active = True
            st.session_state.exam_submitted = False
            st.rerun()

    # Active exam view
    elif st.session_state.exam_active:
        meta = st.session_state.exam_meta
        eq = st.session_state.exam_questions
        elapsed = int(time.time() - st.session_state.exam_start_time)
        st.caption(f"Candidate: **{meta['student_name']}** | Topic: **{meta['topic']}** | Elapsed: **{elapsed}s**")

        with st.form("exam_form"):
            user_answers = {}
            for idx, q in enumerate(eq, start=1):
                st.markdown(f"**Q{idx}. {q['question']}**  `{q['topic']} • {q['difficulty']}`")
                user_answers[q["id"]] = st.radio(
                    f"Select answer for Q{idx}",
                    q["options"],
                    index=None,
                    key=f"ans_{q['id']}",
                    label_visibility="collapsed",
                )
                st.markdown("---")
            submitted = st.form_submit_button("Submit Exam", type="primary")

        if submitted:
            total_time = time.time() - st.session_state.exam_start_time
            score = 0
            review = []
            for q in eq:
                chosen = user_answers.get(q["id"])
                is_correct = chosen == q["answer"]
                if is_correct:
                    score += 1
                review.append({
                    "question": q["question"],
                    "chosen": chosen if chosen else "Not Answered",
                    "correct": q["answer"],
                    "is_correct": is_correct,
                    "explanation": q.get("explanation", ""),
                })

            save_result(
                meta["student_name"],
                meta["topic"],
                meta["difficulty"],
                score,
                len(eq),
                total_time,
            )
            st.session_state.last_submission = {
                "score": score,
                "total": len(eq),
                "percentage": round((score / len(eq)) * 100, 2),
                "time_sec": int(round(total_time)),
                "review": review,
                "meta": meta,
            }
            st.session_state.exam_active = False
            st.session_state.exam_submitted = True
            st.rerun()

    # Results & review screen
    elif st.session_state.exam_submitted and st.session_state.last_submission:
        res = st.session_state.last_submission
        st.success(f"Exam submitted for **{res['meta']['student_name']}**!")

        c1, c2, c3 = st.columns(3)
        c1.metric("Score", f"{res['score']} / {res['total']}")
        c2.metric("Percentage", f"{res['percentage']}%")
        c3.metric("Time Taken", f"{res['time_sec']} sec")

        st.subheader("Detailed Answer Review")
        for i, item in enumerate(res["review"], start=1):
            badge = "✅ Correct" if item["is_correct"] else "❌ Incorrect"
            with st.expander(f"Q{i}: {item['question']} — {badge}", expanded=not item["is_correct"]):
                st.write(f"**Your Answer:** {item['chosen']}")
                st.write(f"**Correct Answer:** {item['correct']}")
                if item["explanation"]:
                    st.caption(f"Explanation: {item['explanation']}")

        if st.button("Take Another Exam", type="primary"):
            st.session_state.exam_submitted = False
            st.session_state.last_submission = None
            st.rerun()


# -----------------------------
# Page 2: Question Bank (Admin)
# -----------------------------
elif page == "Question Bank (Admin)":
    st.title("Question Bank Management")
    questions = load_questions()

    with st.expander("➕ Add a New Question", expanded=False):
        with st.form("add_question_form", clear_on_submit=True):
            q_text = st.text_area("Question Text")
            c1, c2 = st.columns(2)
            with c1:
                q_topic = st.text_input("Topic", value="Python Programming")
            with c2:
                q_diff = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

            opt1 = st.text_input("Option A")
            opt2 = st.text_input("Option B")
            opt3 = st.text_input("Option C")
            opt4 = st.text_input("Option D")
            correct_idx = st.selectbox("Correct Option", ["Option A", "Option B", "Option C", "Option D"])
            explanation = st.text_input("Explanation (optional)")

            add_btn = st.form_submit_button("Add Question", type="primary")
            if add_btn:
                opts = [opt1.strip(), opt2.strip(), opt3.strip(), opt4.strip()]
                if not q_text.strip() or any(o == "" for o in opts):
                    st.error("Please fill in the question text and all four options.")
                else:
                    idx_map = {"Option A": 0, "Option B": 1, "Option C": 2, "Option D": 3}
                    next_id = max([q["id"] for q in questions], default=0) + 1
                    questions.append({
                        "id": next_id,
                        "topic": q_topic.strip() or "General",
                        "difficulty": q_diff,
                        "question": q_text.strip(),
                        "options": opts,
                        "answer": opts[idx_map[correct_idx]],
                        "explanation": explanation.strip(),
                    })
                    save_questions(questions)
                    st.success(f"Question #{next_id} added successfully!")
                    st.rerun()

    st.subheader(f"Existing Questions ({len(questions)})")
    if questions:
        df_q = pd.DataFrame([
            {
                "ID": q["id"],
                "Topic": q["topic"],
                "Difficulty": q["difficulty"],
                "Question": q["question"],
                "Answer": q["answer"],
            }
            for q in questions
        ])
        st.dataframe(df_q, use_container_width=True, hide_index=True)

        del_id = st.number_input("Enter Question ID to delete", min_value=1, step=1, value=int(questions[0]["id"]))
        if st.button("Delete Question"):
            updated = [q for q in questions if q["id"] != del_id]
            if len(updated) == len(questions):
                st.warning(f"No question found with ID {del_id}.")
            else:
                save_questions(updated)
                st.success(f"Deleted question #{del_id}.")
                st.rerun()


# -----------------------------
# Page 3: Analytics Dashboard
# -----------------------------
elif page == "Analytics Dashboard":
    st.title("Exam Analytics Dashboard")
    df = load_results()

    if df.empty:
        st.info("No exam attempts recorded yet. Take an exam to populate analytics!")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Attempts", len(df))
    c2.metric("Average Score", f"{df['percentage'].mean():.1f}%")
    c3.metric("Highest Score", f"{df['percentage'].max():.1f}%")
    c4.metric("Avg Time (sec)", f"{df['time_taken_sec'].mean():.0f}s")

    col_left, col_right = st.columns(2)
    with col_left:
        topic_avg = df.groupby("exam_topic", as_index=False)["percentage"].mean()
        fig_topic = px.bar(
            topic_avg,
            x="exam_topic",
            y="percentage",
            title="Average Score (%) by Topic",
            labels={"exam_topic": "Topic", "percentage": "Avg Score (%)"},
            color="percentage",
            color_continuous_scale="Tealgrn",
        )
        fig_topic.update_layout(yaxis_range=[0, 100])
        st.plotly_chart(fig_topic, use_container_width=True)

    with col_right:
        fig_dist = px.histogram(
            df,
            x="percentage",
            nbins=10,
            title="Score Distribution (%)",
            labels={"percentage": "Score (%)"},
            color_discrete_sequence=["#2E86AB"],
        )
        st.plotly_chart(fig_dist, use_container_width=True)

    st.subheader("Attempt History")
    st.dataframe(df.sort_values(by="attempt_id", ascending=False), use_container_width=True, hide_index=True)
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Results CSV", csv_bytes, "exam_results.csv", "text/csv")
