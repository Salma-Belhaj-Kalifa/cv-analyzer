# modules/job_matching.py
from sentence_transformers import SentenceTransformer
import numpy as np
import re
from modules.skill_extraction import extract_skills, normalize_skill
from modules.section_detection import detect_sections

# Charger le modèle de sentence embeddings français
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# Synonymes pour normalisation
SKILL_SYNONYMS = {
    "nodejs": ["node.js", "nodejs", "node js"],
    "react": ["react", "reactjs", "react.js"],
    "restapi": ["rest api", "api rest"],
    "nextjs": ["next.js", "nextjs"],
    "nestjs": ["nest.js", "nestjs"]
}

# Compétences clés pour booster le score
KEY_SKILLS = {"javascript", "react", "nodejs", "mysql", "mongodb", "restapi", "nextjs", "nestjs"}

def normalize_skill_with_synonyms(skill):
    """Normalise les compétences et gère les synonymes"""
    skill_norm = skill.lower().replace(".", "").replace(" ", "")
    for key, variants in SKILL_SYNONYMS.items():
        if skill_norm in [v.replace(".", "").replace(" ", "") for v in variants]:
            return key
    return skill_norm

def get_relevant_text(cv_text, job_text):
    """
    Sélectionne les sections pertinentes pour le matching :
    - CV : skills, summary, experience
    - Offre d'emploi : texte complet (ou skills + description si disponible)
    """
    sections = detect_sections(cv_text)
    relevant_sections = []
    for sec in ['skills', 'summary', 'experience']:
        if sec in sections:
            relevant_sections.append(sections[sec])
    cv_relevant_text = " ".join(relevant_sections)
    job_relevant_text = job_text  # Ici on peut aussi détecter les sections
    return cv_relevant_text, job_relevant_text

def compute_skill_score(cv_skills, job_skills, key_skills=None):
    """
    Calcule la similarité des compétences entre CV et offre d'emploi
    avec boost sur les compétences clés.
    """
    if not cv_skills or not job_skills:
        return 0.0

    cv_skills = set(normalize_skill_with_synonyms(s) for s in cv_skills)
    job_skills = set(normalize_skill_with_synonyms(s) for s in job_skills)

    # Similarité Jaccard
    intersection = cv_skills.intersection(job_skills)
    union = cv_skills.union(job_skills)
    score = len(intersection) / len(union) if union else 0.0

    # Boost compétences clés
    if key_skills:
        key_overlap = len(intersection.intersection(set(key_skills)))
        score = min(1.0, score + 0.2 * key_overlap)

    return score

def compute_text_similarity(cv_text, job_text):
    """
    Calcule la similarité cosinus entre CV et offre d'emploi.
    Se base uniquement sur le texte pertinent.
    """
    if not cv_text.strip() or not job_text.strip():
        return 0.0

    cv_embedding = model.encode(cv_text, convert_to_tensor=True)
    job_embedding = model.encode(job_text, convert_to_tensor=True)

    # Similarité cosinus
    cos_sim = np.dot(cv_embedding, job_embedding) / (np.linalg.norm(cv_embedding) * np.linalg.norm(job_embedding))
    return float(np.clip(cos_sim, 0.0, 1.0))  # Assure que le score est entre 0 et 1

def compute_similarity(cv_text, job_text):
    """
    Calcule un score de correspondance (%) entre un CV et une offre d'emploi.
    Combine texte pertinent et compétences avec pondération adaptative.
    """
    # --- Extraire texte pertinent ---
    cv_relevant_text, job_relevant_text = get_relevant_text(cv_text, job_text)

    # --- Extraire compétences ---
    cv_skills = extract_skills(cv_text)
    job_skills = extract_skills(job_text)

    # --- Calculer scores ---
    skill_score = compute_skill_score(cv_skills, job_skills, key_skills=KEY_SKILLS)
    text_score = compute_text_similarity(cv_relevant_text, job_relevant_text)

    # --- Combiner scores dynamiquement ---
    if skill_score > 0:
        combined_score = 0.6 * text_score + 0.4 * skill_score
    else:
        combined_score = text_score

    return round(combined_score * 100, 2)
