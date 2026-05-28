import re
from typing import List, Dict, Set, Tuple
from app.utils.logger import setup_logger

logger = setup_logger("skill_service")

# Taxonomy definition
SKILL_TAXONOMY = {
    # Programming Languages
    "python": "Programming Languages",
    "javascript": "Programming Languages",
    "typescript": "Programming Languages",
    "java": "Programming Languages",
    "c++": "Programming Languages",
    "c#": "Programming Languages",
    "go": "Programming Languages",
    "rust": "Programming Languages",
    "ruby": "Programming Languages",
    "php": "Programming Languages",
    "swift": "Programming Languages",
    "kotlin": "Programming Languages",
    "scala": "Programming Languages",
    "sql": "Programming Languages",
    "html": "Programming Languages",
    "css": "Programming Languages",
    "r": "Programming Languages",
    
    # Frameworks & Libraries
    "react": "Frameworks & Libraries",
    "angular": "Frameworks & Libraries",
    "vue": "Frameworks & Libraries",
    "fastapi": "Frameworks & Libraries",
    "django": "Frameworks & Libraries",
    "flask": "Frameworks & Libraries",
    "express": "Frameworks & Libraries",
    "nestjs": "Frameworks & Libraries",
    "spring boot": "Frameworks & Libraries",
    "pytorch": "Frameworks & Libraries",
    "tensorflow": "Frameworks & Libraries",
    "keras": "Frameworks & Libraries",
    "pandas": "Frameworks & Libraries",
    "numpy": "Frameworks & Libraries",
    "scikit-learn": "Frameworks & Libraries",
    "next.js": "Frameworks & Libraries",
    
    # Databases
    "postgresql": "Databases",
    "mysql": "Databases",
    "sqlite": "Databases",
    "mongodb": "Databases",
    "redis": "Databases",
    "cassandra": "Databases",
    "elasticsearch": "Databases",
    "dynamodb": "Databases",
    
    # Cloud & DevOps
    "aws": "Cloud & DevOps",
    "azure": "Cloud & DevOps",
    "gcp": "Cloud & DevOps",
    "docker": "Cloud & DevOps",
    "kubernetes": "Cloud & DevOps",
    "jenkins": "Cloud & DevOps",
    "terraform": "Cloud & DevOps",
    "ansible": "Cloud & DevOps",
    "git": "Cloud & DevOps",
    "github actions": "Cloud & DevOps",
    "gitlab ci": "Cloud & DevOps",
    
    # AI/ML/NLP
    "machine learning": "AI/ML/NLP",
    "deep learning": "AI/ML/NLP",
    "natural language processing": "AI/ML/NLP",
    "computer vision": "AI/ML/NLP",
    "llm": "AI/ML/NLP",
    "generative ai": "AI/ML/NLP",
    "langchain": "AI/ML/NLP",
    "spacy": "AI/ML/NLP",
    "nltk": "AI/ML/NLP"
}

# Skill weight system to reward key complex skills more than minor utilities
SKILL_WEIGHTS = {
    # Core Languages (High Weight)
    "python": 10, "go": 10, "rust": 10, "c++": 9, "java": 8, "typescript": 8, "javascript": 7, "scala": 9,
    # Frameworks / Core Libraries
    "fastapi": 9, "react": 8, "django": 8, "spring boot": 8, "next.js": 8, "angular": 7, "vue": 7,
    # AI/ML (Highest weights)
    "machine learning": 10, "deep learning": 10, "pytorch": 10, "tensorflow": 9, "llm": 10, "generative ai": 10, "langchain": 9, "spacy": 8, "natural language processing": 9,
    # Databases / Infrastructure
    "postgresql": 8, "mongodb": 7, "redis": 7, "docker": 8, "kubernetes": 9, "terraform": 9, "aws": 8, "gcp": 8, "azure": 7,
    # Basic / Auxiliary
    "sql": 6, "git": 5, "html": 3, "css": 3, "php": 5, "sqlite": 5
}

# Synonym mapping for semantic skill match
SKILL_SYNONYMS = {
    "javascript": ["js", "javascript"],
    "typescript": ["ts", "typescript"],
    "postgresql": ["postgres", "postgresql"],
    "aws": ["amazon web services", "aws"],
    "gcp": ["google cloud platform", "gcp"],
    "azure": ["microsoft azure", "azure"],
    "machine learning": ["ml", "machine learning", "machine-learning"],
    "deep learning": ["dl", "deep learning", "deep-learning"],
    "natural language processing": ["nlp", "natural language processing", "natural-language-processing"],
    "github actions": ["github actions", "github-actions"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "elasticsearch": ["elasticsearch", "elastic search"]
}

def extract_skills(text: str) -> List[str]:
    """
    Scans raw text using regex to find matching skills from taxonomy,
    handling synonym aliases dynamically.
    """
    if not text:
        return []
        
    extracted = set()
    normalized_text = text.lower()
    
    for skill_name in SKILL_TAXONOMY.keys():
        # Check standard name
        pattern_str = r"\b" + re.escape(skill_name) + r"\b"
        # Support special characters like c++, next.js, c#
        if "++" in skill_name or ".js" in skill_name or "#" in skill_name:
            pattern_str = r"(?:^|\s)" + re.escape(skill_name) + r"(?:\s|$|\.|\,)"
            
        if re.search(pattern_str, normalized_text):
            extracted.add(skill_name)
            continue
            
        # Check synonyms
        synonyms = SKILL_SYNONYMS.get(skill_name, [])
        for syn in synonyms:
            syn_pattern = r"\b" + re.escape(syn) + r"\b"
            if re.search(syn_pattern, normalized_text):
                extracted.add(skill_name)
                break
                
    return sorted(list(extracted))

def calculate_skills_score(resume_skills: List[str], jd_skills: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Computes a weighted skill matching score.
    Returns: (Score percentage, matched list, missing list)
    """
    if not jd_skills:
        # If JD has no specified skills in taxonomy, we return a high score default or 100%
        return 100.0, [], []
        
    matched = []
    missing = []
    
    total_jd_weight = 0.0
    matched_weight = 0.0
    
    resume_set = set(resume_skills)
    
    for skill in jd_skills:
        weight = SKILL_WEIGHTS.get(skill, 5) # Default weight of 5
        total_jd_weight += weight
        
        if skill in resume_set:
            matched.append(skill)
            matched_weight += weight
        else:
            missing.append(skill)
            
    if total_jd_weight == 0:
        score = 100.0
    else:
        score = (matched_weight / total_jd_weight) * 100
        
    return round(score, 2), sorted(matched), sorted(missing)
