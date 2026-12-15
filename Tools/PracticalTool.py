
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
                
messages = [HumanMessage("Can you convert the 87 Dollar to ruppess?")]

#4. Handle tool calls in loop and pass results back to llm

res1 = llm_with_tools.invoke(messages)
rprint("res1 ", res1)
# res1 return me the like which tool to call based on user query like exchange_rate fn

messages.append(res1)

exchange_call = exchange_rate.invoke(res1.tool_calls[0])
rprint("exchange_call ", exchange_call)
# this exchange_call simple call that function and take the value what it returning like ToolMessage

messages.append(exchange_call)

res2 = llm_with_tools.invoke(messages)
# Here again all hisotyr we give to the LLM 
rprint("res2 ", res2)

res3 = conversion.invoke(res2.tool_calls[0])

print("res3 ", res3.content)


# Tool Calling Flow

# 1. Create the tools using @tool.

# 2. Bind all available tools with the LLM.

# 3. Take the user query and store it in the messages list.

# 4. Invoke llm_with_tools with messages.
#    The LLM decides which tool to call (if needed)
#    and generates the required argument values.

# 5. Append the returned AIMessage to messages.

# 6. Execute the selected tool by passing the tool_call.
#    This returns a ToolMessage containing the result.

# 7. Append the ToolMessage to messages.

# 8. Invoke llm_with_tools again with the updated messages.

# 9. If the LLM requests another tool, repeat steps 5-8.

# 10. If no more tool calls are required,
#     return the final AIMessage.content to the user.