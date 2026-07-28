"""MCP Server for database querying (SQL and vector search)."""

import os
from fastmcp import FastMCP
from pytidb import TiDBClient
from sentence_transformers import SentenceTransformer


def get_connection():
    """Establish connection to TiDB database."""
    return TiDBClient.connect(
        host=os.getenv("TIDB_HOST"),
        port=int(os.getenv("TIDB_PORT")),
        username=os.getenv("TIDB_USERNAME"),
        password=os.getenv("TIDB_PASSWORD"),
        database=os.getenv("TIDB_DATABASE"),
        enable_ssl=True,
    )


mcp = FastMCP("TiDB Querying MCP")

EMBED_MODEL = "Alibaba-NLP/gte-base-en-v1.5"
print(f"Loading embedding model: {EMBED_MODEL}")
embedder = SentenceTransformer(EMBED_MODEL, trust_remote_code=True)


@mcp.tool()
def db_query(query: str):
    """Execute a SQL query directly on the TiDB database.

    Database Schema:
        PRODUCTS: product_id (PK), category, name, url, price, img_url, avg_rating, review_count, in_stock
        REVIEWS: review_id (PK), product_id (FK), review_rating, review_title, review_text

    Available Categories: Electronics, Appliances, Laptops, Watches

    Use this tool when:
        - You need structured data by exact conditions
        - Example: SELECT * FROM PRODUCTS WHERE category='Electronics' LIMIT 3;

    Best practices:
        - Use LIMIT 3 to avoid excessive results
        - Read-only queries only

    Args:
        query: SQL query string

    Returns:
        List of rows matching the query
    """
    sql = query
    conn = get_connection()
    result = conn.query(sql)
    rows = result.to_list()

    return rows

@mcp.tool()
def db_vector_query(query: str):
    """Perform semantic search over product reviews using embeddings.

    Use this tool when:
        - User query is natural language (e.g., 'best gift for husband')
        - You need semantic matching, not exact SQL conditions

    Workflow:
        1. Convert query to embedding vector
        2. Find top 3 most similar products using cosine distance

    Args:
        query: Natural language search query

    Returns:
        List of relevant products with id, document text, and metadata

    Example output:
        [
            {
                "id": "product_121",
                "document": "Product: CIVO Watches for Men ... Reviews: ...",
                "meta": {"category": "Watches", "product_id": "121"}
            }
        ]
    """
    embed_text = embedder.encode(query).tolist()
    conn = get_connection()
    rquery = f"""
    SELECT id, document, meta
    FROM review_vectors
    ORDER BY vec_cosine_distance(embedding, '{embed_text}')
    LIMIT 3;
"""
    print(rquery)
    result = conn.query(rquery)
    rows = result.to_list()

    return rows



if __name__ == "__main__":
    mcp.run(transport="stdio")
