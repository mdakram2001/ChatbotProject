import streamlit as st
from langgraph_database_backend import chat_bot, retrieve_all_threads, HumanMessage, AIMessage
import uuid

# ==================================== utility function ===========================================

def generate_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    return chat_bot.get_state(config={'configurable': {'thread_id': thread_id}}).values['messages']

st.title("My Chatbot")

# ======================================= Session Setup ===========================================

# Initialize the message history in the session state if it doesn't exist
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []
if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])

# ================================ Configuration for the chatbot stream ===========================================

CONFIG = {
    'configurable': {'thread_id': st.session_state['thread_id']},
    'metadata':{
        "thread_id": st.session_state['thread_id']
    },
    'run_name':"chat_run"
}

# ==================================== Sidebar for previous conversations and thread ID display ===========================

st.sidebar.title("Previous Conversations")
if st.sidebar.button("Start Conversation"):
    reset_chat()
st.sidebar.header("My Conversation")
for thread in st.session_state['chat_threads'][::-1]:  # Display threads in reverse order (most recent first)
    if st.sidebar.button(f"Thread ID: {thread}"):
        st.session_state['thread_id'] = thread
        messages = load_conversation(thread)

        temp_messages = []
        for message in messages:
            if isinstance(message, HumanMessage):
                role = "user"
            else:
                role = "assistant"
            temp_messages.append({"role": role, "content": message.content})
        
        st.session_state['message_history'] = temp_messages

# Display the message history
for message in st.session_state['message_history']:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Get user input and update the message history
user_input = st.chat_input("Type your message here...")

if user_input:
    # Update the message history with the user's input and a placeholder response from the chatbot
    st.session_state['message_history'].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    

    # This will be replaced by the actual response from the chatbot once we integrate the streaming response from the chatbot into the Streamlit app.
    with st.chat_message("assistant"):
        def ai_only_stream():
            for message_chunk, metadata in chat_bot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            ):
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content
        
        ai_message = st.write_stream(ai_only_stream())
            
    st.session_state['message_history'].append({"role": "assistant", "content": ai_message})
    
