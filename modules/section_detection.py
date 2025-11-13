import re

SECTION_KEYWORDS = {
    "experience": ["expérience", "expérience professionnelle", "parcours professionnel", "emploi", "poste"],
    "education": ["formation", "éducation", "diplôme", "études"],
    "skills": ["compétences", "skills", "technologies", "outils"],
    "summary": ["résumé", "profil", "objectif", "à propos"],
    "contact": ["contact", "coordonnées", "adresse", "téléphone", "email"],
    "languages": ["langues", "langage"],
    "projects": ["projets", "réalisations"],
    "certifications": ["certifications", "diplômes", "formations complémentaires"]
}

def detect_sections(text):
    """
    Détecte les sections dans le texte du CV en utilisant des regex sur les mots-clés.
    Retourne un dictionnaire avec les sections trouvées et leur contenu approximatif.
    """
    sections = {}
    lines = text.split('\n')
    current_section = None
    section_content = []

    for line in lines:
        line_lower = line.lower().strip()
        if not line_lower:
            continue
        for sec, keywords in SECTION_KEYWORDS.items():
            if any(kw in line_lower for kw in keywords):
                if current_section:
                    sections[current_section] = '\n'.join(section_content).strip()
                current_section = sec
                section_content = [line]
                break
        else:
            if current_section:
                section_content.append(line)

    if current_section:
        sections[current_section] = '\n'.join(section_content).strip()

    return sections
