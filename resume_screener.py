"""
Resume-to-Job-Description Screener
-----------------------------------
A small AI-powered tool that compares a candidate's resume against a job
description and produces a match score, missing keywords, and concrete
suggestions to improve the resume for that specific role.

Why I built this: while applying for jobs myself, I kept manually re-reading
job descriptions and my resume side by side trying to guess what a recruiter
or ATS would flag. I figured an LLM could do that comparison far faster and
more consistently, so I built this as a quick, practical automation.

How it works:
1. Extract text from a resume PDF (PyPDF2)
2. Take a job description as plain text (pasted or loaded from a .txt file)
3. Send both to the Claude API with a structured prompt
4. Parse the model's JSON response and print a clean report to the terminal

Usage:
    python resume_screener.py --resume path/to/resume.pdf --jd path/to/jd.txt

Requirements:
    pip install anthropic PyPDF2
    Set your API key as an environment variable: ANTHROPIC_API_KEY
"""

import argparse
import json
import os
import sys

from PyPDF2 import PdfReader
import anthropic


def extract_text_from_pdf(pdf_path: str) -> str:
    """Pull all text out of a PDF resume."""
    reader = PdfReader(pdf_path)
    text_parts = []
    for page in reader.pages:
        text_parts.append(page.extract_text() or "")
    return "\n".join(text_parts).strip()


def load_job_description(jd_path: str) -> str:
    """Load job description text from a .txt file."""
    with open(jd_path, "r", encoding="utf-8") as f:
        return f.read().strip()


def build_prompt(resume_text: str, jd_text: str) -> str:
    return f"""You are an expert technical recruiter. Compare the RESUME against the
JOB DESCRIPTION below and evaluate the candidate's fit.

Respond ONLY with valid JSON (no markdown, no preamble) in exactly this shape:

{{
  "match_score": <integer 0-100>,
  "strengths": [<3-5 short strings: what aligns well>],
  "gaps": [<3-5 short strings: what's missing or weak>],
  "missing_keywords": [<list of important keywords/skills in the JD that are absent from the resume>],
  "suggestions": [<3-5 short, concrete, actionable suggestions to improve the resume for THIS role>],
  "summary": "<2-3 sentence overall verdict>"
}}

RESUME:
\"\"\"
{resume_text}
\"\"\"

JOB DESCRIPTION:
\"\"\"
{jd_text}
\"\"\"
"""


def call_claude(prompt: str) -> dict:
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = "".join(
        block.text for block in response.content if block.type == "text"
    )

    # Strip accidental markdown fences, just in case
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        print("Could not parse model response as JSON. Raw output below:\n")
        print(raw_text)
        sys.exit(1)


def print_report(result: dict) -> None:
    print("\n" + "=" * 60)
    print(f"  MATCH SCORE: {result.get('match_score', 'N/A')}/100")
    print("=" * 60)

    print("\n✅ STRENGTHS")
    for item in result.get("strengths", []):
        print(f"  - {item}")

    print("\n⚠️  GAPS")
    for item in result.get("gaps", []):
        print(f"  - {item}")

    print("\n🔑 MISSING KEYWORDS")
    for item in result.get("missing_keywords", []):
        print(f"  - {item}")

    print("\n💡 SUGGESTIONS")
    for item in result.get("suggestions", []):
        print(f"  - {item}")

    print("\n📝 SUMMARY")
    print(f"  {result.get('summary', '')}")
    print("\n" + "=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="AI-powered resume vs job description screener")
    parser.add_argument("--resume", required=True, help="Path to resume PDF")
    parser.add_argument("--jd", required=True, help="Path to job description .txt file")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: Please set the ANTHROPIC_API_KEY environment variable.")
        sys.exit(1)

    print("Reading resume...")
    resume_text = extract_text_from_pdf(args.resume)

    print("Reading job description...")
    jd_text = load_job_description(args.jd)

    print("Analyzing with Claude...\n")
    prompt = build_prompt(resume_text, jd_text)
    result = call_claude(prompt)

    print_report(result)

    # Save report to a JSON file alongside the resume for later reference
    output_path = os.path.splitext(args.resume)[0] + "_match_report.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Full report saved to: {output_path}")


if __name__ == "__main__":
    main()
