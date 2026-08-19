import os
import json
import re

def analyze_job_description(job_title, company_name, description):
    """
    Analyzes a job description using Gemini/OpenAI API if key is available,
    otherwise uses an intelligent rule-based NLP extraction engine.
    """
    gemini_key = os.environ.get("GEMINI_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            prompt = f"""
            Analyze the following job description for the role "{job_title}" at "{company_name}".
            Return a JSON object with the exact keys:
            - "job_summary": concise 2-3 sentence overview
            - "required_skills": list of top 5 key skills required
            - "required_experience": required years/level of experience
            - "important_technologies": list of main tech stack tools/frameworks
            - "interview_suggestions": list of 3-4 interview prep tips
            - "match_score": integer score out of 100 assessing clarity/completeness
            - "generated_questions": list of 4 likely technical/behavioral interview questions

            Job Description:
            {description}
            """
            response = model.generate_content(prompt)
            data = json.loads(re.sub(r'```json|```', '', response.text).strip())
            return format_ai_response(data)
        except Exception:
            pass # fallback to smart analyzer

    # Smart Rule-Based Fallback NLP Analyzer
    return smart_fallback_analyzer(job_title, company_name, description)


def smart_fallback_analyzer(job_title, company_name, description):
    desc_lower = description.lower()
    
    # Common tech keywords database
    tech_catalog = [
        'Python', 'Django', 'Flask', 'FastAPI', 'JavaScript', 'TypeScript', 'React', 'Vue', 'Angular',
        'Node.js', 'Express', 'HTML', 'CSS', 'Tailwind', 'Bootstrap', 'SQL', 'PostgreSQL', 'MySQL',
        'MongoDB', 'Redis', 'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'Git', 'CI/CD', 'REST API',
        'GraphQL', 'Linux', 'Java', 'C++', 'C#', '.NET', 'Go', 'Rust', 'PHP', 'Laravel', 'Swift', 'Kotlin'
    ]
    
    found_tech = [tech for tech in tech_catalog if tech.lower() in desc_lower]
    if not found_tech:
        found_tech = ['Software Development', 'Web Technologies', 'Version Control (Git)', 'Database Management']

    # Experience extraction
    exp_match = re.search(r'(\d+\+?\s*(?:-\s*\d+)?\s*(?:years?|yrs?))', description, re.IGNORECASE)
    if exp_match:
        required_exp = f"{exp_match.group(1)} of relevant professional experience"
    elif 'senior' in job_title.lower() or 'lead' in job_title.lower():
        required_exp = "5+ years of senior-level engineering experience"
    elif 'junior' in job_title.lower() or 'entry' in job_title.lower() or 'intern' in job_title.lower():
        required_exp = "0-2 years or strong foundational entry-level experience"
    else:
        required_exp = "2-4 years of software engineering / industry experience"

    # Skill extraction
    skills = []
    if 'problem solving' in desc_lower or 'analytic' in desc_lower:
        skills.append('Analytical Problem Solving')
    if 'team' in desc_lower or 'collaborat' in desc_lower:
        skills.append('Cross-functional Collaboration')
    if 'communication' in desc_lower:
        skills.append('Technical Communication')
    if 'agile' in desc_lower or 'scrum' in desc_lower:
        skills.append('Agile / Scrum Methodologies')
    if 'architecture' in desc_lower or 'design' in desc_lower:
        skills.append('System Architecture & API Design')
    
    if len(skills) < 3:
        skills.extend(['Full-stack Application Development', 'Clean Code & Testing Best Practices', 'Database Optimization'])

    summary = (
        f"The {job_title} role at {company_name} focuses on building and maintaining scalable systems. "
        f"Key responsibilities include working with {', '.join(found_tech[:3])} to deliver high-quality software solution. "
        f"Candidates should demonstrate strong technical execution and team collaboration."
    )

    suggestions = [
        f"Review core fundamentals of {found_tech[0] if found_tech else 'primary tech stack'} and object-oriented architecture.",
        "Prepare STAR-format examples highlighting past projects, challenges faced, and trade-offs made.",
        f"Research {company_name}'s product architecture and recent engineering blog posts or domain challenges.",
        "Practice whiteboarding system design or coding live code samples with clean readability."
    ]

    questions = [
        f"How have you used {found_tech[0] if found_tech else 'frameworks'} to solve complex performance or architectural bottlenecks?",
        "Walk me through a challenging bug you encountered in production and how you diagnosed and fixed it.",
        f"How do you ensure code quality and maintainability when working in a fast-paced environment at {company_name}?",
        "Tell me about a time you had a technical disagreement with a teammate. How did you resolve it?"
    ]

    # Calculate match score based on description depth
    words_count = len(description.split())
    if words_count > 150:
        match_score = 92
    elif words_count > 75:
        match_score = 84
    else:
        match_score = 75

    return {
        "job_summary": summary,
        "required_skills": "\n".join([f"• {s}" for s in skills[:5]]),
        "required_experience": required_exp,
        "important_technologies": ", ".join(found_tech),
        "interview_suggestions": "\n".join([f"• {s}" for s in suggestions]),
        "match_score": match_score,
        "generated_questions": "\n".join([f"{i+1}. {q}" for i, q in enumerate(questions)])
    }


def format_ai_response(data):
    def to_bullets(val):
        if isinstance(val, list):
            return "\n".join([f"• {item}" for item in val])
        return str(val)

    def to_numbered(val):
        if isinstance(val, list):
            return "\n".join([f"{i+1}. {item}" for i, item in enumerate(val)])
        return str(val)

    def to_comma(val):
        if isinstance(val, list):
            return ", ".join(val)
        return str(val)

    return {
        "job_summary": data.get("job_summary", "Summary not generated."),
        "required_skills": to_bullets(data.get("required_skills", [])),
        "required_experience": str(data.get("required_experience", "Not specified")),
        "important_technologies": to_comma(data.get("important_technologies", [])),
        "interview_suggestions": to_bullets(data.get("interview_suggestions", [])),
        "match_score": int(data.get("match_score", 85)),
        "generated_questions": to_numbered(data.get("generated_questions", []))
    }
