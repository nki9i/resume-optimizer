# 📄 Resume Optimizer

Paste a job description → get your resume automatically tailored with keyword matching, gap analysis, and rewritten bullet points.

## Features

- 🔑 **Keyword extraction** — pulls required skills and keywords from JD
- 📊 **Gap analysis** — shows what's missing from your resume
- ✍️ **Bullet rewriter** — rewrites your experience bullets to match JD language
- 📈 **ATS score** — estimates ATS match score before and after
- 📁 Accepts `.pdf`, `.docx`, or plain text resume input

## Setup

```bash
git clone https://github.com/nki9i/resume-optimizer
cd resume-optimizer
pip install -r requirements.txt
export OPENAI_API_KEY=your_key_here
streamlit run app.py
```

## Usage

1. Paste or upload your resume
2. Paste the job description
3. Click **Optimize** — get a rewritten resume + gap report

## Tech Stack

Python · OpenAI GPT-4o · Streamlit · PyPDF2 · python-docx · spaCy
