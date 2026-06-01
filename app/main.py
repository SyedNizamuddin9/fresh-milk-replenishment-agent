

#import the modules
from fastapi import FastAPI
from pydantic import BaseModel

from app.graphs.retail_graph import run_retail_agent
from app.services.llm_service import polish_answer_with_groq



#create the reception deskapp
#request & reponse models need to create
app = FastAPI()

class AskRequest(BaseModel):#request model class object with attribute question which is of type string
    question: str

class AskResponse(BaseModel):#response model object with all teh arrttibutes 
    question: str
    intent: str | None
    city: str | None
    brand: str | None
    product_name: str | None
    final_answer: str | None
    polished_answer: str | None


#define the routing paths
@app.get("/")
def root():
    return {"message": "Fresh Milk Retail Agent is up and running!"}

@app.post("/ask", response_model = AskResponse)#we route the api end point & the reponse class object 
def ask_question(request: AskRequest):#we need to to pass the input request class object 

    result = run_retail_agent(request.question)
    final_answer = result.get("final_answer")

    polished_answer = polish_answer_with_groq(question=request.question, final_answer=final_answer)

    #then in the same reponse  class object need to send teh results
    return AskResponse(
        question = result.get("question"),
        intent = result.get("intent"),
        city = result.get("city"),
        brand = result.get("brand"),
        product_name = result.get("product_name"),
        final_answer = result.get("final_answer"),
        polished_answer = polished_answer)


