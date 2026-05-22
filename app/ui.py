import os
import sys
import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional

# Add project root directory to path to allow absolute imports
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from app.retriever import RecipeRetriever
from app.rag import RecipeRAG

# Page Configuration
st.set_page_config(
    page_title="CulinaryAI | Recipe Recommendation RAG Assistant",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Glassmorphic / Dark Slate Styling
CUSTOM_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,600;1,400&display=swap');

/* Core App Styling */
.stApp {
    background-color: #0B0F19; /* Deep Rich Dark */
    color: #E2E8F0;
    font-family: 'Outfit', sans-serif;
}

/* Custom Headers */
.main-header {
    background: linear-gradient(135deg, #10B981 0%, #3B82F6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-family: 'Outfit', sans-serif;
    font-weight: 700;
    font-size: 3rem;
    text-align: center;
    margin-bottom: 0.2rem;
    letter-spacing: -1px;
}

.main-subheader {
    color: #94A3B8;
    font-size: 1.2rem;
    text-align: center;
    margin-bottom: 2rem;
    font-weight: 400;
}

/* Glassmorphic speech bubble for Chef CulinaryAI */
.chef-bubble-container {
    background: linear-gradient(135deg, rgba(22, 30, 49, 0.8) 0%, rgba(15, 23, 42, 0.8) 100%);
    border: 1px solid rgba(16, 185, 129, 0.2);
    border-radius: 24px;
    padding: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
}

.chef-avatar-section {
    display: flex;
    align-items: center;
    margin-bottom: 1rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding-bottom: 0.8rem;
}

.chef-name {
    font-size: 1.3rem;
    font-weight: 700;
    color: #10B981;
    margin-left: 0.6rem;
    letter-spacing: 0.5px;
}

/* Glassmorphic Recipe Cards */
.recipe-card {
    background: rgba(30, 41, 59, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 20px;
    padding: 1.5rem;
    height: 100%;
    box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.2);
    backdrop-filter: blur(4px);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.recipe-card:hover {
    transform: translateY(-5px);
    border-color: rgba(16, 185, 129, 0.35);
    box-shadow: 0 12px 30px 0 rgba(16, 185, 129, 0.12);
}

.recipe-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #F8FAFC;
    margin-bottom: 0.5rem;
}

/* Custom Tag Badges */
.badge-container {
    margin-top: 0.5rem;
    margin-bottom: 1rem;
}

.tag-badge {
    display: inline-block;
    background: rgba(16, 185, 129, 0.12);
    color: #34D399;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.25rem 0.6rem;
    border-radius: 9999px;
    margin-right: 0.4rem;
    margin-bottom: 0.4rem;
    border: 1px solid rgba(16, 185, 129, 0.2);
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.tag-badge-spicy {
    background: rgba(239, 68, 68, 0.12);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.2);
}

.tag-badge-protein {
    background: rgba(59, 130, 246, 0.12);
    color: #60A5FA;
    border: 1px solid rgba(59, 130, 246, 0.2);
}

.tag-badge-quick {
    background: rgba(245, 158, 11, 0.12);
    color: #FBBF24;
    border: 1px solid rgba(245, 158, 11, 0.2);
}

/* Nutrient display horizontal bars */
.nutrient-container {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 0.8rem;
    margin-top: 1rem;
    margin-bottom: 1rem;
}

.nutrient-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    color: #94A3B8;
    margin-bottom: 0.3rem;
}

.nutrient-value {
    color: #F1F5F9;
    font-weight: 600;
}

/* Dynamic search suggest chips */
.chip-container {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.5rem;
    margin-bottom: 2rem;
}

.suggest-chip {
    background: rgba(30, 41, 59, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #94A3B8;
    border-radius: 9999px;
    padding: 0.4rem 1rem;
    font-size: 0.85rem;
    cursor: pointer;
    transition: all 0.2s ease;
}

.suggest-chip:hover {
    background: rgba(16, 185, 129, 0.1);
    border-color: #10B981;
    color: #34D399;
}

/* Sidebar Modifications */
section[data-testid="stSidebar"] {
    background-color: #060913 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.04);
}

.sidebar-title {
    font-size: 1.25rem;
    font-weight: 700;
    color: #10B981;
    margin-bottom: 1.5rem;
    text-align: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding-bottom: 0.8rem;
}

/* Streamlit override elements */
.stButton>button {
    background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 0.5rem 2rem !important;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2) !important;
    transition: all 0.2s ease !important;
}

.stButton>button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 16px rgba(16, 185, 129, 0.35) !important;
}

