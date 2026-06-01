
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def polish_answer_with_groq(question: str, final_answer: str) -> str:

    try:
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            return final_answer
        
        client = Groq(api_key=api_key)

        prompt = f"""
You are a retail supply chain analyst.
Rewrite the answer below into clear ,professional business explaination.
Do not change any numbers.
Do not invent new data.and

User Question: {question}
Tool-generated Answer: {final_answer}  
"""
        response = client.chat.completions.create(
            model = "llama-3.1-8b-instant",

            messages=[
                {
                    "role": "system",
                    "content": "You write clear business explanations for retail inventory and replenishment decisions."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2)

        return response.choices[0].message.content

    except Exception as e:
        print(f"Error in GROQ polishing: {e}")
        return final_answer        