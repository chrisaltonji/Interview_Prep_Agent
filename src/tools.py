#Tool Definitions
parse_job_posting_schema = {
    "name":"parse_job_posting",
    "description":""" 
        This tool takes in job posting data and extracts it into a structured class object that can be queried. 
        Examples of information to extracted include but are not limited to Titles, Requirements, Company Name, Salary Information, Location, Nice to Haves, Web Link,etc.
        The tool assesses the level of coding ability required and the coding languages expected.
        """,
    "input_schema":{
        "type":"object",
        "properties":{
            "job_posting_raw":{
                "type":"string",
                "description":"The raw text from the job posting to be parsed into sections."
            }
        },
    "required":["job_posting_raw"]
    }
}

analyze_resume_schema = {
    "name":"analyze_resume",
    "description":"""
        Takes in a resume word or text document and extracts different types of information. 
        Types of information it extracts and categorizes includes Skills, Years Experience, Roles, Current Role, Programming Languages, Projects, etc.
        """,
    "input_schema":{
        "type":"object",
        "properties":{
            "resume":{
                "type":"string",
                "description":"Raw string data of the users professional resume"
            }
        },
        "required":["resume"]
    }
}  

research_company_schema = {
    "name":"research_company",
    "description":"""
        Provides a holistic assessment of the company for which the job posting information is for.
        Provides information on things like culture, salary ranges, stability, workforce makeup, target customers, etc.
        """,
    "input_schema":{
        "type":"object",
        "properties":{
            "company_name":{
                "type":"string",
                "description":"The name of the company in the job posting"
            },
            "company_website":{
                "type":"string",
                "description":"Website URL for the Company"
            }
        },
        "required":["company_name"]
    }
}

score_fit_schema = {
    "name":"score_fit",
    "description":"""
        This tool takes in one to many category assessments with scores and weightings, and returns an overall fit score.
        The tool consolidates strengths, gaps, talking points, and company information/context into a structured report.
        """,
    "input_schema":{
        "type":"object",
        "properties":{
            "category_assessments":{
                "type":"array",
                "items":{
                    "type":"object",
                    "properties":{
                        "score":{
                            "type":"number",
                            "description":"a score between 1 and 10 defining the applicants resume strength against the job posting requirements for that category"
                        },
                        "category":{
                            "type":"string",
                            "description":"The name of the category that the resume and job posting are being assessed for."
                        },
                        "weighting":{
                            "type":"number",
                            "description":"a value between 0.1 and 1.0 that defines how important the category is in the overall assessment"
                        }
                    },
                    "required":["score","category"]
                },
                "description":"List of scored categories with optional weightings"
            },
            "strengths":{
                "type":"array",
                "items":{"type":"string"},
                "description":"list of attributes where the applicants resume aligns with the job posting"
            },
            "weaknesses":{
                "type":"array",
                "items":{"type":"string"},
                "description":"list of attributes where the applicants resume does not satisfy the job posting requirements"
            },
            "company_information":{
                "type":"string",
                "description":"information about the companies growth, culture, news, etc"
            }
        },
        "required":["category_assessments","strengths","weaknesses","company_information"]
    }
}

