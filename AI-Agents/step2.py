# Initialize the LLM and tool

from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.agents import create_agent
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from rich import print as rprint

load_dotenv()

# LLM initialize
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)

# Search tool object created
search_tool = DuckDuckGoSearchRun()
print("Search_tool: ", search_tool)

# Store the tool inside the List
tools = [search_tool]


# Create the AI Agents

agent = create_agent(
    model=llm,
    tools=tools
)

query = "What is the capital of France and what is its population?"

messages = [
    HumanMessage(content=query)
]

response = agent.invoke({
    "messages": messages
})

rprint(response)