---
title: King Arthur Baking Chatbot
emoji: 🍰
colorFrom: pink
colorTo: purple
sdk: streamlit
sdk_version: 1.28.0
app_file: app.py
pinned: false
license: mit
---

# 🍰 King Arthur Baking Product Chatbot

An intelligent AI chatbot that helps you discover and learn about King Arthur Baking's product catalog. Built with LangGraph, RAG, and GPT-4o.

## 🎯 What it does

This chatbot can:

- **Find products** by name, category, or description
- **Compare products** side-by-side
- **Recommend products** based on your needs
- **Answer questions** about ingredients, prices, and features
- **Show reasoning** behind its recommendations

## 🚀 Features

- **Advanced AI Agent**: LangGraph-based agent with multi-step reasoning
- **Semantic Search**: RAG (Retrieval Augmented Generation) for intelligent product retrieval
- **Interactive Chat**: User-friendly Streamlit interface
- **Product Sources**: See which products the agent used in its response
- **Graph Visualization**: View the agent's decision-making process

## 🛠️ Technology Stack

- **LLM**: OpenAI GPT-4o
- **Embeddings**: OpenAI text-embedding-3-small
- **AI Framework**: LangChain & LangGraph
- **Frontend**: Streamlit
- **Vector Store**: ChromaDB
- **Database**: SQLite

## 📖 How to Use

1. **Ask a question** in the chat box
2. **Get intelligent answers** with product recommendations
3. **View sources** to see which products were referenced
4. **Explore the agent graph** in the sidebar to understand the reasoning process

### Example Questions

- "What chocolate cake mixes do you have?"
- "Compare the chocolate cake mixes"
- "Recommend a gluten-free product for making cookies"
- "What's the difference between the bagel mix and pretzel mix?"
- "Which gingerbread mix is best for a beginner?"

## ⚙️ Setup

### For Local Development

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables (see `.env.example`)
4. Run: `streamlit run app.py`

### For Hugging Face Spaces

1. Fork this repository
2. Create a new Space on Hugging Face
3. Add your `OPENAI_API_KEY` as a secret in Space settings
4. The app will deploy automatically

## 🔐 Environment Variables

Required:

- `OPENAI_API_KEY`: Your OpenAI API key

Optional:

- `OPENAI_MODEL`: Model to use (default: gpt-4o)
- `OPENAI_EMBEDDING_MODEL`: Embedding model (default: text-embedding-3-small)

## 📝 License

MIT License

## 🙏 Acknowledgments

- King Arthur Baking Company for the product data
- LangChain and LangGraph teams
- OpenAI for the LLM and embeddings
