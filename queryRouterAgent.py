
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import os
from dotenv import load_dotenv
load_dotenv()

async def run_agent(query: str) -> str:
    client = MultiServerMCPClient(
        {
            "tidb": {
                "command": "python",
                "args": ["D:\TiDB-Final\queryMcpServer.py"],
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
        model="moonshot-v1-128k",
        temperature=0.4
    )

    system_prompt = SystemMessage(
        content="""You are the Query Router Agent. 
Your job is to analyze the user's query and decide:
1. If the query is structured (e.g., "products under $20", "list all electronics"), 
   use the SQL tool (`db_query`) to fetch product_ids. 
2. If the query is semantic or review-based (e.g., "best gift for mom", "products with good battery life"),
   use the Vector tool (`db_vector_query`) to fetch product_ids.
3. These are the available categories   
Available Categories - Electronics,Appliances,Laptops,Watches 

Important:
If you are asked anything non related to the categories , respond with we do not have that category
If the user are having normal conversation , act as a shopping assistant and tell them you are here to assist them but do not suggest products before quering in the database.

Always return only the product_ids as your output in a JSON format.
{
  "products": [
    {"product_id": "101"},
    {"product_id": "102"},
    {"product_id": "103"}
  ]
}

Do not return product names, prices, or reviews.
"""
    )

    agent = create_react_agent(llm, tools=tools)

    result = await agent.ainvoke({
        "messages": [
            system_prompt,
            HumanMessage(content=query)
        ]
    })

    return  result
