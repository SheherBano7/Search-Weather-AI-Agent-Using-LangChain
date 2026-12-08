# Single AI Agent with LangChain

A beginner project: one LLM "brain" plus two tools, run from the terminal.

- **Weather tool:** live weather from OpenWeatherMap
- **Search tool:** web search via Tavily
- **LLM:** Groq (`openai/gpt-oss-20b`), with OpenRouter as an alternative

## How it works

An agent is a loop around an LLM: it **reasons**, **requests a tool**, **observes** the result, and repeats until it can answer. The LLM never runs your code. It only asks, and `AgentExecutor` runs the tool and feeds the result back.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
python -m pip install langchain langchain-openai langchain-groq langchain-community \
    langchain-classic tavily-python python-dotenv requests langsmith
```

Create a `.env` file in the project folder:

```env
MODEL_PROVIDER=groq
GROQ_API_KEY=your_key
OPENWEATHER_API_KEY=your_key
TAVILY_API_KEY=your_key
```

Get keys from [Groq](https://console.groq.com), [OpenWeatherMap](https://openweathermap.org) (new keys can take up to a few hours to activate) and [Tavily](https://tavily.com).

## Run

```bash
python Single_AI_Agent.py
```

If imports fail, call the venv's Python directly: `./venv/bin/python Single_AI_Agent.py`

Try: *"What's the weather in Islamabad?"*, *"Who won the latest Nobel Prize in Physics?"*, *"What is the capital of France?"* (no tool needed).

## Key concepts

- **`@tool` + docstring:** the docstring is the tool's description. The LLM chooses tools from it alone, and a missing one raises an error.
- **Tool calling vs ReAct:** this project uses `create_tool_calling_agent`. The older ReAct agent fails with `Tool choice is none, but model called a tool` on `gpt-oss` models.
- **`temperature=0`, `max_iterations=5`, `handle_parsing_errors=True`:** keep the agent consistent and stop runaway loops.

## Common errors

| Error | Fix |
|---|---|
| `ModuleNotFoundError` | A different Python is running the script. Use `./venv/bin/python`, and select the venv in your editor |
| `404 model_not_found` | Model was retired. List current ones at `https://api.groq.com/openai/v1/models` |
| `401` from weather API | Key wrong or not active yet |
| `ImportError: cannot import name` | LangChain version change. Check `python -m pip list` |
| Git push fails (HTTP 400) | `venv/` was committed. Add it to `.gitignore` and recommit |

## Security

Never commit secrets or environments. Use this `.gitignore`:

```
.env
venv/
.venv/
__pycache__/
.DS_Store
```

If a key was ever committed, revoke it and create a new one.

## Limitations and next steps

No memory between questions, one search result, Celsius only. Next: add memory, add more tools, build a Streamlit chat interface.
