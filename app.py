# app.py
from flask import Flask, render_template, request,jsonify
import asyncio
from queryRouterAgent import run_agent  # Import the async function
from productAnalyserAgent import run_batched_product_analysis

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage,SystemMessage
app = Flask(__name__)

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





# @app.route("/", methods=["GET", "POST"])
# def home():
#     products = None
#     user_query = None
#     if request.method == "POST":
#         user_query = request.form["query"]

#         # Step 1: get messy agent output
#         agent1result = asyncio.run(run_agent(user_query))
#         agent1msg = print_conversation(agent1result)

#         # Step 2: format with separate LLM
#         agent2result = asyncio.run(run_batched_product_analysis(user_query,agent1msg))
#         # agent2msg = print_conversation(agent2result)
#         # print(agent2msg)

#         try:
#             products = agent2result.get("products", [])
#             print(products)
#         except (KeyError, TypeError, AttributeError):
#             products = []

#     return render_template("index.html", products=products, query=user_query)







@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_query = data.get("query", "")

    if not user_query:
        return jsonify({"error": "No query provided"}), 400

    # Step 1: messy agent
    agent1result = asyncio.run(run_agent(user_query))
    agent1msg = print_conversation(agent1result)

    # Step 2: format & analyse
    agent2result = asyncio.run(run_batched_product_analysis(user_query, agent1msg))
    print(agent2result)

       # Try to extract products
    try:
        products = agent2result.get("products", [])
    except (KeyError, TypeError, AttributeError):
        products = []

    # If products are empty, return agent1 output as fallback
    if not products:
        return jsonify({"message": agent1msg, "products": []})

    # Otherwise, return products
    return jsonify({"products": products})






# @app.route("/")
# def home():
#     agent2result={'products': [{'product_id': '125', 'product_name': 'Kids Watches for Girls Boys Digital Sport Watch with Step Counter Pedometer Vibration Alarm Clock, No App Waterproof Fitness Tracker Kids Watch Boys Girls Teens Students Ages 5-16', 'category': 'Watches', 'instock': True, 'review_count': 8, 'product_url': 'https://www.amazon.com/Watches-Digital-Stopwatch-Waterproof-Students/dp/B09YTGJC5C/ref=sr_1_42?dib=eyJ2IjoiMSJ9.fz_4NC2KPB5-JSzw7SBP1EGWWJdstb4ceCqcaiEfAUUH-br2t9fAP6oesrcRgaEqXc-SsEwgiNZHEnPsu0ldgF2grYyL8ViU8PsNj9fL0OI-VDK617Y60_-oIrxdPeeiBE9tSxLSDti46kaWmqmOOkCFqcfIFEY9tAf1E5soAIFvzdfYKb7VCJb7ckJaHIiTWJPLfQZ106tGJitQijwfUNpR9ibrS0byFl4RYkIW6mdV94isdCs_axpkquB9Biyp0_diYogG26f1Vm6HU7aiBJhEp_neNrPTIdSKivBg0lw.9we_SwBS55UcnBJ1BhCYBMWuN1lEnDcXV0Vi-Z7dMPg&dib_tag=se&keywords=watches&qid=1757323291&sr=8-42', 'image_url': 'https://m.media-amazon.com/images/I/51sA68EKsvL._AC_UL320_.jpg', 'price': '18.20', 'avg_rating': '4.0', 'sentiment_summary': 'Mostly positive: praised for simplicity, kid-friendly features, and value, but a few users report durability issues and pedometer inaccuracy.', 'recommendation': 'Good budget option for young kids—fun pedometer & alarm, but expect minor flaws; worth it under $20.'}, {'product_id': '78', 'product_name': 'Nintendo Switch™ with Neon Blue and Neon Red Joy‑Con™', 'category': 'Electronics', 'instock': True, 'review_count': 7, 'product_url': 'https://www.amazon.com/Nintendo-SwitchTM-Neon-Blue-Joy%E2%80%91ConTM-Switch/dp/B0BFJWCYTL/ref=sr_1_41?dib=eyJ2IjoiMSJ9.YVraAhQX4Qz7MCnvlEeM5OJ8k-sk8bPdwzCltH1D-R7BdJwYK3-WpX1Yyu4CK3We5fBQU42Uew8wgYkJPwUYC_SxA2HGFxoUcRVjsKXhf5XCQSORWLU5Lk09ETir7YrpwCWsstrmEZ--QVNiaulovijc9t45p_MhCU2xUIrXYVaPssEO9jcxzoX_S9LB0G6ohdkf9RrNDwOlbEqya9C8SzKOXxMLoK5uwpVgmHUSX4o.0m7_w5YdhD5FVBtZKZWXXb04CtJAUO8JcEx_d-i3zys&dib_tag=se&keywords=electronics&qid=1757321925&sr=8-41', 'image_url': 'https://m.media-amazon.com/images/I/71wpE+ZIehL._AC_UY218_.jpg', 'price': '321.08', 'avg_rating': '4.7', 'sentiment_summary': 'Overwhelmingly positive: users love the versatility, game library, and family fun; only minor concerns about aging hardware and game costs.', 'recommendation': 'Excellent hybrid console—highly recommended if you enjoy Nintendo exclusives and portable/TV gaming; still worth the price.'}, {'product_id': 70, 'product_name': 'Drone With Camera 1080P for Kids And Adults, RC Quadcopter with Altitude Hold, Mini Drone With One Key Start, Waypoint Fly, Headless Mode, 3D Flip, 3 Speeds, Remote Control Drone for Beginners', 'category': 'Electronics', 'instock': True, 'review_count': 5, 'product_url': 'https://www.amazon.com/SIMREX-Quadcopter-Altitude-Waypoint-Beginners/dp/B0DFCJWRPG/ref=sr_1_15?dib=eyJ2IjoiMSJ9.9kMxKV4Xk63ord9DCpl2Jw81uQZZny3LuYrxl6Mh3weOYfmt-fVs0bjfhHzKOggv_S-2eyyUK2rTA7lneLI0YMCE-55Y_c_BpVv0NKk16_LkCckJ3FBW40aWuMplaqeEdBF6z7K-fP64vuR0c0EW5JWHViCi2q22xLyHlbo1wpOIKjz_ZDTYorJbbPLWSkvpOCgqIqpuAps1W3810iLztahgtMKJP9gRVhg4tRPMJRk.F9uYAE0d9hDQS64t05bkKNDg0tNzmCglsiYYYl3mmnY&dib_tag=se&keywords=electronics&qid=1757321698&sr=8-15', 'image_url': 'https://m.media-amazon.com/images/I/71sfGvhRPCL._AC_UY218_.jpg', 'price': '44.98', 'avg_rating': '4.3', 'sentiment_summary': 'Overwhelmingly positive: 4 five-star reviews praise ease of use, fun factor, decent 1080P camera, and durability for beginners; 1 four-star review notes minor app-setup confusion and light weight that can be pushed by wind, but still recommends it.', 'recommendation': 'Excellent starter drone—great value, family-friendly, and highly recommended for first-time pilots.'}]}
#     try:
#         products = agent2result.get("products", [])
#     except (KeyError, TypeError, AttributeError):
#         products = []

#     return render_template("index.html", products=products)

if __name__ == "__main__":
    app.run(debug=True)
