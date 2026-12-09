import os
from rich import print as rprint
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
import requests

load_dotenv()


api_key = os.environ["GROQ_API_KEY"]


# Tool Create
@tool
def multiply(a: int, b: int) -> int:
    """
    Given 2 numbers a and b this tool returns their product
    """
    return a*b

llm = ChatGroq(model="openai/gpt-oss-120b",
               temperature=0.7) 
  
# Bind the Tool
llm_with_tools = llm.bind_tools([multiply])
# here it get 2 thing like function details and which model_name
# To automatically include available tool schemas in future inference requests
rprint("llm_with_tools ", llm_with_tools)

query = HumanMessage("can you multiply 7 with 6")
messages = [query]

# Tool calling
res = llm_with_tools.invoke(messages)
# here chatgroq help like 
rprint("Res ", res)
messages.append(res)

tool_result = multiply.invoke(res.tool_calls[0])

messages.append(tool_result)

final_res = llm_with_tools.invoke(messages)

# print("Final_res:- ", final_res, end="\n")

ans = [print(item, end="\n \n") for item in messages]
print("ans ", ans)
