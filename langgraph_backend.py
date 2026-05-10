from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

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


graph = StateGraph(ChatState)
checkpointer = InMemorySaver()

# nodes
graph.add_node('chat_node', chat_node)

# edges
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

chat_bot = graph.compile(checkpointer=checkpointer)


