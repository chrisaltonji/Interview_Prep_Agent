import json
import anthropic
from dotenv import load_dotenv
from src.models import (
    ParsedPosting,
    ResumeAnalysis,
    CompanyResearch,
    CategoryAssessment,
    ScoreFit,
)


# --- Tool Schemas (what Claude sees) ---

parse_job_posting_schema = {
    "name": "parse_job_posting",
    "description": "Parse a raw job posting into structured sections. Use when you have job posting text and need to extract the title, requirements, tech stack, responsibilities, and other structured fields.",
    "input_schema": {
        "type": "object",
        "properties": {
            "job_posting_raw": {
                "type": "string",
                "description": "The raw text from the job posting to be parsed into sections.",
            }
        },
        "required": ["job_posting_raw"],
    },
}

analyze_resume_schema = {
    "name": "analyze_resume",
    "description": "Extract structured information from a resume. Use when you have resume text and need to categorize skills, experience, roles, projects, and programming languages.",
    "input_schema": {
        "type": "object",
        "properties": {
            "resume": {
                "type": "string",
                "description": "Raw string data of the user's professional resume.",
            }
        },
        "required": ["resume"],
    },
}

research_company_schema = {
    "name": "research_company",
    "description": "Research a company to gather information about culture, products, hiring trends, and strategic priorities. Use when you need context about the company behind a job posting.",
    "input_schema": {
        "type": "object",
        "properties": {
            "company_name": {
                "type": "string",
                "description": "The name of the company to research.",
            },
            "company_website": {
                "type": "string",
                "description": "Website URL for the company, if available.",
            },
        },
        "required": ["company_name"],
    },
}

score_fit_schema = {
    "name": "score_fit",
    "description": "Calculate an overall fit score from category assessments and produce a structured report with strengths, weaknesses, talking points, and questions. Use after parsing the job posting, analyzing the resume, and researching the company.",
    "input_schema": {
        "type": "object",
        "properties": {
            "category_assessments": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "score": {
                            "type": "number",
                            "description": "A score between 1 and 10 for this category.",
                        },
                        "category": {
                            "type": "string",
                            "description": "The name of the category being assessed.",
                        },
                        "weighting": {
                            "type": "number",
                            "description": "A value between 0.1 and 1.0 for category importance.",
                        },
                    },
                    "required": ["score", "category"],
                },
                "description": "List of scored categories with optional weightings.",
            },
            "strengths": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Attributes where the applicant's resume aligns with the job posting.",
            },
            "weaknesses": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Attributes where the applicant's resume does not satisfy requirements.",
            },
            "company_information": {
                "type": "string",
                "description": "Summary of company context relevant to the interview.",
            },
            "talking_points": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Suggested talking points for the interview.",
            },
            "questions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Suggested questions to ask the interviewer.",
            },
        },
        "required": [
            "category_assessments",
            "strengths",
            "weaknesses",
            "company_information",
            "talking_points",
            "questions",
        ],
    },
}

ALL_TOOL_SCHEMAS = [
    parse_job_posting_schema,
    analyze_resume_schema,
    research_company_schema,
    score_fit_schema,
]


# --- Tool Implementations (what actually runs) ---

load_dotenv()
client = anthropic.Anthropic()


def extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        cleaned = cleaned.rsplit("```", 1)[0]
    return json.loads(cleaned)


def parse_job_posting(job_posting_raw: str) -> ParsedPosting:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Extract structured information from this job posting.
Return a JSON object with these fields:
- title (string)
- company (string)
- requirements (list of strings)
- tech_stack (list of strings)
- responsibilities (list of strings)
- nice_to_haves (list of strings, empty if none)
- salary (string or null)
- location (string or null)
- team (string or null)
- url (string or null)
- coding_level (string or null, e.g. "heavy", "moderate", "minimal")
- coding_languages (list of strings, empty if none)

Return ONLY valid JSON, no other text.

Job posting:
{job_posting_raw}""",
            }
        ],
    )
    data = extract_json(response.content[0].text)
    return ParsedPosting(**data)


def analyze_resume(resume: str) -> ResumeAnalysis:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Extract structured information from this resume.
Return a JSON object with these fields:
- skills (list of strings)
- years_experience (integer or null)
- roles (list of strings - all roles held)
- current_role (string or null)
- programming_languages (list of strings, empty if none)
- projects (list of strings - brief project descriptions)
- education (list of strings)
- certifications (list of strings, empty if none)

Return ONLY valid JSON, no other text.

Resume:
{resume}""",
            }
        ],
    )
    data = extract_json(response.content[0].text)
    return ResumeAnalysis(**data)


def research_company(company_name: str, company_website: str = "") -> CompanyResearch:
    context = f"Company: {company_name}"
    if company_website:
        context += f"\nWebsite: {company_website}"

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Provide research about this company based on your training knowledge.
Return a JSON object with these fields:
- company_name (string)
- culture (string or null - work culture description)
- recent_news (list of strings - notable recent developments)
- products (list of strings - main products or services)
- hiring_trends (string or null - current hiring patterns)
- target_customers (string or null - who they sell to)
- workforce_size (string or null - approximate employee count)
- strategic_priorities (list of strings - current strategic focus areas)

Return ONLY valid JSON, no other text.

{context}""",
            }
        ],
    )
    data = extract_json(response.content[0].text)
    return CompanyResearch(**data)


def score_fit(
    category_assessments: list[dict],
    strengths: list[str],
    weaknesses: list[str],
    company_information: str,
    talking_points: list[str],
    questions: list[str],
) -> ScoreFit:
    assessments = [CategoryAssessment(**ca) for ca in category_assessments]

    total_weighted_score = sum(a.score * a.weighting for a in assessments)
    total_weight = sum(a.weighting for a in assessments)
    overall_score = round(total_weighted_score / total_weight * 10, 1) if total_weight > 0 else 0.0

    return ScoreFit(
        overall_score=overall_score,
        category_assessments=assessments,
        strengths=strengths,
        weaknesses=weaknesses,
        company_information=company_information,
        talking_points=talking_points,
        questions=questions,
    )


# --- Dispatch (how agent.py routes tool calls) ---

TOOL_FUNCTIONS = {
    "parse_job_posting": parse_job_posting,
    "analyze_resume": analyze_resume,
    "research_company": research_company,
    "score_fit": score_fit,
}


def run_tool(tool_name: str, tool_input: dict) -> str:
    fn = TOOL_FUNCTIONS[tool_name]
    result = fn(**tool_input)
    return result.model_dump_json()
