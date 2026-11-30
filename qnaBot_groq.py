## LLM
## TOOLS
## AGENTS
## MEMORY
## STREAMING
## WEB INTERFACE

from dotenv import load_dotenv
load_dotenv()

import warnings
warnings.filterwarnings(
    "ignore",
    message="`langchain-community` is being sunset.*",
    category=DeprecationWarning
)

from langchain_community.utilities import GoogleSerperAPIWrapper
from langgraph.checkpoint.memory import MemorySaver 
from langchain_groq import ChatGroq
from langchain.agents import create_agent
import streamlit as st

llm = ChatGroq(model="openai/gpt-oss-20b", streaming=True)

search = GoogleSerperAPIWrapper()
memory=MemorySaver()

if "memory" not in st.session_state:
    st.session_state.memory= MemorySaver()

agent=create_agent(
    model=llm,
    tools=[search.run],
    system_prompt="You are an amazing fun ai agent and can search from google if you need it. you have fun with user in every message. you have great humous ",
    checkpointer=st.session_state.memory
)


#Building interface
st.title("Quick Response")
st.subheader("-----Answer at the speed of though")

if "messages" not in st.session_state:
    st.session_state.messages = []
 

for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user").markdown(message["content"])
    else:
        st.chat_message("assistant").markdown(message["content"])



query= st.chat_input("Ask me anything...")
if query:
    st.session_state.messages.append({"role": "user", "content": query})
    st.chat_message("user").markdown(query)
    response = agent.stream({"messages":[{"role":"user","content":query}],},
                            {"configurable":{"thread_id":"1"}},
                            stream_mode="messages")
    ai_container=st.chat_message("ai")
    with ai_container:
        space=st.empty()

        messages=""

        for chunk in response:
            messages= messages+chunk[0].content
            space.write(messages)
    
        st.session_state.messages.append({"role": "assistant", "content": messages})
        st.chat_message("ai").markdown(messages)