from pydantic import BaseModel


class ParsedPosting(BaseModel):
    title: str
    company: str
    requirements: list[str]
    tech_stack: list[str]
    responsibilities: list[str]
    nice_to_haves: list[str] = []
    salary: str | None = None
    location: str | None = None
    team: str | None = None
    url: str | None = None
    coding_level: str | None = None
    coding_languages: list[str] = []


class ResumeAnalysis(BaseModel):
    skills: list[str]
    years_experience: int | None = None
    roles: list[str]
    current_role: str | None = None
    programming_languages: list[str] = []
    projects: list[str] = []
    education: list[str] = []
    certifications: list[str] = []


class CompanyResearch(BaseModel):
    company_name: str
    culture: str | None = None
    recent_news: list[str] = []
    products: list[str] = []
    hiring_trends: str | None = None
    target_customers: str | None = None
    workforce_size: str | None = None
    strategic_priorities: list[str] = []


class CategoryAssessment(BaseModel):
    category: str
    score: float
    weighting: float = 1.0


class ScoreFit(BaseModel):
    overall_score: float
    category_assessments: list[CategoryAssessment]
    strengths: list[str]
    weaknesses: list[str]
    company_information:str
    talking_points:list[str]
    questions:list[str]
