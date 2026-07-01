# Resume Screener

A small AI-powered Python tool that compares a resume against a job description and reports:

- A match score (0–100)
- Strengths that align with the role
- Gaps / weaknesses
- Important keywords missing from the resume
- Concrete suggestions to improve the resume for that specific job

## Why I built this

While applying for jobs, I kept manually comparing my resume against each job
description, trying to guess what a recruiter would notice as missing. This
script automates that comparison using Claude, so I get a fast, consistent,
structured read instead of a manual guess every time.

## Setup

```bash
pip install anthropic PyPDF2
export ANTHROPIC_API_KEY="your-key-here"
```

## Usage

```bash
python resume_screener.py --resume my_resume.pdf --jd job_description.txt
```

The job description should be saved as a plain `.txt` file (just paste the
text of the posting into a text file).

## Output

The script prints a readable report to the terminal and also saves a full
JSON report next to your resume file (e.g. `my_resume_match_report.json`)
so you can refer back to it later or feed it into another tool.

## Example output

```
============================================================
  MATCH SCORE: 62/100
============================================================

✅ STRENGTHS
  - Strong Python and deep learning project experience
  - Graduated in the target batch year

⚠️  GAPS
  - No demonstrated use of AI tools (ChatGPT, Claude, Copilot) in workflow
  - No hackathon or self-directed AI project experience listed

🔑 MISSING KEYWORDS
  - prompt engineering
  - LLM
  - no-code/low-code

💡 SUGGESTIONS
  - Add a project section describing any AI-tool-assisted build
  - Mention specific AI tools used during coursework or projects
  - Reframe deep learning projects to highlight AI-assisted development process

📝 SUMMARY
  Solid technical foundation, but resume doesn't yet showcase active,
  hands-on use of modern AI tools, which this role explicitly screens for.
============================================================
```

## Tech used

- Python
- `anthropic` Python SDK (Claude API)
- `PyPDF2` for PDF text extraction
- JSON-structured prompting for reliable, parseable output
