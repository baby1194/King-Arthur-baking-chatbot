# Hugging Face Spaces Deployment Checklist

## 📦 Files to Upload to Hugging Face Space

### Required Files (Root Directory)
- [x] `app.py` - Main Streamlit application
- [x] `requirements.txt` - Dependencies (copy from `requirements_hf.txt`)
- [x] `README.md` - Space description (copy from `README_HF.md`)

### Required Directories
- [x] `config/` - Configuration module
  - [x] `config/__init__.py`
  - [x] `config/settings.py`
- [x] `src/` - Source code
  - [x] `src/__init__.py`
  - [x] `src/agent/` - Agent module
    - [x] `src/agent/__init__.py`
    - [x] `src/agent/agent.py`
    - [x] `src/agent/rag.py`
    - [x] `src/agent/prompts.py`
  - [x] `src/database/` - Database module
    - [x] `src/database/__init__.py`
    - [x] `src/database/models.py`
    - [x] `src/database/vector_store.py`
    - [x] `src/database/embeddings.py`

### Data Files
- [x] `data/database/products.db` - SQLite database
- [x] `data/database/vector_db/` - ChromaDB vector store directory

## 🔐 Secrets to Configure

In Hugging Face Space Settings → Secrets, add:

- [ ] `OPENAI_API_KEY` - Your OpenAI API key (REQUIRED)
- [ ] `OPENAI_MODEL` - Optional (default: gpt-4o)
- [ ] `OPENAI_EMBEDDING_MODEL` - Optional (default: text-embedding-3-small)

## 🚀 Quick Deployment Steps

1. **Prepare files**:
   ```bash
   python scripts/prepare_deployment.py
   ```

2. **Create Space on Hugging Face**:
   - Go to https://huggingface.co/spaces
   - Click "Create new Space"
   - Choose Streamlit SDK
   - Name it (e.g., `king-arthur-baking-chatbot`)

3. **Upload files**:
   - Upload all files from the checklist above
   - Or use Git to push to the Space repository

4. **Set secrets**:
   - Go to Space Settings → Secrets
   - Add `OPENAI_API_KEY`

5. **Wait for build**:
   - Hugging Face will automatically build and deploy
   - Check logs if there are errors

## ✅ Verification

After deployment, verify:
- [ ] App loads without errors
- [ ] Agent initializes successfully
- [ ] Chat interface works
- [ ] Products are retrieved correctly
- [ ] Responses are generated

## 📝 Notes

- Database files should be uploaded to the Space
- If database is large, consider using Hugging Face datasets instead
- Monitor API usage in OpenAI dashboard
- Check Space logs for any errors

