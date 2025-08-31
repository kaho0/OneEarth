import numpy as np
from embedder import get_embedding
import faiss
import pickle
import google.generativeai as genai
from typing import List, Dict, Any, Optional

def setup_gemini(api_key: str):
    """Configure Gemini API with the provided key"""
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.0-flash-exp")

def load_index_and_metadata(index_path: str = "faiss_animal_products.index", 
                           metadata_path: str = "metadata.pkl"):
    """Load previously saved FAISS index and metadata"""
    index = faiss.read_index(index_path)
    with open(metadata_path, "rb") as f:
        chunks = pickle.load(f)
    return index, chunks

def retrieve_chunks(query: str, index: faiss.Index, chunks: List[Dict], top_k: int = 5):
    """Retrieve relevant chunks for a query"""
    try:
        query_embedding = get_embedding(query)
        vec = np.array([query_embedding]).astype("float32")
        D, I = index.search(vec, top_k)
        return [chunks[i] for i in I[0]]
    except Exception as e:
        return []

def answer_with_rag(query: str, index: faiss.Index, chunks: List[Dict], gemini):
    """Answer a query using RAG"""
    try:
        top_chunks = retrieve_chunks(query, index, chunks)
        if not top_chunks:
            return "I couldn't find relevant information to answer your question. Please try rephrasing or ask about specific products or materials."
        
        context = "\n".join([c['text'] for c in top_chunks])

        prompt = f"""
You are a cruelty-free shopping assistant.

You have detailed product data, including animal material usage, cruelty notes, prices, and vegan alternatives.

Your job is to answer based on the user's intent — not with a fixed format.
Adapt your answer intelligently:
- If they ask about a brand/product (e.g. Gucci bag), explain relevant details (price, materials, cruelty note) and mention vegan alternatives if appropriate.
- If they ask for comparisons, provide side-by-side reasoning.
- If they ask for recommendations, suggest products that fit their needs (category, price, etc).
- If they ask why to choose vegan, highlight sustainability, ethics, and style — without repeating the same lines every time.
- Never describe animals dying graphically; keep it professional.

Product Data:
{context}

User query: {query}

Answer conversationally, in a way that feels natural and tailored to the query:
"""

        response = gemini.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"I encountered an error while processing your request: {str(e)}"

class CrueltyFreeChatbot:
    """Cruelty-free shopping assistant using RAG with Gemini API"""
    
    def __init__(self, gemini_api_key: str):
        self.gemini_api_key = gemini_api_key
        self.index = None
        self.chunks = []
        self.gemini = None
        self._setup()
    
    def _setup(self):
        """Setup components"""
        try:
            # Setup Gemini
            self.gemini = setup_gemini(self.gemini_api_key)
            
            # Load existing index
            self.index, self.chunks = load_index_and_metadata()
            
        except Exception as e:
            raise
    
    def answer_query(self, query: str) -> str:
        """Answer a user query using RAG"""
        return answer_with_rag(query, self.index, self.chunks, self.gemini)
    
    def get_product_suggestions(self, category: Optional[str] = None, max_price: Optional[float] = None) -> List[Dict[str, Any]]:
        """Get product suggestions based on filters"""
        try:
            suggestions = []
            for chunk in self.chunks:
                metadata = chunk['metadata']
                
                # Apply filters
                if category and metadata['Category'] != category:
                    continue
                    
                if max_price:
                    try:
                        price = float(str(metadata['Price']).replace('$', '').replace(',', ''))
                        if price > max_price:
                            continue
                    except (ValueError, TypeError):
                        continue
                
                suggestions.append({
                    'product_name': metadata['Product Name'],
                    'category': metadata['Category'],
                    'animal_materials': metadata['Animal Materials Used'],
                    'cruelty_flag': metadata['Animal Cruelty Flag'],
                    'vegan_alternative': metadata['Vegan Alternative'],
                    'vegan_material': metadata['Material'],
                    'vegan_price': metadata['Price'],
                    'why_vegan': metadata['Why Choose Vegan']
                })
            
            return suggestions[:10]  # Limit to 10 suggestions
            
        except Exception as e:
            return []
    
    def get_status(self) -> Dict[str, Any]:
        """Get chatbot status and index information"""
        return {
            "index_loaded": self.index is not None,
            "chunks_count": len(self.chunks),
            "embed_model_ready": True,
            "gemini_ready": self.gemini is not None,
            "total_products": len(self.chunks) if self.chunks else 0
        } 