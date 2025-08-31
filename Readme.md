# 🛍️ Cruelty-Free Shopping Assistant

An AI-powered shopping assistant that helps users find vegan alternatives to products that use animal materials. Built with RAG (Retrieval-Augmented Generation) using Google Gemini API and Cohere embeddings.

## ✨ What it does

- **Smart Product Search**: Find vegan alternatives using natural language queries
- **Comprehensive Database**: Access to 350+ luxury products with cruelty-free alternatives
- **Interactive Chat**: Natural conversation interface for shopping assistance
- **Product Filtering**: Filter by category, price, and material type

## 🚀 Quick Setup

### 1. Environment Setup

Create a `.env` file in the backend directory:

```bash
cd backend
# Create .env file with your API keys
GEMINI_API_KEY=your_gemini_api_key_here
COHERE_API_KEY=your_cohere_api_key_here
```

**Get your API keys:**

- **Gemini API**: [Google AI Studio](https://makersuite.google.com/app/apikey)
- **Cohere API**: [Cohere Console](https://console.cohere.com/)

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

The backend will start on `http://localhost:8000`

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend will start on `http://localhost:3000`

## 🎯 Usage

1. Open the website in your browser
2. Click the chat button to start a conversation
3. Ask questions like:
   - "What are vegan alternatives to leather handbags?"
   - "Tell me about products that use ostrich leather"
   - "Show me vegan alternatives under $200"

## 🏗️ Architecture

- **Frontend**: Next.js with React
- **Backend**: FastAPI with Python
- **AI**: Google Gemini for responses, Cohere for embeddings
- **Database**: FAISS vector index for semantic search
