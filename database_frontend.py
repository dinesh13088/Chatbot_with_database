import streamlit as st
from langchain_core.messages import HumanMessage,AIMessage
from langgraph_backend_databse import chatbot,retrive_threads
import uuid


# ****************utility functions*************

def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history']=[]
    
def add_thread(thread_id):
    if thread_id not in st.session_state['thread_history']:
        st.session_state['thread_history'].append(thread_id)
    
def retrieve_thread_chat(thread_id):
    state= chatbot.get_state(config={'configurable':{'thread_id':thread_id}})
    return state.values.get('messages',[])

    
    
    
# ***********session key**********

if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]
    
if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()
    
if 'thread_history' not in st.session_state:
    st.session_state['thread_history']=retrive_threads()
    
add_thread(st.session_state['thread_id'])

# ********sidebar***********************

st.sidebar.title('Chatbot')

if st.sidebar.button(label='New chat',type='primary'):
    reset_chat()
    
    
st.sidebar.header('My conversation')

for thread in st.session_state['thread_history'][::-1]:
    if st.sidebar.button(label=str(thread)):
        st.session_state['thread_id']=thread
        messages=retrieve_thread_chat(st.session_state['thread_id'])
        temp_message=[]
        for message in messages:
            if  isinstance(message,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_message.append({'role':role,'content':message.content})
        st.session_state['message_history']=temp_message
                
        


# *********main ui*************
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])
        
user_input = st.chat_input("Say something")

if user_input:

    # first add the message to message_history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

     # first add the message to message_history
    with st.chat_message("assistant"):
        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            ):
                if isinstance(message_chunk, AIMessage):
                    # yield only assistant tokens
                    yield message_chunk.content

        ai_message = st.write_stream(ai_only_stream())

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
# ***********configuration**********






        
