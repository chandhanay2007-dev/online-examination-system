# Online Examination System

A clean, interactive **Online Examination System** built with Python and Streamlit. It runs 100% locally with zero paid APIs or external database setup, using JSON and CSV files so you can launch and test it immediately.

## Features
- **Interactive Exam Portal**: Filter exams by topic and difficulty, track elapsed time, submit answers, and get instant grading with explanations.
- **Question Bank (Admin)**: View all questions in a searchable table, add new multiple-choice questions, or delete existing ones directly from the UI.
- **Analytics Dashboard**: Visualize attempt history, average score by topic, and score distribution with interactive Plotly charts, plus one-click CSV export.
- **Ready-to-Run Sample Data**: Pre-loaded with 12 curated questions across Python, Data Science, SQL, and Machine Learning, plus sample attempt records.

## Tech Stack
- **Python 3.9+**
- **Streamlit** (Web UI & State Management)
- **Pandas** (Data Storage & Analytics)
- **Plotly** (Interactive Charts)

## Project Structure
```text
online_exam_system/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
└── data/
    ├── questions.json      # Question bank (auto-updated by Admin tab)
    └── results.csv         # Recorded exam attempts (auto-updated on submission)
```

## Setup & Run Commands
```bash
# 1. Unzip and navigate into the project folder
cd online_exam_system

# 2. (Optional) Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
streamlit run app.py
```
