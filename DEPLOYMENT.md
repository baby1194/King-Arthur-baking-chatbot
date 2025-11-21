# Hugging Face Spaces Deployment Guide

This guide will help you deploy the King Arthur Baking Chatbot to Hugging Face Spaces.

## 📋 Prerequisites

1. **Hugging Face Account**: Sign up at [huggingface.co](https://huggingface.co)
2. **OpenAI API Key**: Get one from [platform.openai.com](https://platform.openai.com)
3. **Git**: For version control

## 🚀 Deployment Steps

### Step 1: Prepare Your Repository

1. **Ensure all files are committed**:
   ```bash
   git add .
   git commit -m "Prepare for Hugging Face deployment"
   ```

2. **Push to GitHub** (if not already):
   ```bash
   git push origin main
   ```

### Step 2: Create Hugging Face Space

1. Go to [huggingface.co/spaces](https://huggingface.co/spaces)
2. Click **"Create new Space"**
3. Fill in the details:
   - **Space name**: `king-arthur-baking-chatbot` (or your preferred name)
   - **SDK**: Select **Streamlit**
   - **Visibility**: Public or Private
   - Click **"Create Space"**

### Step 3: Configure the Space

1. **Upload files** to your Space:
   - `app.py` (main Streamlit app)
   - `requirements_hf.txt` (rename to `requirements.txt` in the Space)
   - `README_HF.md` (rename to `README.md` in the Space)
   - All files from `src/` directory
   - All files from `config/` directory
   - `data/database/` directory (with database files)

2. **Set up Secrets** (for API keys):
   - Go to Space Settings → **Secrets**
   - Add secret: `OPENAI_API_KEY` with your OpenAI API key
   - Optionally add:
     - `OPENAI_MODEL` (default: gpt-4o)
     - `OPENAI_EMBEDDING_MODEL` (default: text-embedding-3-small)

### Step 4: Prepare Data Files

The Space needs the database and vector store files. You have two options:

#### Option A: Include in Repository (for small datasets)
1. Ensure `data/database/` is committed (check `.gitignore`)
2. Files will be included in the Space

#### Option B: Upload After Deployment
1. After Space is created, use the Files tab
2. Upload `data/database/products.db`
3. Upload the entire `data/database/vector_db/` directory

### Step 5: Update app.py for Hugging Face

The app.py should work as-is, but ensure:
- Environment variables are read from secrets
- Paths are relative (not absolute)
- No local file dependencies that aren't included

### Step 6: Deploy

1. **Push files to Space**:
   - If using Git: Clone the Space repo and push
   - If using Web UI: Upload files directly

2. **Wait for build**: Hugging Face will automatically:
   - Install dependencies from `requirements.txt`
   - Build the application
   - Start the Streamlit app

3. **Check logs**: If there are errors, check the Logs tab

## 🔧 Configuration

### Required Files in Space

```
your-space/
├── app.py                 # Main Streamlit app
├── requirements.txt       # Dependencies (use requirements_hf.txt)
├── README.md              # Space description (use README_HF.md)
├── config/
│   ├── __init__.py
│   └── settings.py
├── src/
│   ├── __init__.py
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── rag.py
│   │   └── prompts.py
│   └── database/
│       ├── __init__.py
│       ├── models.py
│       ├── vector_store.py
│       └── embeddings.py
└── data/
    └── database/
        ├── products.db
        └── vector_db/
            └── (ChromaDB files)
```

### Environment Variables (Secrets)

Set these in Space Settings → Secrets:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `OPENAI_MODEL` | No | `gpt-4o` | LLM model to use |
| `OPENAI_EMBEDDING_MODEL` | No | `text-embedding-3-small` | Embedding model |

## 🐛 Troubleshooting

### Build Fails

1. **Check requirements.txt**: Ensure all dependencies are listed
2. **Check Python version**: Hugging Face uses Python 3.10 by default
3. **Check logs**: Look for specific error messages

### App Doesn't Start

1. **Check app.py**: Ensure it's named `app.py` (not `App.py` or `main.py`)
2. **Check imports**: All imports should be available in requirements.txt
3. **Check paths**: Use relative paths, not absolute

### Database Not Found

1. **Check file paths**: Ensure database files are in the Space
2. **Check permissions**: Files should be readable
3. **Check .gitignore**: Ensure database files aren't ignored

### API Key Issues

1. **Check secrets**: Ensure `OPENAI_API_KEY` is set in Space secrets
2. **Check format**: No quotes or extra spaces
3. **Check access**: Ensure API key has credits/permissions

## 📝 Post-Deployment

### Update README

1. Update `README.md` in the Space with:
   - Your Space URL
   - Usage instructions
   - Example queries

### Monitor Usage

1. Check Space metrics for:
   - Number of users
   - API usage
   - Error rates

### Update Data

To update product data:
1. Run scraping locally
2. Process and generate embeddings
3. Upload updated database files to Space

## 🔗 Useful Links

- [Hugging Face Spaces Docs](https://huggingface.co/docs/hub/spaces)
- [Streamlit on Spaces](https://huggingface.co/docs/hub/spaces-sdks-streamlit)
- [Space Secrets](https://huggingface.co/docs/hub/spaces-sdks-docker-secrets)

## ✅ Checklist

Before deploying, ensure:

- [ ] All code is committed and pushed
- [ ] `app.py` is in the root directory
- [ ] `requirements.txt` includes all dependencies
- [ ] `README.md` is updated for the Space
- [ ] Database files are included or uploaded
- [ ] `OPENAI_API_KEY` is set in Space secrets
- [ ] All imports work correctly
- [ ] Paths are relative (not absolute)
- [ ] No hardcoded API keys in code
- [ ] `.gitignore` doesn't exclude necessary files

## 🎉 Success!

Once deployed, your Space will be available at:
`https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME`

Share the link and start chatting with your AI chatbot!

