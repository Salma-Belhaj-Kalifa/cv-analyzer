import re

SKILL_CATEGORIES = {
    "Programmation": ["python", "javascript", "java", "c++", "c#", "php", "ruby", "go", "rust", "swift", "kotlin", "node.js"],
    "Frameworks": ["react", "react.js", "next.js", "vue.js", "angular", "flask", "fastapi", "django", "spring", "laravel", "express"],
    "Data Science / ML": ["opencv", "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy", "keras", "jupyter", "machine learning", "deep learning", "ai", "intelligence artificielle", "data science"],
    "Web": ["html", "css", "sass", "bootstrap", "tailwind", "jquery"],
    "Bases de données": ["sql", "mysql", "postgresql", "mongodb", "redis", "oracle", "sqlite"],
    "DevOps / Outils": ["docker", "kubernetes", "git", "github", "gitlab", "jenkins", "ci/cd", "linux", "ubuntu", "windows"],
    "Cloud": ["aws", "azure", "gcp", "heroku", "vercel"],
    "Méthodologies": ["agile", "scrum", "kanban", "rest api", "api rest", "graphql", "microservices"]
}

SKILL_KEYWORDS = [skill for category in SKILL_CATEGORIES.values() for skill in category]

def normalize_skill(skill):
    """Normalize skill names for better matching."""
    return skill.lower().replace('.js', '').replace(' ', '').replace('.', '')

def extract_skills(text):
    text_lower = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        if skill in text_lower:
            found.append(normalize_skill(skill))
    # Utiliser regex pour capturer des contextes comme "expérience en Python"
    pattern = r'\b(?:expérience|compétence|maîtrise|connaissance)\s+(?:en\s+)?(' + '|'.join(SKILL_KEYWORDS) + r')\b'
    matches = re.findall(pattern, text_lower, re.IGNORECASE)
    found.extend([normalize_skill(match) for match in matches])
    return list(set(found))

def extract_experience(text):
    """
    Estime l'expérience professionnelle en années.
    Tente d'identifier les périodes de travail à partir des années et des mentions d'expérience.
    """
    total_months = 0

    # Pattern pour périodes : 2018-2022, 2018 à 2022, de 2018 à 2022, 2018 au 2022
    period_patterns = [
        r"(\d{4})\s*[\-–—]\s*(\d{4})",
        r"de\s*(\d{4})\s*(?:à|au|jusqu'à)\s*(\d{4})",
        r"(\d{4})\s*(?:à|au|jusqu'à)\s*(\d{4})"
    ]

    for pattern in period_patterns:
        for start, end in re.findall(pattern, text, re.IGNORECASE):
            start_year = int(start)
            end_year = int(end)
            if end_year >= start_year:
                total_months += (end_year - start_year) * 12

    # Pattern pour durées explicites : "3 ans", "6 mois"
    duration_patterns = [
        r"(\d+)\s*(ans?|année[s]?)",
        r"(\d+)\s*mois"
    ]

    for pattern in duration_patterns:
        for match in re.findall(pattern, text, re.IGNORECASE):
            num = int(match[0])
            unit = match[1].lower() if len(match) > 1 else ""
            if "an" in unit:
                total_months += num * 12
            elif "mois" in unit:
                total_months += num

    # Convertir en années
    experience_years = round(total_months / 12, 1)
    # Si trop grande (>50 ans), probablement erreur, ignorer
    if experience_years > 50:
        return "Non spécifié"
    return f"~{experience_years} ans" if experience_years > 0 else "Non spécifié"
