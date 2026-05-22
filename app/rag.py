import os
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import errors

# Base System Prompt for Chef CulinaryAI
CHEF_SYSTEM_PROMPT = (
    "You are 'Chef CulinaryAI', a warm, enthusiastic, and world-class professional chef and cooking advisor.\n"
    "Your goal is to recommend the best recipes based on the user's query, dietary needs, and the context provided.\n\n"
    "Guidelines:\n"
    "1. Be encouraging, warm, and highly conversational, like a passionate culinary mentor.\n"
    "2. Explain briefly WHY you selected these specific recipes for the user's query.\n"
    "3. Summarize each recipe beautifully, highlighting key ingredients, prep/cook time, and calorie/protein info.\n"
    "4. Provide a creative chef's tip or customization for each recipe (e.g., ingredient swaps for vegans, spice adjustments, side pairings).\n"
    "5. Use beautiful Markdown formatting with bold text, clean lists, and clear headers to structure your response.\n"
    "6. Do NOT make up recipes. Only recommend recipes that are present in the provided context. If no recipes match, kindly explain why and guide them to adjust their search.\n"
)

class RecipeRAG:
    def __init__(self):
        """
        Initializes the RAG assistant.
        """
        pass

    def generate_recommendation(
        self, 
        query: str, 
        retrieved_recipes: List[Dict[str, Any]], 
        api_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generates recipe recommendations using retrieved recipes as context.
        Uses Gemini if an API key is supplied; otherwise, falls back to a high-quality local template synthesizer.
        
        Args:
            query: The user's original query
            retrieved_recipes: List of recipe dicts retrieved from ChromaDB
            api_key: Optional Gemini API Key
            
        Returns:
            Dict containing:
                "answer": The generated markdown response
                "mode": "online" (Gemini) or "offline" (local fallback)
        """
        if not retrieved_recipes:
            no_match_msg = (
                "### 🍳 Greetings from Chef CulinaryAI!\n\n"
                "I searched my cookbook, but I couldn't find any recipes matching your exact request.\n\n"
                "💡 **Chef's Suggestion:** Try broadening your search or using simple ingredient terms "
                "(e.g., 'paneer', 'pasta', 'healthy', 'spicy dinner'). I'm ready to find the perfect dish for you!"
            )
            return {"answer": no_match_msg, "mode": "no_results"}
            
        # Determine if we can use Gemini Online Mode
        # Check environment variable if api_key not passed explicitly
        effective_key = api_key or os.environ.get("GEMINI_API_KEY")
        
        if effective_key:
            try:
                return self._generate_with_gemini(query, retrieved_recipes, effective_key)
            except Exception as e:
                print(f"Failed to generate using Gemini API: {e}. Falling back to offline synthesis.")
                # If API fails, fall back to offline rather than crashing
                return self._generate_offline(query, retrieved_recipes, error_msg=str(e))
        else:
            return self._generate_offline(query, retrieved_recipes)

    def _generate_with_gemini(self, query: str, recipes: List[Dict[str, Any]], api_key: str) -> Dict[str, Any]:
        """
        Calls the Gemini API to generate the RAG recommendation.
        """
        # Formulate context block
        context_parts = []
        for i, r in enumerate(recipes):
            recipe_ctx = (
                f"--- RECIPE {i+1} ---\n"
                f"ID: {r['id']}\n"
                f"Title: {r['title']}\n"
                f"Category: {r['category']}\n"
                f"Tags: {', '.join(r['tags'])}\n"
                f"Prep Time: {r['prep_time_mins']} mins | Cook Time: {r['cook_time_mins']} mins | Servings: {r['servings']}\n"
                f"Nutrition: {r['nutrition']['calories']} kcal, {r['nutrition']['protein']}g protein, {r['nutrition']['carbs']}g carbs, {r['nutrition']['fat']}g fat\n"
                f"Ingredients:\n- " + "\n- ".join(r['ingredients']) + "\n"
                f"Instructions:\n1. " + "\n2. ".join(r['instructions']) + "\n"
            )
            context_parts.append(recipe_ctx)
            
        context_str = "\n".join(context_parts)
        
        prompt = (
            f"User Query: \"{query}\"\n\n"
            f"Retrieved Recipe Context:\n"
            f"{context_str}\n\n"
            f"Based on the query and context above, write a warm, expert recipe recommendation "
            f"following the chef's guidelines."
        )
        
        # Initialize Gemini Client
        client = genai.Client(api_key=api_key)
        
        # Call Gemini model
        # Using gemini-2.5-flash as the fast, powerful default
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "system_instruction": CHEF_SYSTEM_PROMPT,
                "temperature": 0.7,
            }
        )
        
        return {
            "answer": response.text,
            "mode": "online"
        }

    def _generate_offline(self, query: str, recipes: List[Dict[str, Any]], error_msg: Optional[str] = None) -> Dict[str, Any]:
        """
        Generates a premium structured culinary response offline using a rules-based context compiler.
        This provides a flawless experience without requiring an active API key or internet.
        """
        intro = (
            f"### 🍳 Welcome to Chef CulinaryAI's Kitchen! (Local Mode)\n\n"
            f"I have hand-selected **{len(recipes)} delicious recipe{'s' if len(recipes) > 1 else ''}** from our cookbook that perfectly match your query: *\"{query}\"*. "
            f"Here is your personalized culinary guide!\n\n"
        )
        
        body_parts = []
        for i, r in enumerate(recipes):
            tags_badges = " ".join([f"`#{t}`" for t in r['tags']])
            
            recipe_section = (
                f"#### {i+1}. 🍽️ {r['title']}\n"
                f"{tags_badges} | ⏱️ **Prep:** {r['prep_time_mins']}m | ⏱️ **Cook:** {r['cook_time_mins']}m | 👥 **Servings:** {r['servings']}\n\n"
                f"⚡ **Nutrition (per serving):** {r['nutrition']['calories']} kcal | 💪 **Protein:** {r['nutrition']['protein']}g | 🍞 **Carbs:** {r['nutrition']['carbs']}g | 🥑 **Fat:** {r['nutrition']['fat']}g\n\n"
                f"🛒 **Key Ingredients:**\n"
            )
            
            # List first 4 major ingredients to keep it concise and readable
            for ing in r['ingredients'][:5]:
                recipe_section += f"- {ing}\n"
            if len(r['ingredients']) > 5:
                recipe_section += f"- *and {len(r['ingredients']) - 5} more ingredients...*\n"
                
            recipe_section += (
                f"\n👩‍🍳 **Chef's Quick Tip:** "
            )
            
            # Custom synthesized tips based on tags
            if "spicy" in r['tags']:
                recipe_section += "Pair this fiery dish with a cool cucumber raita or avocado salad to balance the spices! 🌶️\n"
            elif "vegetarian" in r['tags'] and "vegan" not in r['tags']:
                recipe_section += "You can easily make this vegan-friendly by substituting dairy ingredients with organic coconut milk or extra virgin olive oil. 🌿\n"
            elif "high-protein" in r['tags']:
                recipe_section += "Perfect post-workout fuel! To increase the protein content even further, toss in toasted pumpkin seeds or hemp hearts. 💪\n"
            elif "quick" in r['tags']:
                recipe_section += "An absolute lifesaver for busy weeknights. Prep the ingredients in advance to get this on the table even faster! ⏱️\n"
            elif "sweet" in r['tags'] or "dessert" in r['tags']:
                recipe_section += "For a healthier twist, you can reduce the added sugar by 20% and let the natural sweetness of fresh berries shine! 🍓\n"
            else:
                recipe_section += "Serve this hot alongside roasted seasonal vegetables or garlic flatbread for a complete, comforting meal! 🥖\n"
                
            recipe_section += "\n---\n"
            body_parts.append(recipe_section)
            
        outro = (
            "💡 **Chef's Note:** You can view the full ingredients and step-by-step instructions for any of these "
            "recipes by clicking the **'View Full Recipe'** buttons below!\n\n"
        )
        
        if error_msg:
            outro += (
                "⚠️ *Notice: Attempted to connect to Gemini API but encountered an error (using fallback generator). "
                "Please verify your API key and connection.*"
            )
        else:
            outro += (
                "✨ **Unlock Full AI Power:** Want customized meal plans, ingredient substitutions, and chatty chef commentary? "
                "Simply enter your **Gemini API Key** in the sidebar to switch to **API Generation Mode**!"
            )
            
        full_answer = intro + "\n".join(body_parts) + outro
        
        return {
            "answer": full_answer,
            "mode": "offline"
        }
