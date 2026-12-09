# Tools

- LLM are good at reasoning & speaking but cant do task their own if we give to it like book ticket

# Tool bindings
- Tool Biniding is the step where u register tools with LLM so that:
    1. The LLM knows what tools are available
    2. It knows what each tool does (via description)
    3. It knows what input format to use (via schema)

# Tool Calling
- Tool calling is the process where the LLM decided during a conversation or task what it needs to use a specific tool and generates a strcutured output with
    a) the name of the tool
    b) and the arguments to call it with

 Ex: - Requirement :- Multiply 8 into 5 
    - So LLM check which tools are available and then decided  it findout and then it print tne strcturedoutput like name of tool, schema like what it needed as input

- Must to understand that LLM does not run specific tool - it just suggests the toold and the input arguments. The actual execution is handled by Langchain or you.


# Tool Execution 

- Tool exe is the step where the actuall python fn is run using the input arguments that the LLM suggested during the tool calling