"""
Resume Optimizer — Streamlit App
Tailors your resume to a job description using GPT-4o.
"""
import os
import io
import json
import re
import streamlit as st
from openai import OpenAI

# Optional parsers
try:
    import PyPDF2
    HAS_PDF = True
except ImportError:
    HAS_PDF = False

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))

st.set_page_config(page_title="Resume Optimizer", page_icon="📄", layout="wide")
st.title("📄 Resume Optimizer")
st.caption("Paste your resume + a job description → get a tailored version with ATS score")


def extract_pdf(file) -> str:
    if not HAS_PDF:
        return ""
    reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
    return "\n".join(p.extract_text() or "" for p in reader.pages)


def extract_docx(file) -> str:
    if not HAS_DOCX:
        return ""
    doc = Document(io.BytesIO(file.read()))
    return "\n".join(p.text for p in doc.paragraphs)


def analyze(resume: str, jd: str) -> dict:
    prompt = f"""You are an expert resume consultant and ATS specialist.

JOB DESCRIPTION:
{jd[:3000]}

RESUME:
{resume[:3000]}

Return a JSON object with:
{{
  "ats_score_before": <0-100 integer>,
  "ats_score_after": <0-100 integer>,
  "missing_keywords": ["keyword1", "keyword2", ...],
  "matched_keywords": ["keyword1", "keyword2", ...],
  "optimized_resume": "<full rewritten resume text with better keyword alignment>",
  "key_changes": ["change 1", "change 2", "change 3"]
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


# ── UI ────────────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Your Resume")
    uploaded = st.file_uploader("Upload resume (PDF or DOCX)", type=["pdf", "docx"])
    resume_text = ""
    if uploaded:
        if uploaded.name.endswith(".pdf"):
            resume_text = extract_pdf(uploaded)
        elif uploaded.name.endswith(".docx"):
            resume_text = extract_docx(uploaded)
    resume_text = st.text_area("Or paste resume text", value=resume_text, height=350)

with col2:
    st.subheader("Job Description")
    jd_text = st.text_area("Paste the job description", height=350)

if st.button("✨ Optimize Resume", type="primary", use_container_width=True):
    if not resume_text.strip() or not jd_text.strip():
        st.error("Please provide both a resume and a job description.")
    elif not os.environ.get("OPENAI_API_KEY"):
        st.error("Set OPENAI_API_KEY environment variable.")
    else:
        with st.spinner("Analyzing and optimizing..."):
            result = analyze(resume_text, jd_text)

        st.divider()

        # Scores
        sc1, sc2, sc3 = st.columns(3)
        sc1.metric("ATS Score Before", f"{result['ats_score_before']}%")
        sc2.metric("ATS Score After", f"{result['ats_score_after']}%",
                   delta=f"+{result['ats_score_after'] - result['ats_score_before']}%")
        sc3.metric("Missing Keywords", len(result["missing_keywords"]))

        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("✅ Matched Keywords")
            st.write(", ".join(result["matched_keywords"][:20]))

            st.subheader("❌ Missing Keywords")
            st.write(", ".join(result["missing_keywords"][:20]))

            st.subheader("📝 Key Changes Made")
            for change in result["key_changes"]:
                st.markdown(f"- {change}")

        with col_b:
            st.subheader("🚀 Optimized Resume")
            st.text_area("Copy and use this version", value=result["optimized_resume"],
                         height=400)
            st.download_button(
                "⬇️ Download Optimized Resume",
                data=result["optimized_resume"],
                file_name="optimized_resume.txt",
                mime="text/plain",
            )
