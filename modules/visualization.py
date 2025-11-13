import matplotlib.pyplot as plt
import io
from modules.skill_extraction import SKILL_CATEGORIES, normalize_skill

def create_skill_chart(skills):
    """Create a compact and visually appealing pie chart of skills by category."""
    if not skills:
        return None

    # Map skills to categories
    category_counts = {}
    for skill in skills:
        for category, skill_list in SKILL_CATEGORIES.items():
            if any(normalize_skill(s) == skill for s in skill_list):
                category_counts[category] = category_counts.get(category, 0) + 1
                break

    if not category_counts:
        return None

    # Prepare data
    categories = list(category_counts.keys())
    counts = list(category_counts.values())

    # Sort by count descending
    sorted_data = sorted(zip(categories, counts), key=lambda x: x[1], reverse=True)
    categories, counts = zip(*sorted_data)

    # Colors palette (modern, soft)
    colors = plt.cm.Set3.colors[:len(counts)]

    # Explode the largest slice
    explode = [0.05 if count == max(counts) else 0 for count in counts]

    # Smaller figure size for better integration in Streamlit
    fig, ax = plt.subplots(figsize=(6, 6), facecolor='white')

    wedges, texts, autotexts = ax.pie(
        counts,
        labels=None,  # Legend outside
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        wedgeprops={'edgecolor': 'white', 'linewidth': 1.0},
        explode=explode,
        shadow=True
    )

    # Improve text readability
    for autotext in autotexts:
        autotext.set_fontsize(12)
        autotext.set_color('white')
        autotext.set_fontweight('bold')

    # Title with padding
    ax.set_title('Répartition des Compétences par Catégorie', fontsize=16, fontweight='bold', pad=30, color='#4B0082')
    ax.axis('equal')

    # Legend outside chart, compact
    ax.legend(
        wedges, categories,
        title="Catégories",
        loc="center left",
        bbox_to_anchor=(1, 0, 0.4, 1),
        fontsize=10
    )

    # Save to buffer
    buf = io.BytesIO()
    fig.savefig(buf, format='PNG', bbox_inches='tight', transparent=True)
    buf.seek(0)
    plt.close(fig)
    return buf
