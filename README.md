# 🤖 AI Product Review Assistant

An AI-powered web application that generates comprehensive product reviews using real-time web search, sentiment analysis, and advanced natural language processing.

## ✨ Features

- 🌐 **Real-time Web Search** - Searches DuckDuckGo and scrapes product information
- 🤖 **AI-Powered Reviews** - Uses Groq's Llama 3.3 70B model to generate detailed reviews
- 🎭 **Sentiment Analysis** - Analyzes emotional tone using VADER and TextBlob
- 💬 **Interactive Chat** - Ask follow-up questions about products
- 📊 **Comprehensive Analysis** - Detailed pros, cons, specifications, and verdict
- 🔍 **Smart Caching** - Caches results for faster repeat searches
- 📚 **Source Citations** - Links to original review sources

## 🚀 Live Demo

[Try it on Streamlit Cloud](https://share.streamlit.io/-/auth/app?redirect_uri=https%3A%2F%2Fappuct-review-assistant-pelzzpoctukvwfi36gp8gq.streamlit.app%2F)

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **AI Model**: Groq (Llama 3.3 70B)
- **Web Scraping**: BeautifulSoup4, Requests
- **Sentiment Analysis**: VADER, TextBlob
- **NLP**: Pydantic for data validation
- **Caching**: Custom cache manager with TTL

## 📋 Prerequisites

- Python 3.8 or higher
- Groq API key (get free at https://console.groq.com)

## 🔧 Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-username/product-review-assistant.git
cd product-review-assistant
```

2. **Create virtual environment**
```bash
python -m venv venv

# On Windows
.\venv\Scripts\Activate.ps1

# On Mac/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
python -m textblob.download_corpora
```

4. **Set up secrets**
```bash
mkdir .streamlit
```

Create `.streamlit/secrets.toml` and add:
```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

5. **Run the app**
```bash
streamlit run app.py
```

## 📁 Project Structure
```
product-review-assistant/
├── models/              # Data models
│   ├── review.py
│   ├── sentiment.py
│   └── search.py
├── services/            # Business logic
│   ├── search_client.py
│   ├── scraper.py
│   ├── review_generator.py
│   ├── sentiment_analyzer.py
│   └── review_service.py
├── ui/                  # UI components
│   ├── base_ui.py
│   └── enhanced_ui.py
├── utils/               # Utilities
│   ├── cache.py
│   └── exceptions.py
├── config.py            # Configuration
├── app.py               # Main application
└── requirements.txt     # Dependencies
```

## 🎯 Usage

1. Enter a product name (e.g., "iPhone 15 Pro")
2. Choose data source:
   - **Web Search**: Real-time data from the web (15-30 seconds)
   - **AI Knowledge**: Fast AI-generated review (instant)
3. View the comprehensive review with sentiment analysis
4. Ask follow-up questions in the chat interface

## 🌟 Example Products to Try

- iPhone 15 Pro
- Sony WH-1000XM5
- MacBook Pro M3
- Nintendo Switch OLED
- Samsung Galaxy S24

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## 👤 Author

Your Name - [Oluwatosin Adejumo](https://github.com/adejumotosin)

## 🙏 Acknowledgments

- Groq for the amazing AI API
- Streamlit for the web framework
- DuckDuckGo for search functionality