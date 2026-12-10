
# WHEN USER enter the question then we have to call the exchangerate api and then call the multiple function and give final to LLM 
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from rich import print as rprint
import requests

load_dotenv()

api_key = os.environ["GROQ_API_KEY"]
EXCHANGE_RATE_API = os.environ["EXCHANGE_RATE_API"]

# This is url to hit when we have to do the conversion
url = f'https://v6.exchangerate-api.com/v6/{EXCHANGE_RATE_API}/latest/USD'

llm = ChatGroq(model="openai/gpt-oss-120b",
               temperature=0.7) 

# response = requests.get(url)
# data = response.json()
# rprint("Response ", data)
# rprint("Response ", data["conversion_rates"]["INR"])

#1. Define Exchange Rate tool
@tool
def exchange_rate() -> float:
    """
    The function simply call the ExchangeRate API and return INR value in current time
    """
    response = requests.get(url)
    data = response.json()
    return data["conversion_rates"]["INR"]

result = exchange_rate.invoke({})
# print(result)
# result = exchange_rate.func()

#2. Define the Conversation Tool
@tool
def conversion(a: float, rate: float) -> float:
    """
    Convert an amount in USD into Indian Rupees (INR).

    Use this tool when the user wants to convert a USD amount into INR.

    Args:
        a: The amount in USD that the user wants to convert.
        rate: The current USD-to-INR exchange rate. Obtain this rate
              using the exchange_rate tool.

    Returns:
        The converted amount in Indian Rupees (INR).
    """
    convert = a * rate
    return convert

#3. Bind tools

tools = [exchange_rate, conversion]

llm_with_tools = llm.bind_tools(tools)

rprint('after binding:- ', llm_with_tools)




#4. Handle tool calls in loop and pass results back to llm