# TiDB Product Search & Analysis

A Flask-based AI-powered product search and analysis application that uses TiDB for database operations and AI agents for intelligent query routing and product recommendations.

## Features

- **Intelligent Query Routing**: Automatically routes queries to SQL or vector search based on query type
- **Product Analysis**: Performs sentiment analysis on product reviews
- **Multi-Agent System**: Uses specialized agents for query routing and product analysis
- **Vector Search**: Semantic search capabilities for natural language queries
- **Batch Processing**: Efficiently handles multiple product analyses

## Prerequisites

- Python 3.8+
- TiDB Database account
- Moonshot AI API key

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd TiDB-Final
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Copy `.env.sample` to `.env` and fill in your credentials:
   ```bash
   cp .env.sample .env
   ```
   
   Edit `.env` with your actual values:
   ```
   TIDB_HOST="your_tidb_host_here"
   TIDB_PORT="4000"
   TIDB_USERNAME="your_username_here"
   TIDB_PASSWORD="your_password_here"
   TIDB_DATABASE="your_database_name_here"
   MOONSHOT_KEY="your_moonshot_api_key_here"
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   
   Open your browser and navigate to: `http://localhost:5000`

## Project Structure

```
TiDB-Final/
├── app.py                      # Flask application main entry
├── queryRouterAgent.py         # Agent for routing queries to SQL/vector search
├── productAnalyserAgent.py     # Agent for product analysis and recommendations
├── queryMcpServer.py           # MCP server for database querying
├── productMcpServer.py         # MCP server for product information
├── static/
│   ├── css/
│   │   └── style.css          # Application styles
│   └── js/
│       └── script.js          # Frontend JavaScript
├── templates/
│   └── index.html             # Main HTML template
├── .env.sample                # Environment variables template
└── .gitignore                 # Git ignore file

## Available Categories

- Electronics
- Appliances
- Laptops
- Watches

## API Endpoints

### POST /chat
Process user queries and return product recommendations.

**Request:**
```json
{
  "query": "best laptop under $1000"
}
```

**Response:**
```json
{
  "products": [
    {
      "product_id": "101",
      "product_name": "Example Laptop",
      "category": "Laptops",
      "price": "$899.99",
      "avg_rating": "4.5",
      "sentiment_summary": "Mostly positive reviews...",
      "recommendation": "Recommended for..."
    }
  ]
}
```

## Architecture

The application uses a multi-agent architecture:

1. **Query Router Agent**: Analyzes user queries and determines whether to use SQL or vector search
2. **Product Analyzer Agent**: Retrieves product details, analyzes reviews, and provides recommendations
3. **MCP Servers**: Handle database connections and tool execution

## Security Notes

- Never commit the `.env` file to version control
- Keep your TiDB credentials and API keys secure
- The `.env` file is already in `.gitignore`

## License

[Add your license here]
