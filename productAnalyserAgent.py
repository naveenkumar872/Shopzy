
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import os
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage,SystemMessage

from typing import List
from pydantic import BaseModel, Field
import json
from dotenv import load_dotenv
load_dotenv()



async def product_agent(query: str) -> str:
    client = MultiServerMCPClient(
        {
            "tidb": {
                "command": "python",
                "args": ["D:\TiDB-Final\productMcpServer.py"],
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
Use the get_p_and_r_info tool to get the product details , do not generate sample or example product details on your own.

For each product_id:
1. Call `get_p_and_r_info(product_id)` to fetch:
   - product_name
   - category
   - product_url
   - image_url
   - price
   - avg_rating
   - review_count
   - in_stock (true/false)
   - reviews
2. Perform sentiment analysis on the reviews (positive vs negative).
3. Provide a final recommendation on whether this product is a good option.

Your response must always be a **valid JSON format** with this exact structure:
Avoid adding ```json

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
- Always return an array under the "products" field, even if there is only one product.
- Never use product_id as the top-level key.
- If the input does not contain a product_id, return this instead:

{
  "content": "<exact input text>"
}


"""
    )
    

    agent = create_react_agent(llm, tools=tools)
 

    result = await agent.ainvoke({
        "messages": [
            system_prompt,
            HumanMessage(content=query)
        ]
    },
     model_kwargs={"max_tokens": 8000}
     )

    return  result

def extract_product_ids(agent_output) -> list[str]:
    """Extract product_id values from agent output JSON or text."""
    import json, re

    ids = []
    try:
        # If it's a string, try to parse JSON
        if isinstance(agent_output, str):
            parsed = json.loads(agent_output)
        else:
            parsed = agent_output  # already a dict

        if "products" in parsed:
            ids = [str(p["product_id"]).strip() for p in parsed["products"] if "product_id" in p]

    except (json.JSONDecodeError, TypeError):
        # Fallback: regex to catch any numbers
        ids = re.findall(r"\d+", agent_output if isinstance(agent_output, str) else str(agent_output))

    return ids

def chunk_list(lst, size):
    for i in range(0, len(lst), size):
        yield lst[i:i+size]

def print_conversation(trace):
        aimessage=None
        for msg in trace["messages"]:
            if isinstance(msg, HumanMessage):
                print(f"🧑 Human: {msg.content}")
            elif isinstance(msg, AIMessage):
                if msg.tool_calls:
                    for call in msg.tool_calls:
                        print(f"🤖 AI wants to call tool: {call['name']} with args {call['args']}")
                else:
                    aimessage=msg.content
                    print(f"🤖 AI: {msg.content}")
            elif isinstance(msg, ToolMessage):
                print(f"🔧 Tool [{msg.name}] returned: {msg.content}")
            else:
                print(f"❓ Unknown message: {msg}")

        return aimessage


async def run_batched_product_analysis(user_query:str,agent_output: str, batch_size: int = 2) -> dict:
    """Takes another agent's output, extracts product IDs, batches them, and merges results."""
    product_ids = extract_product_ids(agent_output)

    final_result = {"products": []}

    for batch in chunk_list(product_ids, batch_size):
        query = f"User Query:{user_query},Analyze products with IDs: {', '.join(batch)}"

        batch_result = await product_agent(query)  # already a dict
        batch_result = print_conversation(batch_result)

        try:
            # Only parse if string
            if isinstance(batch_result, str):
                parsed = json.loads(batch_result)
            else:
                parsed = batch_result  # already dict

            if "products" in parsed:
                final_result["products"].extend(parsed["products"])
        except Exception as e:
            print("⚠️ Skipping invalid batch output:", batch_result, e)


    return final_result
