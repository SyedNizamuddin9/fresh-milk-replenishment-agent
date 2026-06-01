from typing import TypedDict, Optional, List, Dict, Any


class State(TypedDict):

    #input to the state
    question: str

    #staged output from question
    intent: Optional[str]
    city: Optional[str]
    brand: Optional[str]
    product_name: Optional[str]

    #staged output form tools
    inventory_result: Optional[List[Dict[str,Any]]]
    sales_result: Optional[List[Dict[str,Any]]]
    forecast_result: Optional[List[Dict[str,Any]]]
    reorder_result:  Optional[List[Dict[str, Any]]]
    rag_result: Optional[str]

    #final output
    final_answer: Optional[str]
