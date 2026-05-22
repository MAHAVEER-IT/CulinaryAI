import os
import json
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.utils import embedding_functions

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "recipes.json")
DB_PATH = os.path.join(BASE_DIR, "embeddings", "chroma_db")

class RecipeRetriever:
    def __init__(self):
        """
        Initializes the Recipe Retriever. Loads the recipes dataset and sets up ChromaDB.
        """
        self.recipes_dict: Dict[str, Dict[str, Any]] = {}
        self.collection = None
        
        # Load dataset first
        self.load_recipes()
        
        # Set up ChromaDB
        self.init_db()

    def load_recipes(self):
        """
        Loads the recipe JSON dataset into a memory dictionary for quick lookup by ID.
        """
        if not os.path.exists(DATA_PATH):
            raise FileNotFoundError(f"Recipes dataset not found at: {DATA_PATH}. Please run the generator script first.")
            
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            recipes_list = json.load(f)
            
        self.recipes_dict = {recipe["id"]: recipe for recipe in recipes_list}
        print(f"Successfully loaded {len(self.recipes_dict)} recipes in memory.")

    def init_db(self):
        """
        Initializes the persistent ChromaDB collection and indexes recipes if the collection is empty.
        """
        # Ensure database directory exists
        os.makedirs(DB_PATH, exist_ok=True)
        
        # Setup persistent Chroma client
        self.chroma_client = chromadb.PersistentClient(path=DB_PATH)
        
        # Initialize the embedding function using sentence-transformers
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Get or create the recipe collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="recipes",
            embedding_function=self.embedding_function,
            metadata={"description": "Recipe Recommendation Semantic Search Collection"}
        )
        
        # Check if the database has already been populated and matches the current dataset size
        existing_count = self.collection.count()
        dataset_count = len(self.recipes_dict)
        
        if existing_count == 0:
            print("ChromaDB recipe collection is empty. Starting indexing process...")
            self.index_all_recipes()
        elif existing_count != dataset_count:
            print(f"ChromaDB count ({existing_count}) differs from dataset count ({dataset_count}). Auto-syncing collection...")
            try:
                # Retrieve all existing IDs and delete them to reset the collection cleanly
                all_data = self.collection.get()
                if all_data and all_data["ids"]:
                    self.collection.delete(ids=all_data["ids"])
                self.index_all_recipes()
            except Exception as e:
                print(f"Error during database auto-sync: {e}. Re-creating collection...")
                self.chroma_client.delete_collection("recipes")
                self.collection = self.chroma_client.create_collection(
                    name="recipes",
                    embedding_function=self.embedding_function
                )
                self.index_all_recipes()
        else:
            print(f"ChromaDB recipe collection is fully in sync with {existing_count} recipes.")

    def index_all_recipes(self):
        """
        Indexes all recipes in the loaded dictionary by generating text chunks and storing them in ChromaDB.
        """
        documents: List[str] = []
        metadatas: List[Dict[str, Any]] = []
        ids: List[str] = []
        
        for recipe_id, recipe in self.recipes_dict.items():
            # Build semantic text chunk for embedding
            ingredients_str = ", ".join(recipe["ingredients"])
            instructions_str = " ".join(recipe["instructions"])
            tags_str = ", ".join(recipe["tags"])
            
            # Construct a comprehensive text representation for maximum semantic relevance
            text_chunk = (
                f"Title: {recipe['title']}. "
                f"Category: {recipe['category']}. "
                f"Dietary Tags: {tags_str}. "
                f"Ingredients required: {ingredients_str}. "
                f"Cooking Instructions: {instructions_str}"
            )
            
            documents.append(text_chunk)
            ids.append(recipe_id)
            
            # Prepare metadata for filtering (Note: ChromaDB supports string, int, float, bool in metadata)
            metadata = {
                "id": recipe_id,
                "title": recipe["title"],
                "category": recipe["category"],
                "prep_time_mins": recipe["prep_time_mins"],
                "cook_time_mins": recipe["cook_time_mins"],
                "calories": recipe["nutrition"]["calories"],
                "protein": recipe["nutrition"]["protein"],
                "carbs": recipe["nutrition"]["carbs"],
                "fat": recipe["nutrition"]["fat"],
                # Store tags as a comma-separated string for potential filter processing
                "tags_comma": tags_str
            }
            metadatas.append(metadata)
            
        # Add in batches to ChromaDB (Chroma handles batching under the hood, but clean single call works for our size)
        batch_size = 50
        for i in range(0, len(ids), batch_size):
            end_idx = min(i + batch_size, len(ids))
            self.collection.add(
                documents=documents[i:end_idx],
                metadatas=metadatas[i:end_idx],
                ids=ids[i:end_idx]
            )
            
        print(f"Successfully indexed {self.collection.count()} recipes in ChromaDB.")

    def search(
        self, 
        query: str, 
        top_k: int = 3, 
        category: Optional[str] = None, 
        max_prep_time: Optional[int] = None, 
        tags: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Performs semantic similarity search on the recipes collection.
        
        Args:
            query: The search query (e.g. "spicy vegetarian dinner")
            top_k: Number of recipes to return
            category: Optional category filter (e.g. "Breakfast", "Lunch", "Dinner")
            max_prep_time: Optional maximum prep time in minutes
            tags: Optional list of tags to require (all of them must match)
            
        Returns:
            List of matching recipe dicts (with full details from recipes.json)
        """
        # Construct filter criteria for ChromaDB if provided
        where_clauses = {}
        
        if category:
            where_clauses["category"] = category
            
        if max_prep_time is not None:
            where_clauses["prep_time_mins"] = {"$lte": max_prep_time}
            
        # Compile filters
        where_filter = None
        if len(where_clauses) == 1:
            where_filter = where_clauses
        elif len(where_clauses) > 1:
            where_filter = {"$and": [{k: v} for k, v in where_clauses.items()]}
            
        # Perform query
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k * 2,  # Query double to handle tag filtering programmatically if needed
            where=where_filter
        )
        
        # Format results
        matching_recipes = []
        
        if not results or not results["ids"] or len(results["ids"][0]) == 0:
            return []
            
        retrieved_ids = results["ids"][0]
        distances = results["distances"][0] if "distances" in results else [0.0] * len(retrieved_ids)
        
        for i, recipe_id in enumerate(retrieved_ids):
            recipe = self.recipes_dict.get(recipe_id)
            if not recipe:
                continue
                
            # Programmatic tag filtering if tags are requested
            # Since ChromaDB's where metadata filter doesn't support list inclusion checks cleanly out of the box,
            # we perform a robust filter on tags in memory.
            if tags:
                recipe_tags = [t.lower() for t in recipe["tags"]]
                if not all(t.lower() in recipe_tags for t in tags):
                    continue
                    
            # Attach the distance score for debug or sorting
            recipe_copy = recipe.copy()
            recipe_copy["search_score"] = float(distances[i])
            matching_recipes.append(recipe_copy)
            
            # Stop once we have reached the desired top_k
            if len(matching_recipes) == top_k:
                break
                
        # If we didn't get enough matching recipes because of strict tag filters, we fall back to returning
        # whatever met the criteria from our list.
        return matching_recipes[:top_k]

# Simple test runner when executed directly
if __name__ == "__main__":
    retriever = RecipeRetriever()
    print("\n--- Testing search for 'spicy paneer dinner' ---")
    results = retriever.search("spicy paneer dinner", top_k=2)
    for r in results:
        print(f"Found: {r['title']} | Category: {r['category']} | Score: {r['search_score']:.4f}")
        print(f"Tags: {r['tags']}\n")
