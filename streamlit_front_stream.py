import streamlit as st
from langgraph_backend import chat_bot
from langgraph_backend import HumanMessage

CONFIG = {
    'configurable': {'thread_id': '1'}
}

st.title("My Chatbot")

# Initialize the message history in the session state if it doesn't exist
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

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

    

    # Placeholder response from the chatbot
    
    with st.chat_message("assistant"):
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chat_bot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            )
        )
    st.session_state['message_history'].append({"role": "assistant", "content": ai_message})
    
