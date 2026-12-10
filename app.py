from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import streamlit as st
from pypdf import PdfReader
import io
import re


def generate_pdf_report(
    filename,
    detected_skills,
    match_percentage,
    skill_percentage,
    matched_skills,
    missing_skills,
    suggestions
):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setTitle("AI Resume Analysis Report")

    # Report heading
    pdf.setFont("Helvetica-Bold", 20)
    pdf.setFillColor(colors.darkblue)
    pdf.drawString(50, y, "AI Resume Analysis Report")

    y -= 35

    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, y, "Resume: " + filename)

    y -= 35

    def add_section(title, items):
        nonlocal y

        if y < 100:
            pdf.showPage()
            y = height - 60

        pdf.setFont("Helvetica-Bold", 13)
        pdf.setFillColor(colors.darkblue)
        pdf.drawString(50, y, title)
        y -= 22

        pdf.setFont("Helvetica", 10)
        pdf.setFillColor(colors.black)

        for item in items:
            if y < 60:
                pdf.showPage()
                y = height - 60

            pdf.drawString(60, y, "- " + str(item)[:100])
            y -= 17

        y -= 15

    # Scores
    add_section("Analysis Scores", [
        "Resume Similarity: {:.2f}%".format(match_percentage),
        "Skill Match: {:.2f}%".format(skill_percentage)
    ])

    add_section("Detected Skills", detected_skills)
    add_section("Matched Skills", matched_skills)
    add_section("Missing Skills", missing_skills)
    add_section("Improvement Suggestions", suggestions)

    pdf.save()
    buffer.seek(0)

    return buffer


# Page Configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# Sidebar
st.sidebar.title("📄 Resume Analyzer")
st.sidebar.caption("AI-Powered Career Assistant")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Resume Analysis", "About Project"]
)

# Dashboard Header
st.title("AI Resume Analyzer")
st.caption("Smart Resume Analysis & Job Matching Platform")

st.divider()

st.markdown("""
### Welcome to your AI Career Dashboard 👋

Analyze your resume, compare it with job descriptions,
identify missing skills and improve your job readiness.
""")

# Job Description Input
st.subheader("📋 Job Description")

job_description = st.text_area(
    "Paste Job Description Here",
    height=180,
    placeholder="Paste the job or internship description here..."
)

# Resume Upload
st.subheader("📂 Upload Your Resume")

upload_col1, upload_col2 = st.columns([2, 1])

with upload_col1:
    resume = st.file_uploader(
        "Choose your resume (PDF)",
        type=["pdf"],
        help="Upload a text-based PDF resume."
    )

with upload_col2:
    st.info(
        "📄 Supported Format: PDF\n\n"
        "Maximum recommended size: 10 MB"
    )

# Skills Database
skills = [
    "Python", "Java", "C++", "C", "SQL",
    "HTML", "CSS", "JavaScript",
    "Machine Learning", "Deep Learning",
    "Data Science", "Flask", "Django",
    "React", "Bootstrap", "Git", "GitHub",
    "Communication", "Problem Solving",
    "Artificial Intelligence"
]

# Job Roles
job_roles = {
    "Python Developer": [
        "Python", "SQL", "Flask", "Django",
        "Git", "Problem Solving"
    ],

    "Software Developer": [
        "Python", "Java", "C++", "SQL",
        "Git", "Problem Solving"
    ],

    "Web Developer": [
        "HTML", "CSS", "JavaScript",
        "React", "Bootstrap"
    ],

    "Data Analyst": [
        "Python", "SQL", "Data Science",
        "Communication"
    ],

    "AI/ML Engineer": [
        "Python", "Machine Learning",
        "Deep Learning", "Artificial Intelligence",
        "Data Science"
    ]
}

