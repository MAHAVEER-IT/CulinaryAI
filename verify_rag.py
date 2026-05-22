import sys
import os

# Add project root to python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.retriever import RecipeRetriever
from app.rag import RecipeRAG

def run_tests():
    print("==================================================")
    print("   Starting Recipe Recommendation RAG Test Suite  ")
    print("==================================================")
    
    # 1. Initialize Retriever
    print("\n[Step 1] Initializing RecipeRetriever & Loading ChromaDB...")
    try:
        retriever = RecipeRetriever()
        print("[OK] RecipeRetriever initialized successfully!")
    except Exception as e:
        print(f"[ERROR] Failed to initialize retriever: {e}")
        return

    # 2. Test Semantic Searches
    test_queries = [
        "spicy vegetarian dinner",
        "healthy breakfast recipes",
        "recipes using potatoes",
        "protein-rich Indian food"
    ]
    
    print("\n[Step 2] Running Semantic Search Tests...")
    for idx, query in enumerate(test_queries, 1):
        print(f"\n[QUERY] {idx}: '{query}'")
        try:
            results = retriever.search(query, top_k=2)
            if not results:
                print("  [WARNING] No recipes retrieved.")
            for r in results:
                print(f"  - Title: {r['title']} | Category: {r['category']} | Score: {r['search_score']:.4f}")
                print(f"    Tags: {r['tags']}")
                print(f"    Calories: {r['nutrition']['calories']} kcal | Protein: {r['nutrition']['protein']}g")
        except Exception as e:
            print(f"  [ERROR] Search failed for query '{query}': {e}")

    # 3. Test RAG Synthesis (Offline Mode)
    print("\n[Step 3] Running RAG Fallback (Offline Mode) Test...")
    try:
        rag = RecipeRAG()
        query = "quick healthy high-protein lunch"
        print(f"[QUERY] RAG Query: '{query}'")
        
        # Retrieve context
        retrieved_context = retriever.search(query, top_k=3)
        print(f"[OK] Retrieved {len(retrieved_context)} recipes for context.")
        
        # Generate offline RAG recommendation
        rag_output = rag.generate_recommendation(
            query=query,
            retrieved_recipes=retrieved_context,
            api_key=None  # Explicitly trigger offline fallback
        )
        
        print(f"[OK] Generated RAG Response successfully! (Length: {len(rag_output['answer'])} characters)")
        print(f"[OK] RAG Generation Mode: {rag_output['mode'].upper()}")
        print("\n[OK] All automated verification steps completed successfully!")
    except Exception as e:
        print(f"[ERROR] RAG Synthesis test failed: {e}")

if __name__ == "__main__":
    run_tests()