/* Custom info alerts */
.info-notice {
    background: rgba(59, 130, 246, 0.08);
    border-left: 4px solid #3B82F6;
    padding: 0.8rem 1rem;
    border-radius: 0 8px 8px 0;
    margin-top: 1rem;
    font-size: 0.85rem;
    color: #93C5FD;
}
</style>
"""
st.markdown(CUSTOM_STYLE, unsafe_allow_html=True)

# Helper function to render colorful badges based on tags
def get_tag_badge_html(tag: str) -> str:
    tag_lower = tag.lower()
    if tag_lower in ["spicy", "hot"]:
        return f'<span class="tag-badge tag-badge-spicy">🌶️ {tag}</span>'
    elif tag_lower in ["high-protein", "protein-rich", "protein"]:
        return f'<span class="tag-badge tag-badge-protein">💪 {tag}</span>'
    elif tag_lower in ["quick", "easy", "15-minute", "fast"]:
        return f'<span class="tag-badge tag-badge-quick">⚡ {tag}</span>'
    else:
        return f'<span class="tag-badge">🥗 {tag}</span>'

# Initialize Retriever and RAG Engine in Session State
@st.cache_resource(show_spinner="Initializing Culinary AI Database & Embedding Models...")
def get_rag_system():
    retriever = RecipeRetriever()
    rag_engine = RecipeRAG()
    return retriever, rag_engine

try:
    retriever, rag_engine = get_rag_system()
    db_loaded = True
except Exception as e:
    st.error(f"Error initializing system: {e}")
    db_loaded = False

# Sidebar Controls
with st.sidebar:
    st.markdown('<div class="sidebar-title">🍳 CulinaryAI Panel</div>', unsafe_allow_html=True)
    
    # API Key Configuration
    st.markdown("### 🔑 Gemini Configuration")
    gemini_key = st.text_input(
        "Enter Gemini API Key (Optional)",
        type="password",
        value=os.environ.get("GEMINI_API_KEY", ""),
        help="Paste your Google AI Studio API Key. Leave empty to use local offline fallback mode."
    )
    
    if gemini_key:
        st.success("Gemini API Key loaded successfully!")
    else:
        st.info("💡 Running in Offline Fallback Mode. No API key needed.")
        st.markdown(
            "[Get a Free API Key here](https://aistudio.google.com/)", 
            unsafe_allow_html=True
        )
        
    st.markdown("---")
    st.markdown("### 🥗 Dietary Preferences")
    
    # Multi-select for tags
    available_tags = ["Vegetarian", "Vegan", "Gluten-Free", "High-Protein", "Low-Carb", "Spicy", "Quick"]
    selected_tags = st.multiselect(
        "Require Specific Tags:",
        options=available_tags,
        help="Retrieved recipes must contain ALL of the selected tags."
    )
    
    # Select box for category
    category_options = ["All Cuisines", "Breakfast", "Lunch", "Dinner", "Dessert", "Drink", "Snack"]
    selected_category = st.selectbox(
        "Course Category:",
        options=category_options
    )
    
    # Slider for prep time
    max_prep = st.slider(
        "Maximum Prep Time (minutes):",
        min_value=5,
        max_value=60,
        value=60,
        step=5,
        format="%d min"
    )
    
    st.markdown("---")
    st.markdown("### 📊 Database Statistics")
    if db_loaded:
        st.metric("Total Indexed Recipes", retriever.collection.count())
        st.caption("ChromaDB persistent vector index is healthy.")
    else:
        st.metric("Total Indexed Recipes", 0)

# Main Application Layout
st.markdown('<div class="main-header">Recipe Recommendation RAG Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subheader">Powered by semantic vector search and Chef CulinaryAI</div>', unsafe_allow_html=True)

# Preset Query Suggestions (Clickable Chips)
# Since Streamlit buttons refresh the page, we store the selected query in session state
if "search_query" not in st.session_state:
    st.session_state.search_query = ""

presets = [
    "Spicy vegetarian dinner",
    "Healthy breakfast recipes",
    "Recipes using potatoes",
    "Protein-rich Indian food",
    "Quick 15-minute lunch ideas",
    "Guilt-free low carb desserts"
]

st.markdown("<p style='text-align: center; color: #64748B; font-weight: 500;'>Quick Search Suggestions:</p>", unsafe_allow_html=True)

# Display suggest chips in columns or dynamic layout
cols = st.columns(len(presets))
for i, preset in enumerate(presets):
    with cols[i]:
        if st.button(preset, key=f"preset_{i}", use_container_width=True):
            st.session_state.search_query = preset
            st.rerun()

# Search Form
with st.container():
    col1, col2 = st.columns([5, 1])
    with col1:
        query_input = st.text_input(
            "Search Input",
            value=st.session_state.search_query,
            placeholder="What ingredients do you have, or what are you craving? (e.g., Creamy paneer dish, sweet berry shake...)",
            label_visibility="collapsed",
            key="main_query_input"
        )
    with col2:
        search_triggered = st.button("Search 🔍", use_container_width=True)

# Main execution panel
if (search_triggered or query_input) and db_loaded:
    search_str = query_input or st.session_state.search_query
    
    if not search_str:
        st.warning("Please enter a search query or click one of the quick suggestions above.")
    else:
        with st.spinner("Chef CulinaryAI is scanning the cookbooks and planning your menu..."):
            # Prepare query parameters
            # Map selected category
            cat_filter = None if selected_category == "All Cuisines" else selected_category
            
            # Map prep time (60 means unlimited/no filter)
            time_filter = None if max_prep == 60 else max_prep
            
            # Map lowercase tags
            tag_filter = [t.lower() for t in selected_tags] if selected_tags else None
            
            # 1. Retrieve recipes
            retrieved = retriever.search(
                query=search_str,
                top_k=3,
                category=cat_filter,
                max_prep_time=time_filter,
                tags=tag_filter
            )
            
            # 2. Run RAG Pipeline
            rag_output = rag_engine.generate_recommendation(
                query=search_str,
                retrieved_recipes=retrieved,
                api_key=gemini_key
            )
            
        # Display results
        st.markdown("### 🧑‍🍳 Recommendation from Chef CulinaryAI")
        
        # Speach Bubble container
        with st.container():
            st.markdown(
                f"""
                <div class="chef-bubble-container">
                    <div class="chef-avatar-section">
                        <span style="font-size: 2rem;">👨‍🍳</span>
                        <div class="chef-name">Chef CulinaryAI</div>
                        <span style="margin-left: auto; background: rgba(255,255,255,0.08); padding: 0.2rem 0.6rem; border-radius: 6px; font-size: 0.75rem; color: #94A3B8; text-transform: uppercase;">
                            {rag_output['mode']} mode
                        </span>
                    </div>
                    <div>
                """,
                unsafe_allow_html=True
            )
            # Render Markdown generated by LLM/synthesizer
            st.markdown(rag_output["answer"])
            
            st.markdown("</div></div>", unsafe_allow_html=True)
            
        # Display full detail of source recipes
        if retrieved:
            st.markdown("### 📖 Full Recipe Cards")
            
            # Display recipes in standard columns
            cols = st.columns(len(retrieved))
            
            for idx, recipe in enumerate(retrieved):
                with cols[idx]:
                    # Build tag badges HTML
                    badges_html = "".join([get_tag_badge_html(tag) for tag in recipe["tags"]])
                    
                    st.markdown(
                        f"""
                        <div class="recipe-card">
                            <div class="recipe-title">🍽️ {recipe['title']}</div>
                            <div style="font-size: 0.85rem; color: #10B981; font-weight:600; margin-bottom: 0.25rem;">
                                {recipe['category']} Course
                            </div>
                            <div class="badge-container">{badges_html}</div>
                            <p style="font-size: 0.85rem; margin-bottom:0.4rem; color: #CBD5E1;">
                                ⏱️ <b>Prep:</b> {recipe['prep_time_mins']}m | ⏱️ <b>Cook:</b> {recipe['cook_time_mins']}m | 👥 <b>Servings:</b> {recipe['servings']}
                            </p>
                            <div class="nutrient-container">
                                <div class="nutrient-row">
                                    <span>Calories</span>
                                    <span class="nutrient-value">{recipe['nutrition']['calories']} kcal</span>
                                </div>
                                <div class="nutrient-row">
                                    <span>Protein</span>
                                    <span class="nutrient-value">{recipe['nutrition']['protein']}g</span>
                                </div>
                                <div class="nutrient-row">
                                    <span>Carbohydrates</span>
                                    <span class="nutrient-value">{recipe['nutrition']['carbs']}g</span>
                                </div>
                                <div class="nutrient-row">
                                    <span>Fat</span>
                                    <span class="nutrient-value">{recipe['nutrition']['fat']}g</span>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # Collapsible details (Ingredients & Instructions)
                    with st.expander(f"View Ingredients & Method for {recipe['title']}"):
                        st.markdown("##### 🛒 Ingredients")
                        for ing in recipe["ingredients"]:
                            st.markdown(f"- {ing}")
                            
                        st.markdown("##### 👩‍🍳 Cooking Instructions")
                        for step_idx, step in enumerate(recipe["instructions"], 1):
                            st.markdown(f"{step_idx}. {step}")
        else:
            st.info("No matching recipes were found in the database. Please try adjusting your filters in the sidebar!")
