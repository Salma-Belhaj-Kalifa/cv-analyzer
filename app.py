import streamlit as st
from modules.ocr_extraction import extract_text
from modules.section_detection import detect_sections
from modules.skill_extraction import extract_skills, extract_experience
from modules.job_matching import compute_similarity
from modules.text_summary import summarize_text
from modules.visualization import create_skill_chart

st.set_page_config(
    page_title="CV Analyzer & Job Match",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- HEADER ---
st.markdown("<h1 style='text-align: center; color: #4B0082;'>🧠 CV Analyzer & Job Match</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size:18px;'>Analyse intelligente de votre CV et comparaison automatique avec une offre d'emploi</p>", unsafe_allow_html=True)
st.markdown("---")

# --- FILE UPLOAD ---
with st.expander("📤 Téléverser votre CV (PDF, DOCX, TXT ou image)", expanded=True):
    uploaded_file = st.file_uploader(
        "Choisissez votre CV",
        type=["pdf", "docx", "txt", "png", "jpg", "jpeg"]
    )

# --- JOB OFFER INPUT ---
with st.expander("💼 Saisir l'offre d'emploi", expanded=True):
    job_title = st.text_input("Titre du poste", placeholder="Ex: Développeur Full Stack NextJS/NestJS")
    job_description = st.text_area("Description de l'offre", height=200)

# --- ANALYZE BUTTON ---
if st.button("🚀 Analyser et comparer"):
    if uploaded_file is None or not job_description:
        st.warning("⚠️ Veuillez téléverser un CV et saisir une description d'offre.")
    else:
        with st.spinner("Analyse en cours..."):
            try:
                # --- Extract text ---
                cv_text = extract_text(uploaded_file)
                if not cv_text:
                    st.error("❌ Impossible d'extraire le texte du CV. Vérifiez le format.")
                    st.stop()

                # --- Detect sections ---
                sections = detect_sections(cv_text)

                # --- Extract skills and experience ---
                skills = extract_skills(cv_text)
                experience = extract_experience(cv_text)

                # --- Summarize CV ---
                summary = summarize_text(cv_text)

                # --- Calculate similarity score ---
                match_score = compute_similarity(cv_text, job_description)

                # --- RESULTS SECTION ---
                st.markdown("## 📊 Résultats de l'analyse")
                st.markdown("### 🔹 CV Analyse vs Offre d'emploi")

                col1, col2 = st.columns([1, 1])

                # --- CV ANALYSIS CARD ---
                with col1:
                    st.markdown("<div style='background-color:#f3f3f3; padding:20px; border-radius:10px;'>"
                                f"<h3 style='color:#4B0082;'>📄 CV Analyse</h3>"
                                f"<p><strong>Résumé :</strong> {summary}</p>"
                                f"<p><strong>Compétences détectées :</strong> {', '.join(skills) if skills else 'Aucune'}</p>"
                                f"<p><strong>Expérience estimée :</strong> {experience}</p>"
                                "</div>", unsafe_allow_html=True)

                # --- MATCH RESULT CARD ---
                with col2:
                    st.markdown("<div style='background-color:#f3f3f3; padding:20px; border-radius:10px;'>"
                                f"<h3 style='color:#4B0082;'>🎯 Correspondance</h3>"
                                f"<p style='font-size:24px;'><strong>{match_score}%</strong></p>", unsafe_allow_html=True)

                    if match_score > 70:
                        st.success("Excellent match ! Votre profil correspond fortement à l’offre 💪")
                    elif match_score > 40:
                        st.info("Match partiel — plusieurs points communs ✨")
                    else:
                        st.warning("Faible correspondance. Vous pouvez adapter votre CV 🔧")

                    st.markdown(f"<p><strong>Sections détectées :</strong> {', '.join(sections.keys()) if sections else 'Aucune'}</p>", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                # --- SKILL VISUALIZATION ---
                if skills:
                    st.markdown("---")
                    st.markdown("<h3 style='text-align:center; color:#4B0082;'> Répartition des compétences</h3>", unsafe_allow_html=True)
                    chart_buf = create_skill_chart(skills)
                    if chart_buf:
                        st.image(chart_buf)
                    else:
                        st.write("Aucune compétence détectée pour la visualisation.")

            except Exception as e:
                st.error(f"❌ Une erreur est survenue : {str(e)}")
