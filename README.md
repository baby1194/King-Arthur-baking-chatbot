# AI Chatbot for King Arthur Baking Mixes

An intelligent AI chatbot that scrapes product data from King Arthur Baking's "Mixes" category and provides an interactive interface using LangGraph with advanced knowledge retrieval and reasoning capabilities.

## 🎯 Project Overview

This project implements a complete AI chatbot system that:

1. **Scrapes** the entire "Mixes" category from the King Arthur Baking website
2. **Builds** an AI agent using LangGraph that uses scraped data as its knowledge base
3. **Deploys** the service to Hugging Face Spaces with Streamlit frontend

## 🚀 Features

- **Web Scraping**: Automated scraping of product data from King Arthur Baking
- **Vector Database**: Efficient storage and retrieval of product embeddings
- **Advanced AI Agent**: LangGraph-based agent with multi-step reasoning
- **Interactive Chat Interface**: Streamlit-based user-friendly interface
- **Agent Graph Visualization**: Real-time visualization of agent reasoning process
- **Knowledge Retrieval**: Advanced RAG (Retrieval Augmented Generation) capabilities

## 📋 Technology Stack

- **LLM**: OpenAI GPT-4o
- **Embeddings**: OpenAI text-embedding-3-small
- **AI Framework**: LangChain & LangGraph
- **Frontend**: Streamlit
- **Vector Store**: ChromaDB
- **Scraping**: Playwright & BeautifulSoup4
- **Database**: SQLite (for metadata)
- **Deployment**: Hugging Face Spaces

## 🔧 Setup Instructions

### Prerequisites

- Python 3.10 or higher
- OpenAI API key
- Git

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd test
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers** (if using Playwright)

   ```bash
   playwright install
   ```

5. **Set up environment variables**

   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

6. **Configure environment variables**
   - Open `.env` file
   - Add your `OPENAI_API_KEY`
   - Adjust other settings as needed

## 📁 Project Structure

```
test/
├── config/              # Configuration files
│   ├── __init__.py
│   └── settings.py
├── data/                # Data storage
│   ├── raw/            # Raw scraped data
│   ├── processed/      # Processed data
│   └── database/       # Database files
├── src/                 # Source code
│   ├── scraping/       # Web scraping module
│   ├── database/       # Database module
│   ├── agent/          # AI agent module
│   └── frontend/       # Streamlit frontend
├── scripts/             # Utility scripts
│   ├── scrape_data.py
│   ├── process_data.py
│   └── setup_database.py
├── tests/               # Test suite
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore rules
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## 🚀 Usage

### Step 1: Scrape Data

```bash
python scripts/scrape_data.py
```

### Step 2: Process Data and Generate Embeddings

```bash
python scripts/process_data.py
```

### Step 3: Run Streamlit App

```bash
streamlit run src/frontend/app.py
```

## 🔐 Environment Variables

Create a `.env` file based on `.env.example`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
DATABASE_PATH=data/database/products.db
VECTOR_DB_PATH=data/database/vector_db
```

## 📝 Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
# Install formatting tools
pip install black isort

# Format code
black src/
isort src/
```

## 🚀 Deployment

### Deploy to Hugging Face Spaces

1. Create a Hugging Face Space
2. Push your code to the Space
3. Set environment variables in Space settings
4. Deploy and test

## 📚 Documentation

- [Implementation Plan](IMPLEMENTATION_PLAN.md)
- [Step-by-Step Guide](STEP_BY_STEP_GUIDE.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- King Arthur Baking for providing the product data
- OpenAI for LLM and embeddings API
- LangChain and LangGraph teams for the amazing frameworks
- Hugging Face for the deployment platform

## 📧 Contact

For questions or issues, please open an issue on GitHub.