else:
    # Warm Welcome / Initial Screen
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown(
            """
            ### Welcome to your RAG Recipe Assistant! 🍳
            
            This application uses a state-of-the-art **Retrieval-Augmented Generation (RAG)** approach to browse a local cookbook of **96 curated recipes** and synthesize custom suggestions just for you.
            
            **How it works:**
            1. **Semantic Search**: Your query is transformed into a vector embedding using `all-MiniLM-L6-v2` and compared against recipe embeddings inside a local **ChromaDB** vector database.
            2. **Perfect Matching**: The system retrieves the top matching recipes that meet your dietary constraints.
            3. **Generative Response**: The context is fed to **Gemini 2.5 Flash** (or synthesized via our **offline chef engine**) to compose chef recommendations, customizable cooking tips, and flavor notes.
            
            👈 *Try selecting tags, cuisines, or entering a custom query in the search bar above to begin!*
            """
        )
    with col2:
        st.markdown("### 🧑‍🍳 Featured Specialties from Chef CulinaryAI")
        
        # Display 3 recommended presets initially as mock specialties
        specialties = [
            {
                "title": "Sheet-Pan Garlic Herb Salmon & Asparagus",
                "desc": "Perfect high-protein, low-carb sheet pan dinner. Sizzling garlic butter glaze with tender asparagus spears.",
                "tags": ["healthy", "high-protein", "low-carb"]
            },
            {
                "title": "Gourmet Fluffy Scrambled Eggs",
                "desc": "Gently swept with cream and fresh chives, creating exceptionally soft folds. Perfect 5-minute breakfast.",
                "tags": ["breakfast", "quick", "high-protein"]
            },
            {
                "title": "Creamy Mango Lassi",
                "desc": "Traditional sweet Indian mango lassi. Thinned with organic yogurt and yogurt milk, dusted with cardamom.",
                "tags": ["indian", "sweet", "quick"]
            }
        ]
        
        for spec in specialties:
            tag_badges = " ".join([f'<span class="tag-badge">{t}</span>' for t in spec["tags"]])
            st.markdown(
                f"""
                <div style="background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05); padding: 1rem; border-radius: 12px; margin-bottom: 0.8rem;">
                    <div style="font-weight:600; font-size:1.05rem; color:#F8FAFC;">{spec['title']}</div>
                    <div style="font-size:0.85rem; color:#94A3B8; margin-top: 0.2rem; margin-bottom: 0.6rem;">{spec['desc']}</div>
                    <div>{tag_badges}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
