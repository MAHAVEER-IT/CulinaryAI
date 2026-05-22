import os
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import sys
import os

# Add project root directory to path to allow absolute imports
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from app.retriever import RecipeRetriever
from app.rag import RecipeRAG

# Initialize FastAPI App
app = FastAPI(
    title="Recipe Recommendation RAG API",
    description="A beginner-friendly FastAPI backend that performs semantic search and RAG recipe recommendations.",
    version="1.0.0"
)

# Enable CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for retriever and RAG
retriever = None
rag_engine = None

@app.on_event("startup")
def startup_event():
    """
    Load resources and initialize models on application startup.
    """
    global retriever, rag_engine
    print("Starting up Recipe Recommendation API...")
    retriever = RecipeRetriever()
    rag_engine = RecipeRAG()
    print("API startup completed successfully!")

# Pydantic Schemas for Requests
class SearchRequest(BaseModel):
    query: str = Field(..., example="spicy vegetarian dinner")
    top_k: int = Field(3, ge=1, le=10, description="Number of recipes to retrieve")
    category: Optional[str] = Field(None, example="Dinner", description="Filter by category (Breakfast, Lunch, Dinner, Dessert, Snack, Drink)")
    max_prep_time: Optional[int] = Field(None, ge=0, description="Maximum preparation time in minutes")
    tags: Optional[List[str]] = Field(None, example=["vegetarian", "spicy"], description="List of tags that must match")

class RecommendRequest(BaseModel):
    query: str = Field(..., example="protein-rich breakfast ideas")
    top_k: int = Field(3, ge=1, le=10, description="Number of recipes to retrieve for context")
    category: Optional[str] = Field(None, example="Breakfast")
    max_prep_time: Optional[int] = Field(None, ge=0)
    tags: Optional[List[str]] = Field(None, example=["high-protein"])
    api_key: Optional[str] = Field(None, description="Optional Gemini API Key (takes precedence over environment variable)")

# Endpoints
@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Recipe Recommendation RAG Assistant API!",
        "status": "healthy",
        "endpoints": {
            "recipes": "/api/recipes",
            "recipe_by_id": "/api/recipes/{recipe_id}",
            "search": "/api/search",
            "recommend": "/api/recommend"
        }
    }

@app.get("/api/recipes", response_model=List[Dict[str, Any]])
def get_recipes(category: Optional[str] = None):
    """
    Retrieves all recipes in the dataset, optionally filtered by category.
    """
    if retriever is None:
        raise HTTPException(status_code=503, detail="System is still initializing database.")
        
    recipes = list(retriever.recipes_dict.values())
    if category:
        recipes = [r for r in recipes if r["category"].lower() == category.lower()]
    return recipes

@app.get("/api/recipes/{recipe_id}", response_model=Dict[str, Any])
def get_recipe_by_id(recipe_id: str):
    """
    Retrieves a single recipe by its unique ID.
    """
    if retriever is None:
        raise HTTPException(status_code=503, detail="System is still initializing database.")
        
    recipe = retriever.recipes_dict.get(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail=f"Recipe with ID '{recipe_id}' not found.")
    return recipe

@app.post("/api/search", response_model=List[Dict[str, Any]])
def search_recipes(req: SearchRequest):
    """
    Performs semantic vector search against recipe embeddings and returns raw matching recipes.
    """
    if retriever is None:
        raise HTTPException(status_code=503, detail="System is still initializing database.")
        
    try:
        results = retriever.search(
            query=req.query,
            top_k=req.top_k,
            category=req.category,
            max_prep_time=req.max_prep_time,
            tags=req.tags
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.post("/api/recommend")
def recommend_recipes(req: RecommendRequest):
    """
    Performs the full RAG pipeline:
    1. Semantically retrieves top k recipes.
    2. Constructs a prompt with the retrieved recipes as context.
    3. Generates cooking suggestions via Gemini or falls back to local synthesis.
    """
    if retriever is None or rag_engine is None:
        raise HTTPException(status_code=503, detail="System is still initializing database.")
        
    try:
        # 1. Retrieve relevant recipes
        retrieved = retriever.search(
            query=req.query,
            top_k=req.top_k,
            category=req.category,
            max_prep_time=req.max_prep_time,
            tags=req.tags
        )
        
        # 2. Run RAG synthesizer
        rag_output = rag_engine.generate_recommendation(
            query=req.query,
            retrieved_recipes=retrieved,
            api_key=req.api_key
        )
        
        # 3. Compile output response
        return {
            "query": req.query,
            "answer": rag_output["answer"],
            "generation_mode": rag_output["mode"],
            "retrieved_recipes": retrieved
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recommendation pipeline failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
