"""Flask application for product search and analysis using AI agents."""

from flask import Flask, render_template, request, jsonify
import asyncio
from queryRouterAgent import run_agent
from productAnalyserAgent import run_batched_product_analysis
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage

app = Flask(__name__)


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


@app.route("/")
def index():
    """Render the main page."""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """Handle chat requests and coordinate query routing and product analysis."""
    data = request.get_json()
    user_query = data.get("query", "")

    if not user_query:
        return jsonify({"error": "No query provided"}), 400

    # Step 1: Route query and fetch product IDs
    agent1result = asyncio.run(run_agent(user_query))
    agent1msg = print_conversation(agent1result)

    # Step 2: Analyze products in detail
    agent2result = asyncio.run(run_batched_product_analysis(user_query, agent1msg))
    print(agent2result)

    # Extract products from result
    try:
        products = agent2result.get("products", [])
    except (KeyError, TypeError, AttributeError):
        products = []

    # Return fallback message if no products found
    if not products:
        return jsonify({"message": agent1msg, "products": []})

    return jsonify({"products": products})






if __name__ == "__main__":
    app.run(debug=True)
