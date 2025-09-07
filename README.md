# 📝 AI Blog Generator & Judge

An intelligent blog generation system that uses multiple AI models to create, compare, and judge blog content. The system leverages Groq (LLaMA 3.3 70B) and Google Gemini (2.5 Flash) to generate competing blog posts, then uses AI to determine the winner.

## 🚀 Features

- **Multi-Model Blog Generation**: Creates blogs using both Groq and Gemini AI models
- **AI-Powered Judging**: Uses Gemini to evaluate and rank blog quality
- **Topic Suggestion**: Auto-generates relevant blog topics or accepts custom prompts
- **Beautiful Web Interface**: Clean, responsive Flask-based web application
- **Real-time Processing**: Live blog generation and judging
- **Error Handling**: Robust error handling for API failures

## 🛠️ Technology Stack

- **Backend**: Python, Flask
- **AI Models**: 
  - Groq (LLaMA 3.3 70B Versatile)
  - Google Gemini (2.5 Flash)
- **Frontend**: HTML, CSS, JavaScript
- **Environment**: Python Virtual Environment

## 📋 Prerequisites

- Python 3.11+
- API Keys for:
  - [Groq API](https://console.groq.com/)
  - [Google Gemini API](https://makersuite.google.com/app/apikey)

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone
   cd blog-generator
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate 
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY
   GEMINI_API_KEY
   ```

## 🚀 Usage

### Running the Application

1. **Start the Flask server**
   ```bash
   python app_flask.py
   ```

2. **Access the application**
   - Local: http://127.0.0.1:7860
   - Network: http://192.168.0.120:7860

## 📁 Project Structure

```
blog-generator/
├── app.py                 # Original Gradio app (has dependency issues)
├── app_flask.py          # Working Flask application
├── blog.ipynb            # Jupyter notebook with development code
├── requirements.txt      # Python dependencies
├── pyproject.toml        # Project configuration
├── uv.lock              # UV lock file
├── .env                 # Environment variables (create this)
└── README.md            # This file
```
