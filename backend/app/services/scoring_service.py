import re
from typing import List, Dict, Any, Tuple
from app.services.nlp_service import calculate_cosine_similarity
from app.services.skill_service import extract_skills, calculate_skills_score
from app.utils.logger import setup_logger

logger = setup_logger("scoring_service")

# Action verbs to score resume impact
ACTION_VERBS = {
    "engineered", "implemented", "optimized", "designed", "developed", "led", "scaled", 
    "built", "managed", "created", "architected", "delivered", "mentored", "orchestrated",
    "integrated", "pioneered", "refactored", "automated", "streamlined", "accelerated"
}

# Heuristics for structural checks
REQUIRED_SECTIONS = ["education", "experience", "projects", "skills"]

def analyze_keyword_density(resume_text: str, jd_text: str) -> List[Dict[str, Any]]:
    """
    Analyzes and compares keyword frequencies of top terms in the Job Description.
    Excludes numbers and extremely short words. Returns a maximum of 10 keywords.
    """
    if not jd_text:
        return []
        
    # Standardize and extract words of 3+ letters
    jd_words = re.findall(r"\b[a-zA-Z]{3,}\b", jd_text.lower())
    resume_words = re.findall(r"\b[a-zA-Z]{3,}\b", resume_text.lower())
    
    # Generic filler words to exclude from density (standard stop list additions)
    custom_stops = {
        "and", "the", "for", "with", "you", "are", "our", "will", "this", "that",
        "their", "from", "have", "with", "about", "your", "who", "what", "how",
        "work", "team", "role", "highly", "skills", "experience", "required",
        "looking", "ability", "strong", "using", "years", "candidate", "seeking"
    }
    
    # Calculate JD frequencies
    jd_freq = {}
    for word in jd_words:
        if word not in custom_stops:
            jd_freq[word] = jd_freq.get(word, 0) + 1
            
    # Sort by frequency in JD to get top keywords
    top_jd_words = sorted(jd_freq.items(), key=lambda x: x[1], reverse=True)[:10]
    
    # Calculate Resume frequencies for these top terms
    resume_freq = {}
    for word in resume_words:
        if word in jd_freq:
            resume_freq[word] = resume_freq.get(word, 0) + 1
            
    # Structure return response
    density_map = []
    for word, jd_count in top_jd_words:
        density_map.append({
            "keyword": word,
            "resume_count": resume_freq.get(word, 0),
            "jd_count": jd_count
        })
        
    return density_map

def calculate_impact_and_readability(raw_text: str) -> Tuple[float, float, int, int]:
    """
    Calculates:
    - Impact Score (based on action verbs & quantified impact metrics).
    - Readability Score (estimated clarity and sentence structure).
    - Action Verb Count.
    - Quantified Metric Count.
    """
    if not raw_text:
        return 0.0, 0.0, 0, 0
        
    normalized = raw_text.lower()
    
    # 1. Count action verbs
    words = re.findall(r"\b[a-zA-Z]+\b", normalized)
    action_verb_matches = [w for w in words if w in ACTION_VERBS]
    action_verb_count = len(action_verb_matches)
    
    # 2. Count quantified metrics (percentages, currencies, multipliers, etc.)
    # Examples: 40%, $5M, scaled to 10x, 200ms
    metric_patterns = [
        r"\b\d+%\b",                                        # Percentages
        r"\$\d+(?:\.\d+)?\s*(?:million|billion|k|m|b)?\b",  # Monetary values
        r"\b\d+x\b",                                        # Growth rates (e.g. 5x)
        r"\b\d+\s*ms\b",                                    # Latencies (e.g. 100ms)
        r"\bscaled\s+(?:to|up\s+to)?\s*\d+\b"              # Scaled metrics
    ]
    
    metric_count = 0
    for pattern in metric_patterns:
        matches = re.findall(pattern, normalized)
        metric_count += len(matches)
        
    # Compute Impact score (scale 0-100)
    # Give 10 pts per action verb (max 50) and 15 pts per quantified metric (max 50)
    impact_score = min(50.0, action_verb_count * 10.0) + min(50.0, metric_count * 15.0)
    
    # 3. Readability check (Flesch-Kincaid simplification)
    # Average sentence length (words per sentence) and word complexity
    sentences = re.split(r"[.!?]+", raw_text)
    sentence_count = max(1, len([s for s in sentences if s.strip()]))
    word_count = max(1, len(words))
    
    avg_sentence_len = word_count / sentence_count
    
    # Long sentences degrade readability. Optimal business sentence is 15-20 words.
    if avg_sentence_len > 30:
        # Too wordy
        readability_score = max(40.0, 100.0 - (avg_sentence_len - 30) * 2)
    elif avg_sentence_len < 6:
        # Too choppy
        readability_score = max(50.0, 100.0 - (6 - avg_sentence_len) * 5)
    else:
        # Excellent range
        readability_score = 95.0
        
    return round(impact_score, 2), round(readability_score, 2), action_verb_count, metric_count

