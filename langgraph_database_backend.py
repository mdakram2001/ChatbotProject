from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_community.tools import DuckDuckGoSearchRun, DuckDuckGoSearchResults
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph.message import add_messages 
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
import requests
import random
import sqlite3

from dotenv import load_dotenv
load_dotenv()

# ---------------------------------------- LLM --------------------------------------------

llm = HuggingFaceEndpoint(
    repo_id="openai/gpt-oss-120b",
    task="text-generation"
)
model = ChatHuggingFace(llm=llm)


# ---------------------------------------- Tools -------------------------------------------

search_tool = DuckDuckGoSearchRun()

@tool
def get_stock_price(ticker: str) -> str:

    """Get the current stock price for a given ticker symbol."""
    
    # This is a mock implementation. In a real implementation, you would call an API to get the stock price.
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={ticker}&apikey=4UW9NFMFLJWUL40X"
    response = requests.get(url)
    return response.json()


# ---------------------------------------- LLM with Tools -------------------------------------------

tools = [search_tool, get_stock_price]
llm_with_tools = model.bind_tools(tools)

# ----------------------------------------- State ---------------------------------------------------

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages] # All types of messages can be included.

# ----------------------------------------- Node Definition -----------------------------------------

def chat_node(state: ChatState) -> str:
    """LLM node that can answer questions and call tools."""
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages":[response]}

# ------------------------------------------ Tool Node ----------------------------------------------

tool_node = ToolNode(tools) # Node that can call tools

# ---------------------------------- Checkpointer & DB connection -----------------------------------

# For demonstration purposes, we are using an in-memory saver. In a production environment, you would typically use a persistent saver like SqliteSaver to ensure that conversation history is retained across sessions. The SqliteSaver can be configured to use a specific database file, and it will handle the storage
conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
# Checkpointer can be switched to any other type of saver (e.g., InMemorySaver, SqliteSaver, etc.) based on the requirements of the application. For production use, a persistent saver like SqliteSaver is recommended to ensure that conversation history is retained across sessions.
checkpointer = SqliteSaver(conn=conn)

# ---------------------------------- Graph Construction ---------------------------------------------

graph = StateGraph(ChatState)

# nodes
graph.add_node('chat_node', chat_node)
graph.add_node('tools', tool_node)

# edges
graph.add_edge(START, "chat_node")
# The tool node should only be called if the LLM decides to call a tool, which is determined by the tools_condition function.
graph.add_conditional_edges("chat_node", tools_condition)
graph.add_edge("tools","chat_node") # this should be 'tool_node' not 'tools' because the node is named 'tool_node' in the graph.

# ---------------------------------- Compile the graph ---------------------------------------------

chat_bot = graph.compile(checkpointer=checkpointer)

# ----------------------- Utility function to retrieve all threads ---------------------------------

def retrieve_all_threads():
    all_threads = set()
    for thread in checkpointer.list(None):
        all_threads.add(thread.config['configurable']['thread_id'])
    return list(all_threads)