# Main Analysis
if resume is not None:

    try:
        # Step 1 and 2: Upload and Extract Resume Text

        pdf = PdfReader(io.BytesIO(resume.getvalue()))

        resume_text = ""

        for page_pdf in pdf.pages:
            text = page_pdf.extract_text()

            if text:
                resume_text += text + "\n"

        st.success("Resume uploaded successfully!")
        st.write("File Name:", resume.name)

        if resume_text.strip():

            # Step 3: Identify Technical Skills

            detected_skills = []

            for skill in skills:

                pattern = (
                    r"(?<!\w)" +
                    re.escape(skill) +
                    r"(?!\w)"
                )

                if re.search(
                    pattern,
                    resume_text,
                    re.IGNORECASE
                ):
                    detected_skills.append(skill)

            st.header("1. Extracted Skills")

            if detected_skills:

                st.success(
                    str(len(detected_skills)) +
                    " skills detected successfully!"
                )

                for skill in detected_skills:
                    st.write("✅", skill)

            else:
                st.warning("No matching skills detected.")

            # Job Role Recommendations

            st.header("2. Job Role Recommendations")

            results = []

            for role, required_skills in job_roles.items():

                matched = [
                    skill for skill in required_skills
                    if skill in detected_skills
                ]

                missing = [
                    skill for skill in required_skills
                    if skill not in detected_skills
                ]

                percentage = (
                    len(matched) / len(required_skills)
                ) * 100

                results.append({
                    "role": role,
                    "percentage": percentage,
                    "matched": matched,
                    "missing": missing
                })

            results.sort(
                key=lambda x: x["percentage"],
                reverse=True
            )

            for result in results:

                st.subheader(result["role"])

                st.progress(
                    result["percentage"] / 100
                )

                st.write(
                    "Matching Score: {:.1f}%".format(
                        result["percentage"]
                    )
                )

                st.write(
                    "✅ Matched Skills:",
                    ", ".join(result["matched"])
                    if result["matched"] else "None"
                )

                with st.expander("View Missing Skills"):

                    if result["missing"]:

                        for skill in result["missing"]:
                            st.write("❌", skill)

                    else:
                        st.write(
                            "All required skills are present!"
                        )

                st.divider()

            # Best Job Role

            best_role = results[0]

            st.header("3. Best Matching Job Role")

            st.success(
                "Your best matching role is: " +
                best_role["role"]
            )

            st.metric(
                "Job Role Matching Percentage",
                "{:.1f}%".format(best_role["percentage"])
            )

            # Step 4 and 5: Job Description Comparison

            st.header("4. Resume and Job Description Matching")

            if job_description.strip():

                try:
                    documents = [
                        resume_text,
                        job_description
                    ]

                    vectorizer = TfidfVectorizer(
                        stop_words="english"
                    )

                    tfidf_matrix = vectorizer.fit_transform(
                        documents
                    )

                    similarity = cosine_similarity(
                        tfidf_matrix[0:1],
                        tfidf_matrix[1:2]
                    )[0][0]

                    match_percentage = similarity * 100

                    st.subheader("Resume Matching Score")

                    st.metric(
                        "Resume-JD Similarity",
                        f"{match_percentage:.2f}%"
                    )

                    st.progress(float(similarity))

                    if match_percentage >= 70:

                        st.success(
                            "Good match! Your resume is relevant to this job."
                        )

                    elif match_percentage >= 40:

                        st.warning(
                            "Moderate match. You can improve your resume."
                        )

                    else:

                        st.error(
                            "Low match. Consider developing more relevant skills."
                        )

                except ValueError:

                    match_percentage = 0

                    st.warning(
                        "Unable to calculate text similarity. "
                        "Please provide more readable text."
                    )

                # Step 6: Skill Gap Report

                st.header("5. Skill Gap Report")

                jd_skills = []

                for skill in skills:

                    pattern = (
                        r"(?<!\w)" +
                        re.escape(skill) +
                        r"(?!\w)"
                    )

                    if re.search(
                        pattern,
                        job_description,
                        re.IGNORECASE
                    ):
                        jd_skills.append(skill)

                if jd_skills:

                    matched_skills = [
                        skill for skill in jd_skills
                        if skill in detected_skills
                    ]

                    missing_skills = [
                        skill for skill in jd_skills
                        if skill not in detected_skills
                    ]

                    skill_percentage = (
                        len(matched_skills) / len(jd_skills)
                    ) * 100

                    # Professional Analytics Cards

                    st.subheader(
                        "📊 Resume Analysis Overview"
                    )

                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        with st.container(border=True):
                            st.metric(
                                "Detected Skills",
                                len(detected_skills)
                            )

                    with col2:
                        with st.container(border=True):
                            st.metric(
                                "Resume Similarity",
                                f"{match_percentage:.1f}%"
                            )

                    with col3:
                        with st.container(border=True):
                            st.metric(
                                "Skill Match",
                                f"{skill_percentage:.1f}%"
                            )

                    with col4:
                        with st.container(border=True):
                            st.metric(
                                "Missing Skills",
                                len(missing_skills)
                            )

                    st.caption(
                        "Your resume analysis statistics at a glance."
                    )

                    # Required Skills Analysis

                    st.subheader("Required Skills Analysis")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Required Skills",
                        len(jd_skills)
                    )

                    col2.metric(
                        "Matched Skills",
                        len(matched_skills)
                    )

                    col3.metric(
                        "Missing Skills",
                        len(missing_skills)
                    )

                    # Skill Matching Percentage

                    st.subheader(
                        "Skill Matching Percentage"
                    )

                    st.metric(
                        "Skill Match",
                        f"{skill_percentage:.2f}%"
                    )

                    st.progress(skill_percentage / 100)

                    # Matched Skills

                    st.subheader("✅ Matched Skills")

                    if matched_skills:

                        for skill in matched_skills:
                            st.write("✅", skill)

                    else:
                        st.write("No matching skills found.")

                    # Missing Skills

                    st.subheader("❌ Missing Skills")

                    if missing_skills:

                        for skill in missing_skills:
                            st.write("❌", skill)

                    else:

                        st.success(
                            "All identified skills match!"
                        )

                    # Improvement Suggestions

                    st.subheader(
                        "💡 Improvement Suggestions"
                    )

                    if missing_skills:

                        st.write(
                            "Focus on learning the following skills:"
                        )

                        for skill in missing_skills:
                            st.write("📚 Learn", skill)

                    else:

                        st.success(
                            "Your resume contains all the "
                            "identified required skills!"
                        )

                    st.info(
                        "Recommended Job Role: " +
                        best_role["role"]
                    )
                    st.divider()
                    st.subheader("📥 Download Analysis Report")

                    pdf_file = generate_pdf_report(
                        resume.name,
                        detected_skills,
                        match_percentage,
                        skill_percentage,
                        matched_skills,
                        missing_skills,
                        ["Learn " + skill for skill in missing_skills]
                    )

                    st.download_button(
                        label="📄 Download PDF Report",
                        data=pdf_file,
                        file_name="Resume_Analysis_Report.pdf",
                        mime="application/pdf"
                    )

                else:

                    st.warning(
                        "No recognized skills found in the "
                        "Job Description. Try adding specific "
                        "technical skills."
                    )

            else:

                st.info(
                    "Please paste a Job Description to "
                    "calculate similarity and generate a Skill Gap Report."
                )

        else:

            st.warning(
                "No readable text found in this PDF."
            )

    except Exception as e:

        st.error(
            "Unable to analyze this PDF: " + str(e)
        )

else:

    st.info(
        "Please upload your PDF resume to start the analysis."
    )

# About Project
if page == "About Project":

    st.divider()
    st.header("About This Project")

    st.write("""
    AI-Based Resume Analyzer and Job Matching System

    This application analyzes PDF resumes, extracts technical
    skills, compares resume content with job descriptions,
    calculates text similarity and generates skill gap reports.
    """)

    st.write("Technologies Used:")

    st.write("""
    - Python
    - Streamlit
    - PyPDF
    - Regular Expressions
    - Scikit-learn
    - TF-IDF
    - Cosine Similarity
    """)



        
       