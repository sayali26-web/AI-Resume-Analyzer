import os
import re
import PyPDF2 as pdf
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
import markdown

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO


# Load Environment Variables
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

# Page Configuration
st.set_page_config(
    page_title="Smart Application Tracking System",
    page_icon="🤖",
    layout="centered"
)
# Professional Background Styling
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #141e30, #243b55);
}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stHeader"] {
    background: transparent;
}

.stTextArea textarea {
    background-color: #1e293b !important;
    color: white !important;
    border: 1px solid #475569 !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] {
    background-color: #1e293b;
    padding: 15px;
    border-radius: 12px;
    border: 1px dashed #64748b;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px;
    font-size: 17px;
    font-weight: bold;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #4f46e5, #7c3aed);
    color: white;
}

</style>
""", unsafe_allow_html=True)

# Configure Gemini API
if not api_key:
    st.error("Gemini API Key not found. Please check your .env file.")
    st.stop()

genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-3.5-flash-lite")





# Application Heading
st.markdown("<br>", unsafe_allow_html=True)

st.title("🚀 Smart Application Tracking System")

st.markdown(
    "<h4 style='color:#a5b4fc;'>AI-Powered Resume Analyzer</h4>",
    unsafe_allow_html=True
)

st.caption(
    "Analyze your resume, identify skill gaps and improve your job application."
)

st.markdown("---")



# AI Prompt Template
input_prompt = """
You are an experienced Applicant Tracking System (ATS)
specializing in software engineering and technology recruitment.

Analyze the candidate's resume against the given job description.

Evaluate the following:

1. Job Description Match:
Provide an estimated matching percentage based on relevant
skills, education, experience and projects.

2. Matched Keywords:
Identify skills and technologies present in both the resume
and job description.

3. Missing Keywords:
Identify important skills required by the job description
that are missing from the resume.

4. Profile Summary:
Explain the candidate's suitability for the job.
Mention strengths and areas that need improvement.

5. AI Resume Improvement Suggestions:

Provide practical suggestions in these categories:

A. Skills to Improve:
Suggest technical skills the candidate should develop.

B. Missing Keywords:
Suggest important job-related keywords the candidate
could learn and add only after gaining the relevant skills.

C. Project Improvements:
Suggest how the candidate can improve existing project
descriptions to highlight their work and technologies.

D. Resume Optimization:
Suggest ways to make the resume more relevant to the
given job description.

IMPORTANT RULES:
- Do not invent qualifications, experience, CGPA or skills.
- Do not suggest claiming skills the candidate does not have.
- Give practical and relevant recommendations.
- Base your analysis only on the provided resume and job description.

Resume:
{extracted_text}

Job Description:
{jd}

Return your response in these five sections:

1. Job Description Match:
2. Matched Keywords:
3. Missing Keywords:
4. Profile Summary:
5. AI Resume Improvement Suggestions:
"""

# Generate Professional PDF Report
def create_pdf_report(analysis_text):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "Smart Application Tracking System",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "AI-Powered Resume Analysis Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 20))

    # Convert Markdown into HTML
    html_content = markdown.markdown(
        analysis_text,
        extensions=["extra"]
    )

    # Convert HTML into PDF paragraphs
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html_content, "html.parser")

    for element in soup.find_all(
        ["h1", "h2", "h3", "p", "li"]
    ):

        text = element.get_text(" ", strip=True)

        if not text:
            continue

        if element.name in ["h1", "h2", "h3"]:
            story.append(
                Paragraph(text, styles["Heading2"])
            )

        elif element.name == "li":
            story.append(
                Paragraph("• " + text, styles["BodyText"])
            )

        else:
            story.append(
                Paragraph(text, styles["BodyText"])
            )

        story.append(Spacer(1, 8))

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()

# Job Description Input
st.subheader("📋 Job Description")

jd = st.text_area(
    "Paste the Job Description",
    placeholder="Paste the complete job description here...",
    height=200
)


# Resume Upload
st.subheader("📄 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Choose your resume (PDF format)",
    type=["pdf"],
    help="Please upload your resume in PDF format."
)


# Submit Button
submit = st.button("🚀 Analyze My Resume")


# Resume Analysis
if submit:

    if not jd.strip():
        st.warning("Please enter a Job Description.")

    elif uploaded_file is None:
        st.warning("Please upload your Resume.")

    else:

        try:

            # Extract Text from PDF
            reader = pdf.PdfReader(uploaded_file)

            extracted_text = ""

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    extracted_text += page_text + "\n"

            if not extracted_text.strip():
                st.error("Unable to extract text from this PDF.")
                st.stop()

            # Create AI Prompt
            prompt = input_prompt.format(
                extracted_text=extracted_text,
                jd=jd
            )

            # Generate Gemini Response
            with st.spinner("Analyzing your resume... Please wait."):
                response = model.generate_content(prompt)

            # Display Results
            if response.text:

                st.success("Resume Analysis Completed!")

                st.subheader("📊 Resume Analysis Results")

                # Extract ATS Score
                response_text = response.text

                heading_match = re.search(
                    r"Job Description Match\s*:",
                    response_text,
                    re.IGNORECASE
                )

                if heading_match:

                    remaining_text = response_text[heading_match.end():]

                    score_match = re.search(
                        r"(\d{1,3})\s*%",
                        remaining_text
                    )

                    if score_match:

                        score = min(int(score_match.group(1)), 100)

                        st.markdown("### 🎯 ATS Compatibility Score")

                        col1, col2, col3 = st.columns([1, 2, 1])

                        with col2:

                            st.markdown(
                                f"""
                                <div style="
                                    width:180px;
                                    height:180px;
                                    border-radius:50%;
                                    background:conic-gradient(
                                        #22c55e {score * 3.6}deg,
                                        #334155 0deg
                                    );
                                    display:flex;
                                    align-items:center;
                                    justify-content:center;
                                    margin:auto;
                                ">
                                    <div style="
                                        width:140px;
                                        height:140px;
                                        background:#1e293b;
                                        border-radius:50%;
                                        display:flex;
                                        flex-direction:column;
                                        align-items:center;
                                        justify-content:center;
                                    ">
                                        <h1 style="color:white; margin:0;">
                                            {score}%
                                        </h1>
                                        <p style="color:#94a3b8; margin:0;">
                                            ATS Match
                                        </p>
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                    else:
                        st.warning("Could not find percentage in ATS section.")

                else:
                    st.warning("Could not find Job Description Match section.")

                # Display Complete AI Analysis
                st.markdown(response.text)
                pdf_buffer = create_pdf_report(response.text)
                st.download_button(
                    label="Download PDF Report",
                    data=pdf_buffer,
                    file_name="ai_analysis_report.pdf",
                    mime="application/pdf"
                )

            else:
                st.error("Gemini did not return a response.")

        except Exception as e:
            st.error(f"An error occurred: {e}")