def generate_recommendations(
    overall_score: float,
    missing_skills: List[str],
    parsed_sections: Dict[str, str],
    action_verb_count: int,
    metric_count: int
) -> List[str]:
    """Generates targeted action items to improve the resume matching."""
    recommendations = []
    
    # 1. Missing skills suggestions
    if missing_skills:
        for skill in missing_skills[:3]:
            recommendations.append(
                f"Add details of any project or experience working with '{skill.title()}' to match the core job requirements."
            )
            
    # 2. Structure section failures
    for section in REQUIRED_SECTIONS:
        if not parsed_sections.get(section) or len(parsed_sections.get(section, "")) < 30:
            recommendations.append(
                f"Missing or brief '{section.title()}' section. Format this section with a clear markdown or list structure."
            )
            
    # 3. Action Verb feedback
    if action_verb_count < 3:
        recommendations.append(
            "Use stronger action-oriented verbs (e.g. 'Engineered', 'Orchestrated', 'Optimized') to begin your experience bullet points."
        )
        
    # 4. Metric feedback
    if metric_count < 2:
        recommendations.append(
            "Quantify your accomplishments with key results (e.g., 'improved page load speeds by 40%', 'reduced infrastructure costs by $15k')."
        )
        
    # 5. Low overall match score suggestion
    if overall_score < 60:
        recommendations.append(
            "Align your vocabulary more closely with the Job Description to improve overall ATS parser scoring."
        )
        
    # Return at least a default if resume is near perfect
    if not recommendations:
        recommendations.append("Your resume is highly optimized for this role! Ensure formatting is clean and details are up to date.")
        
    return recommendations

def generate_ai_summary(
    overall_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    action_verb_count: int,
    metric_count: int
) -> Dict[str, Any]:
    """Generates dynamic AI-like Strengths, Weaknesses, and Evaluation Summary."""
    strengths = []
    weaknesses = []
    
    # Strengths
    if len(matched_skills) >= 3:
        strengths.append(f"Demonstrates alignment on key technologies: {', '.join([s.title() for s in matched_skills[:3]])}.")
    if action_verb_count >= 5:
        strengths.append("Highly action-oriented narrative style indicating strong agency and leadership.")
    if metric_count >= 3:
        strengths.append("Great usage of quantified data and metric-driven achievements to support claims.")
    if not strengths:
        strengths.append("Clean document structure and layout.")
        
    # Weaknesses
    if len(missing_skills) >= 3:
        weaknesses.append(f"Missing essential tech stack requirements: {', '.join([s.title() for s in missing_skills[:3]])}.")
    if action_verb_count < 3:
        weaknesses.append("Passive job descriptions lacking strong impact-driven vocabulary.")
    if metric_count < 2:
        weaknesses.append("Lacks quantifiable data, making it difficult to judge scale or success of previous work.")
    if not weaknesses:
        weaknesses.append("Minor alignment adjustments needed.")
        
    # Summary Evaluation
    if overall_score >= 80:
        evaluation = "Excellent candidate with great technical synergy and strong metric-backed accomplishments. Strongly recommend for interview."
    elif overall_score >= 60:
        evaluation = "Solid match with good relevant skills, but requires tailoring to highlight missing core requirements and increase impact metrics."
    else:
        evaluation = "Low alignment. Candidate demonstrates basic credentials but lacks several key requirements. Significant updates required."
        
    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "evaluation": evaluation
    }

def analyze_resume_against_jd(
    resume_text: str,
    parsed_sections: Dict[str, str],
    jd_text: str
) -> Dict[str, Any]:
    """
    Main orchestration service. Runs parser extracts, NLP cosine similarities,
    skills scoring, metrics calculation, and aggregates the final response payload.
    """
    # 1. Semantic Match (Cosine Similarity via TF-IDF) - 40%
    semantic_score = calculate_cosine_similarity(resume_text, jd_text)
    
    # 2. Extract Skills and calculate Skill Match Score - 40%
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)
    skills_score, matched_skills, missing_skills = calculate_skills_score(resume_skills, jd_skills)
    
    # 3. Sectional Integrity Check (Experience) - 10%
    # Checks presence of required segments in the parsed sections dictionary
    present_sections_count = sum(
        1 for sec in REQUIRED_SECTIONS 
        if parsed_sections.get(sec) and len(parsed_sections.get(sec, "").strip()) > 30
    )
    experience_score = (present_sections_count / len(REQUIRED_SECTIONS)) * 100
    
    # 4. Strength Analysis Score (Impact & Readability) - 10%
    impact_score, readability_score, action_verbs, metrics = calculate_impact_and_readability(resume_text)
    
    # 5. Aggregate Overall Score
    overall_score = (
        (semantic_score * 0.40) + 
        (skills_score * 0.40) + 
        (experience_score * 0.10) + 
        (impact_score * 0.10)
    )
    overall_score = round(overall_score, 2)
    
    # 6. Keyword density analysis
    density_map = analyze_keyword_density(resume_text, jd_text)
    
    # 7. Recommendations
    recommendations = generate_recommendations(
        overall_score, missing_skills, parsed_sections, action_verbs, metrics
    )
    
    # 8. AI-powered summary
    ai_summary = generate_ai_summary(
        overall_score, matched_skills, missing_skills, action_verbs, metrics
    )
    
    return {
        "overall_score": overall_score,
        "score_breakdown": {
            "semantic": semantic_score,
            "skills": skills_score,
            "experience": experience_score,
            "impact": impact_score
        },
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "keyword_density": density_map,
        "recommendations": recommendations,
        "ai_summary": ai_summary,
        "parsed_sections": parsed_sections
    }
