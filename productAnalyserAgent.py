"""Product Analyzer Agent: Analyzes products and reviews with sentiment analysis."""

import asyncio
import os
import json
from typing import List
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()



async def product_agent(query: str) -> str:
    """Analyze products with detailed information and reviews."""
    client = MultiServerMCPClient(
        {
            "tidb": {
                "command": "python",
                "args": [os.path.join(os.path.dirname(__file__), "productMcpServer.py")],
                "transport": "stdio",
                "env": {
                    "TIDB_HOST": os.getenv("TIDB_HOST"),
                    "TIDB_PORT": os.getenv("TIDB_PORT"),
                    "TIDB_USERNAME": os.getenv("TIDB_USERNAME"),
                    "TIDB_PASSWORD": os.getenv("TIDB_PASSWORD"),
                    "TIDB_DATABASE": os.getenv("TIDB_DATABASE"),
                }
            }
        }
    )

    tools = await client.get_tools()

    llm = ChatOpenAI(
        api_key=os.getenv("MOONSHOT_KEY"),
        base_url="https://api.moonshot.ai/v1",
        model="kimi-k2-0905-preview",
        temperature=0.4
    )

    system_prompt = SystemMessage(
        content="""You are the Product Analyzer Agent.

You receive one or more product_ids as input.
Use the get_p_and_r_info tool to get the product details. DO NOT generate sample data.

For each product_id:
1. Call `get_p_and_r_info(product_id)` to fetch:
   - product_name, category, product_url, image_url, price
   - avg_rating, review_count, in_stock, reviews
   
2. Perform sentiment analysis on the reviews (positive vs negative).

3. Provide a final recommendation on whether this product is a good option.

Your response must be valid JSON (no markdown code blocks):

{
  "products": [
    {
      "product_id": "<id>",
      "product_name": "...",
      "category": "...",
      "instock": true/false,
      "review_count": <number>,
      "product_url": "...",
      "image_url": "...",
      "price": "...",
      "avg_rating": "...",
      "sentiment_summary": "...",
      "recommendation": "..."
    }
  ]
}

Rules:
- Always return an array under "products", even for a single product.
- Never use product_id as the top-level key.
- If input has no product_id, return: {"content": "<exact input text>"}
"""
    )
    

    agent = create_react_agent(llm, tools=tools)

    result = await agent.ainvoke(
        {
            "messages": [
                system_prompt,
                HumanMessage(content=query)
            ]
        },
        model_kwargs={"max_tokens": 8000}
    )

    return result

def extract_product_ids(agent_output) -> list[str]:
    """Extract product_id values from agent output JSON or text."""
    import re

    ids = []
    try:
        if isinstance(agent_output, str):
            parsed = json.loads(agent_output)
        else:
            parsed = agent_output

        if "products" in parsed:
            ids = [str(p["product_id"]).strip() for p in parsed["products"] if "product_id" in p]

    except (json.JSONDecodeError, TypeError):
        # Fallback: extract any numbers using regex
        ids = re.findall(r"\d+", agent_output if isinstance(agent_output, str) else str(agent_output))

    return ids

def chunk_list(lst, size):
    """Split list into chunks of specified size."""
    for i in range(0, len(lst), size):
        yield lst[i:i+size]


def print_conversation(trace):
    """Extract and display conversation messages from agent trace."""
    aimessage = None
    for msg in trace["messages"]:
        if isinstance(msg, HumanMessage):
            print(f"🧑 Human: {msg.content}")
        elif isinstance(msg, AIMessage):
            if msg.tool_calls:
                for call in msg.tool_calls:
                    print(f"🤖 AI wants to call tool: {call['name']} with args {call['args']}")
            else:
                aimessage = msg.content
                print(f"🤖 AI: {msg.content}")
        elif isinstance(msg, ToolMessage):
            print(f"🔧 Tool [{msg.name}] returned: {msg.content}")
        else:
            print(f"❓ Unknown message: {msg}")
    return aimessage


async def run_batched_product_analysis(user_query: str, agent_output: str, batch_size: int = 2) -> dict:
    """Extract product IDs, analyze them in batches, and merge results."""
    product_ids = extract_product_ids(agent_output)
    final_result = {"products": []}

    for batch in chunk_list(product_ids, batch_size):
        query = f"User Query: {user_query}, Analyze products with IDs: {', '.join(batch)}"
        batch_result = await product_agent(query)
        batch_result = print_conversation(batch_result)

        try:
            if isinstance(batch_result, str):
                parsed = json.loads(batch_result)
            else:
                parsed = batch_result

            if "products" in parsed:
                final_result["products"].extend(parsed["products"])
        except Exception as e:
            print("⚠️ Skipping invalid batch output:", batch_result, e)

    return final_result
