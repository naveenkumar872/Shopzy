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
mcp = FastMCP("TiDB Product Search MCP")


@mcp.tool()
def get_p_and_r_info(product_id:int):
    """Retrieve detailed product and its reviews by product_id.

    Use this tool when:
    - You already have a specific `product_id`.
    - You want a single product's info along with all its reviews.
    
    Database Schema:
    - PRODUCTS: product_id, category, name, url, price, img_url, avg_rating, review_count, in_stock
    - REVIEWS: review_id, product_id, review_rating, review_title, review_text

    Output:
    - A single product with its details and a JSON array of all its reviews.
    
    Best practices:
    - LIMIT the output to one product by ID.
    - Read-only query.
            """
    
    query =f"""
SELECT 
    p.product_id,
    p.category,
    p.name,
    p.url,
    p.price,
    p.img_url,
    p.avg_rating,
    p.review_count,
    p.in_stock,
    JSON_ARRAYAGG(
        JSON_OBJECT(
            'review_id', r.review_id,
            'review_rating', r.review_rating,
            'review_title', r.review_title,
            'review_text', r.review_text
        )
    ) AS reviews
FROM products p
LEFT JOIN reviews r 
    ON p.product_id = r.product_id
WHERE p.product_id = {product_id}
GROUP BY 
    p.product_id, p.category, p.name, p.url, p.price, 
    p.img_url, p.avg_rating, p.review_count, p.in_stock;

"""

    conn=get_connection()
    result=conn.query(query)
    rows= result.to_list()

    return rows




if __name__ == "__main__":
    mcp.run(transport="stdio")
