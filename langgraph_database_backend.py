from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
import sqlite3

load_dotenv()



llm = HuggingFaceEndpoint(
    repo_id="openai/gpt-oss-120b",
    task="text-generation"
)
model = ChatHuggingFace(llm=llm)



from langgraph.graph.message import add_messages 

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages] # All types of messages can be included.

def chat_node(state: ChatState) -> ChatState:
    
    messages = state['messages']

    response = model.invoke(messages)

    return {
        'messages': [response]
    }

# For demonstration purposes, we are using an in-memory saver. In a production environment, you would typically use a persistent saver like SqliteSaver to ensure that conversation history is retained across sessions. The SqliteSaver can be configured to use a specific database file, and it will handle the storage
conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)


# Checkpointer can be switched to any other type of saver (e.g., InMemorySaver, SqliteSaver, etc.) based on the requirements of the application. For production use, a persistent saver like SqliteSaver is recommended to ensure that conversation history is retained across sessions.
checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)

# nodes
graph.add_node('chat_node', chat_node)

# edges
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

chat_bot = graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_threads = set()
    for thread in checkpointer.list(None):
        all_threads.add(thread.config['configurable']['thread_id'])
    return list(all_threads)

