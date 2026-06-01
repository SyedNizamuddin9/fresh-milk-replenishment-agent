

from typing import Any

import pandas as pd
from langgraph.graph import StateGraph, START, END 
from app.state import State

from app.tools.inventory_tool import get_inventory_status
from app.tools.sales_tool import get_sales_velocity
from app.tools.forecast_tool import forecast_demand
from app.tools.reorder_tool import calculate_reorder_recommendation

def detect_intent(question: str) -> str:
    """Rule-based intent classifier based on keywords."""
    question_lower = question.lower()

    # policy intent should come first
    if any(word in question_lower for word in ["policy", "rule", "guideline", "sop"]):
        return "policy"

    # reorder intent
    if any(word in question_lower for word in ["reorder", "recommend", "recommendation", "order quantity", "replenishment"]):
        return "reorder"

    # stock risk intent
    if any(word in question_lower for word in ["run out", "out of stock", "stock-out", "shortage", "risk"]):
        return "stock_risk"

    # sales intent
    if any(word in question_lower for word in ["sales", "selling", "velocity", "movement", "fast moving"]):
        return "sales"

    # inventory intent
    if any(word in question_lower for word in ["inventory", "stock level", "available stock", "current stock"]):
        return "inventory"

    # default fallback general
    return "general"


def extract_city(question: str):
    question_lower = question.lower()
    # stores_df = pd.read_csv("/Users/syednizamuddin/Documents/GenAI_projects/retail-agent/data/stores.csv")
    stores_df = pd.read_csv("data/stores.csv")

    for city in stores_df["city"].dropna().unique():
        if city.lower() in question_lower:
            return city
    return None

def extract_brand(question: str):
    question_lower = question.lower()
    # products_df = pd.read_csv("/Users/syednizamuddin/Documents/GenAI_projects/retail-agent/data/products.csv")
    products_df = pd.read_csv("data/products.csv")

    for brand in products_df["brand"].dropna().unique():
        if brand.lower() in question_lower:
            return brand

    return None

def extract_product_name(question: str):
    """
    Extract exact milk SKU/product name if user mentions it.
    """
    question_lower = question.lower()
    #products_df = pd.read_csv("/Users/syednizamuddin/Documents/GenAI_projects/retail-agent/data/products.csv")
    products_df = pd.read_csv("data/products.csv")
    for product_name in products_df["product_name"].dropna().unique():
        if product_name.lower() in question_lower:
            return product_name

    return None

def planner_node(state:State):
    """Read the question from the state, decide teh intent and update the state with other meta informaiton"""
    question = state["question"]#input
    return {
        "intent": detect_intent(question),
        "city": extract_city(question),
        "brand": extract_brand(question),
        "product_name": extract_product_name(question)
    }# output for the state , we will update 


#back end logic for get inventory, node 2 
def inventory_node(state:State):
    """
    Node2: Inventory node, role warehosue managment. 
    reads the state , gets the intent : inventory intent - >inventory tools->update the state with inventory result
    """

    result = get_inventory_status(
        city=state.get("city"),
        brand=state.get("brand"),
        product_name=state.get("product_name"),
        category="Dairy")

    return {"inventory_result": result} 

#back end logic for sales node, node 3
def sales_node(state: State):
    """
    Node 3: Sales node., sales analytics department
    reads the state, gets the intent : sales intent -> sales tool -> update the state with
    """

    result = get_sales_velocity(
        city=state.get("city"),
        brand=state.get("brand"),
        product_name=state.get("product_name"),
        category="Dairy"
    )

    return {"sales_result": result}

#back end logic for forecast node, node 4
def forecast_node(state: State):
    """
    Node 4: Forecast node. Demand planning team
    reads the state, gets the intent : forecast intent -> forecast tool -> update the state with forecast result
    """

    result = forecast_demand(
        city=state.get("city"),
        brand=state.get("brand"),
        product_name=state.get("product_name"),
        category="Dairy",
        forecast_days=3)

    return {"forecast_result": result}


#back end logic for reorder node, node 5
def reorder_node(state: State):
    """
    Node 5: Reorder node.,  Procurement decision department.
    reads the state, gets the intent : reorder intent -> reorder tool -> update the state with reorder recommendation result
    """

    result = calculate_reorder_recommendation(
        city=state.get("city"),
        brand=state.get("brand"),
        product_name=state.get("product_name"),
        category="Dairy",
        forecast_days=3)

    return {"reorder_result": result}


#back end logic for policy node6
def policy_node(state: State):
    """
    Node: Policy node.Reads fresh milk replenishment policy document.
    Writes:rag_result
    """
    with open("data/policies/reorder_policy.txt", "r") as file:
        policy_text = file.read()

    return {"rag_result": policy_text}


