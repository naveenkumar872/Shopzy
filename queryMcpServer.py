from fastmcp import FastMCP
import os
from pytidb import TiDBClient
from sentence_transformers import SentenceTransformer


def get_connection():
    return TiDBClient.connect(
    host=os.getenv("TIDB_HOST"),
    port=int(os.getenv("TIDB_PORT")),
    username=os.getenv("TIDB_USERNAME"),
    password=os.getenv("TIDB_PASSWORD"),
    database=os.getenv("TIDB_DATABASE"),
    enable_ssl=True,
    
)

# Create MCP server
mcp = FastMCP("TiDB Querying MCP")

EMBED_MODEL = "Alibaba-NLP/gte-base-en-v1.5"
print(f"Loading embedding model: {EMBED_MODEL}")
embedder = SentenceTransformer(EMBED_MODEL, trust_remote_code=True)


@mcp.tool()
def db_query(query:str):
    """Database Schema:
PRODUCTS (PRODUCT_ID NUMBER PRIMARY KEY,CATEGORY TEXT,NAME TEXT,URL TEXT,PRICE DECIMAL,IMG_URL TEXT,AVG_RATING DECIMAL,REVIEW_COUNT NUMBER,IN_STOCK BOOLEAN)
REVIEWS (REVIEW_ID NUMBER PRIMARY KEY,PRODUCT_ID NUMBER,REVIEW_RATING TEXT,REVIEW_TITLE TEXT,REVIEW_TEXT TEXT,FOREIGN KEY (PRODUCT_ID) REFERENCES PRODUCTS(PRODUCT_ID))
Sample data:
Products:{
  "product_id": 1,
  "category": "Electronics",
  "name": "Product 1",
  "url": "https://www.amazon.com/",
  "price": "9.99",
  "img_url": "https://m.media-amazon.com/images/.jpg",
  "avg_rating": "4.7",
  "review_count": 8,
  "in_stock": true
}
Reviews:{
  "review_id": 1,
  "product_id": 1,
  "review_rating": "5.0 out of 5 stars",
  "review_title": "Good",
  "review_text": "Works well"
}

Available Categories - Electronics,Appliances,Laptops,Watches

 Execute a SQL query directly on the TiDB database.

    Use this tool when:
    - You know the exact SQL you want to run.
    - You want product or review data by ID or exact conditions.
    - Example: SELECT * FROM PRODUCTS WHERE category='Electronics' LIMIT 5;

    Returns:
    - List of rows with columns matching your SQL query.
    
    Best practices:
    - Use LIMIT to 3 to avoid returning too many rows.
    - This tool is for read-only queries.
            """
    
    sql =query
    conn=get_connection()
    result=conn.query(sql)
    rows= result.to_list()

    return rows

@mcp.tool()
def db_vector_query(query:str):
    """
Perform a semantic search over product reviews using embeddings.

    Use this tool when:
    - The user query is vague or natural language (e.g., 'best gift for husband').
    - You need relevant product IDs or documents based on meaning, not exact SQL conditions.

    Workflow:
    1. Modify the user query , and convert it to be searchable in vector db.
    2. Return top 4 results including `id`, `document` (product + reviews), and `meta`.

    Output example:
    [
        {
            "id": "product_121",
            "document": "Product: CIVO Watches for Men ... Reviews: ...",
            "meta": {"category": "Watches", "product_id": "121"}
        },
        ...
    ]
    
      """
    
  
    
    embed_text=embedder.encode(query).tolist()
    conn=get_connection()
    rquery=f"""
    SELECT id, document,meta
    FROM review_vectors
    ORDER BY  vec_cosine_distance(embedding, '{embed_text}')
    LIMIT 3;
"""
    print(rquery)
    result=conn.query(rquery)
    rows= result.to_list()


    return rows



if __name__ == "__main__":
    mcp.run(transport="stdio")
