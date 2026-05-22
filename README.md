# Recipe Recommendation RAG Assistant

A beginner-friendly yet highly polished **Retrieval-Augmented Generation (RAG)** application that recommends recipes based on natural language user queries. 

The system leverages **semantic similarity search** using a local `all-MiniLM-L6-v2` embedding model and a **ChromaDB** vector database to retrieve relevant recipes from a custom dataset of **96 diverse culinary recipes**, and generates rich, professional culinary recommendations via **Gemini 2.5 Flash** (or a smart **offline/local fallback engine** if no API key is provided).

---

## 🌟 Key Features

* **Semantic Search**: Understands conceptual intents like *"spicy vegetarian dinner"*, *"healthy high-protein breakfast"*, or *"quick recipes with potatoes"*.
* **Chef-Themed RAG Generation**: Delivers recommendations in a warm, expert persona (*Chef CulinaryAI*) using a sophisticated custom system prompt.
* **Smart Offline Fallback**: Works completely offline out-of-the-box! If no Gemini API key is supplied, a built-in rules-based synthesis engine drafts a premium, structured culinary response.
* **Premium Glassmorphic Streamlit UI**: Offers a gorgeous dark slate design with customized typography (Outfit font), tag badges, animated hover cards, clickable preset chips, and collapsible preparation drawers.
* **Robust FastAPI REST Backend**: Fully compliant backend service exposing REST endpoints for programmatic recipe list, search, and RAG execution.
* **Comprehensive Metadata Filtering**: Allows filtering by cuisine course (breakfast, lunch, dinner, dessert, drink, snack), maximum preparation time, and strict dietary tag matching (Vegetarian, Vegan, Gluten-Free, High-Protein, Low-Carb).

---

## 📁 Folder Structure

```text
RECIPE/
│
├── data/
│   ├── generate_recipes.py  # Generates 96-recipe JSON database
│   └── recipes.json         # Raw custom recipe dataset
│
├── embeddings/
│   └── chroma_db/           # Persistent ChromaDB vector storage (ignored in git)
│
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI REST backend service
│   ├── retriever.py         # Vector indexing & ChromaDB semantic search
│   ├── rag.py               # Gemini integration & local fallback synthesizer
│   └── ui.py                # Premium Streamlit web user interface
│
├── verify_rag.py            # Automated integration test suite
├── requirements.txt         # Dependencies list
└── README.md                # Documentation (this file)
```

---

## 🛠️ Technology Stack

1. **Python 3.12**
2. **FastAPI & Uvicorn** (REST API Backend)
3. **Streamlit** (Glassmorphic Web Frontend)
4. **ChromaDB** (Vector Database)
5. **Sentence-Transformers (`all-MiniLM-L6-v2`)** (Local semantic embeddings)
6. **Google GenAI SDK** (Gemini LLM interface)
7. **Pandas** (Data structure utilities)

---

## 🚀 Getting Started

### 1. Installation
Install all backend and frontend dependencies:
```bash
pip install -r requirements.txt
```
*(Alternatively, run `pip install sentence-transformers chromadb streamlit fastapi uvicorn python-dotenv google-genai`)*

### 2. Generate Recipe Dataset
Our custom dataset contains 96 high-quality, realistic international recipes. Generate the dataset using:
```bash
python data/generate_recipes.py
```
This will create `data/recipes.json`.

### 3. Run Automated Verification Tests
Validate database loading, vector indexing, semantic search, and offline RAG generation by running:
```bash
python verify_rag.py
```
*Note: On the very first run, `sentence-transformers` will download the tiny 90MB `all-MiniLM-L6-v2` model weights, which are then cached locally.*

---

## 🏃 Running the Application

You can run the frontend Web App alone (runs the retriever and RAG in-process for a single-command setup), or run it alongside the FastAPI backend.

### Option A: Run Streamlit Web App (Recommended, Single Command)
Launch the Streamlit web application:
```bash
streamlit run app/ui.py
```
This starts the web server locally, usually opening a browser tab at `http://localhost:8501`. 
* **API Key Option**: Enter your `GEMINI_API_KEY` in the sidebar to activate the live LLM, or leave it blank to experience the beautiful offline synthesis engine.

### Option B: Run FastAPI Backend + Streamlit
To run the full production-ready decoupled architecture:

1. **Start the FastAPI Backend Server**:
   ```bash
   python app/main.py
   ```
   This will start the Uvicorn ASGI server at `http://127.0.0.1:8000`. You can inspect the interactive swagger documentation at `http://127.0.0.1:8000/docs`.

2. **Launch Streamlit** (as above):
   ```bash
   streamlit run app/ui.py
   ```

---

## 📚 RAG Pipeline Details

1. **ChromaDB Initialization**: On first load, the recipe dataset is converted to comprehensive text documents representing titles, categories, ingredients, and instructions.
2. **Vector Indexing**: The `all-MiniLM-L6-v2` model converts each recipe document into a 384-dimensional dense vector stored in a persistent SQLite-backed Chroma database.
3. **User Query Input**: The user enters a natural craving or list of available ingredients.
4. **Vector Retrieval**: The system generates a vector embedding for the query and retrieves the top `k` most semantically similar recipes, respecting category, time, and tag constraints.
5. **Context Aggregation**: The retrieved recipe details are formatted into a clean text block.
6. **Prompt Assembly**: A prompt containing the context, the user query, and instructions for "Chef CulinaryAI" is compiled.
7. **Gemini Execution**: The prompt is processed by the Gemini model, returning a beautiful, warm conversational response with cooking tips, substitutions, and pairings. If offline, our local rule-based synthesizer organizes the data beautifully in seconds.

---

## ✨ Future Enhancements

* **Nutrition Filtering**: Sliders to filter recipes based on exact Calorie, Protein, or Carb thresholds.
* **Meal Planning**: A tab to generate full weekly menus and sync them with active nutrition constraints.
* **Grocery List Generation**: Click a button to compile a consolidated shopping list for all recommended recipes.
* **OCR/Image Input**: Upload a photo of your fridge ingredients to automatically fill the search bar.