#back end logic for response node, node 7
def response_node(state: State):
    """
    Node 7: Response node. This is the final node which generates the final answer to be sent back to user based on the updated state after all tools have run.
     reads the state, gets the reorder recommendation result and generates a human readable answer to be sent
    """


    intent = state['intent']

    #policy reponse
    if intent == "policy":#get the state response of rag result
        policy_text = state["rag_result"]

        if not policy_text:
            return {"final_answer": "No policy information found"}
        return {"final_answer": policy_text}
    
    #inventory response
    if intent == "inventory":
        inventory_result = state["inventory_result"]

        if not inventory_result:
            return {"final_answer": "No inventory information found for the given filters."}
        
        lines = ["Current inventory status:\n"]
        for item in inventory_result:
            lines.append(
                f"- {item['store_name']} | {item['product_name']} | "
                f"Current stock: {item['current_stock']} units | "
                f"Reorder point: {item['reorder_point']} units | "
                f"Status: {item['stock_status']}")
        return {"final_answer": "\n".join(lines)}
    
    
    # 3. Sales response
    if intent == "sales":
        sales_result = state.get("sales_result") or []

        if not sales_result:
            return {"final_answer": "No sales records found for the given question."}

        lines = ["Sales velocity summary:\n"]

        for item in sales_result:
            lines.append(
                f"- {item['store_name']} | {item['product_name']} | "
                f"Total sold: {item['total_units_sold']} units | "
                f"Sales days: {item['sales_days']} | "
                f"Average daily sales: {item['avg_daily_sales']} units | "
                f"Movement: {item['movement_type']}")

        return {"final_answer": "\n".join(lines)}
    

    #re-order/stock-rise/general purpose
    reorder_result = state["reorder_result"] or []

    if not reorder_result:
        return {"final_answer": "No reorder recommendations found for the given question."}
    

    lines = ["Fresh milk replenishment recommendation:\n"]

    for item in reorder_result:
        if item["recommended_reorder_quantity"] > 0:
            action = f"Recommended reorder: {item['recommended_reorder_quantity']} units"
        else:
            action = "No reorder required"

        lines.append(
            f"- {item['store_name']} | {item['product_name']} | "
            f"Risk: {item['risk_level']} | "
            f"Current stock: {item['current_stock']} units | "
            f"3-day forecast: {item['forecasted_demand']} units | "
            f"Stock coverage: {item['stock_coverage_days']} days | "
            f"{action}"
        )

    return {"final_answer": "\n".join(lines)}


###########################router functions 
def route_after_planner(state:State): 
    intent = state["intent"]

    if intent == "policy":
        return "policy_node"
    if intent == "sales":
        return "sales_node"
    return "inventory_node"

def route_after_inventory(state:State):
    intent = state["intent"]

    if intent == "inventory":
        return "response_node"
    return "sales_node"

def route_after_sales(state:State):
    intent = state["intent"]

    if intent == "sales":
        return "response_node"
    return "forecast_node" 


#initialte the grpah object
graph = StateGraph(State)

#add nodes to the graph 
graph.add_node("planner_node", planner_node)
graph.add_node("inventory_node", inventory_node)
graph.add_node("sales_node", sales_node)
graph.add_node("forecast_node", forecast_node)
graph.add_node("reorder_node", reorder_node)
graph.add_node("policy_node", policy_node)
graph.add_node("response_node", response_node)



#add edges
#start edge always fixed 
graph.add_edge(START, "planner_node")

#conditional edges, after palnner , we need to decide which node to go based on a routing fucniton
graph.add_conditional_edges("planner_node", route_after_planner, {
    "policy_node": "policy_node",
    "sales_node": "sales_node",
    "inventory_node": "inventory_node"
})

graph.add_conditional_edges("inventory_node", route_after_inventory, {
    "response_node": "response_node",
    "sales_node": "sales_node"
})

# after sales, either respond or continue to forecast
graph.add_conditional_edges(
    "sales_node",
    route_after_sales,
    {
        "response_node": "response_node",
        "forecast_node": "forecast_node"
    }
)

#fixed end edges
graph.add_edge("policy_node", "response_node")
graph.add_edge("forecast_node", "reorder_node")
graph.add_edge("reorder_node", "response_node")
graph.add_edge("response_node", END)




#compile the graph
workflow  = graph.compile()

# workflow.get_graph().draw_mermaid_png(output_file_path="retail_graph.png")


def run_retail_agent(question: str):
    initial_state = {
        "question": question,
        "intent": None,
        "city": None,
        "brand": None,
        "product_name": None,
        "inventory_result": None,
        "sales_result": None,
        "forecast_result": None,
        "reorder_result": None,
        "rag_result": None,
        "final_answer": None
    }

    return workflow.invoke(initial_state)



