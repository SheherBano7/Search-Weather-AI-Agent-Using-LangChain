import os
import requests
import certifi
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain_classic.agents import create_tool_calling_agent,create_react_agent, AgentExecutor
from langchain_community.tools.tavily_search import TavilySearchResults
from langsmith import Client
from langchain_core.prompts import ChatPromptTemplate
import streamlit as st

os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()

MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "groq")
OPENWEATHER_API_KEY = os.getenv("OPEN_WEATHER_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
OPEN_ROUTER_API_KEY = os.getenv("OPEN_ROUTER_API_KEY")

#streamlit page config

st.set_page_config(
    page_title = "Agentic AI Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Agentic AI Assistant")
st.markdown("Search + Weather AI Agent using LangChain")

def get_llm():
    if MODEL_PROVIDER == "groq":
        return ChatGroq(model="openai/gpt-oss-20b", temperature=0)
    elif MODEL_PROVIDER == "open_router":
        return ChatOpenAI(
            model="nvidia/nemotron-3.5-lightning:free",
            api_key=OPEN_ROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1/",
            temperature=0,
        )
    else:
        raise ValueError(f"Unknown MODEL_PROVIDER:{MODEL_PROVIDER}")

@tool
def get_weather_info(city:str):
    """Fetch current weather information for a city. Input should be just the city name."""
    try:
        res=requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"},
            timeout=10,
        )
        res.raise_for_status()
        data=res.json()
        return(
            f"City:{city}\n"
            f"Temperature:{data['main']['temp']}°C\n"
            f"Feels like: {data['main']['feels_like']}°C\n"
            f"Humidity: {data['main']['humidity']}%"
        )
    except Exception as e:
        return f"Error fetching weather for{city}:{e}"

search_tool = TavilySearchResults(max_results=2)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use the tools when you need current information."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

tools = [search_tool, get_weather_info]
llm = get_llm()
agent = create_tool_calling_agent(llm=llm,
                           tools=tools,
                           prompt=prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=5,
)

#UI Input

user_query = st.text_input(
    "Enter your query:",
    placeholder="Example: Find the capital of Pakistan and current weather"
)

#run agent
if st.button("Run Agent"):
    if user_query:
        with st.spinner("Agent is thinking..."):
            try:
                response = agent_executor.invoke({"input":user_query})
                st.success("Response Generated")

                st.markdown("## Final Response")
                st.write(response["output"])
            except Exception as e:
                st.error(f"Error:{str(e)}")
    else:
        st.warning("Please enter a query")