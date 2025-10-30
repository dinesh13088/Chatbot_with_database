from langgraph.graph import StateGraph,START,END
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage,HumanMessage
from typing import TypedDict,Annotated
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

from langgraph.graph.message import add_messages ##reducers

load_dotenv()
class chatState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]
    
graph=StateGraph(state_schema=chatState)

chat_model=ChatOpenAI()

def chat_bot(state:chatState):
    messages=state['messages']
    response=chat_model.invoke(messages)
    return {'messages':[response]}
    
graph.add_node('chatbot',chat_bot)
graph.add_edge(START,'chatbot')
graph.add_edge('chatbot',END)

conn=sqlite3.connect(database="checkpoints.db",check_same_thread=False)
checkpointer=SqliteSaver(conn=conn)

chatbot=graph.compile(checkpointer=checkpointer)
    
def retrive_threads():
    all_threads=set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)
    
print(retrive_threads())
    

    
    
    

        
   

    