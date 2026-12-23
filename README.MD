
# AI Research Assistant Agent

An AI-powered research assistant built using LangGraph, Groq, and Tavily.

## Features

- Research planning
- Automated web research
- Source collection
- Research summarization
- Claim extraction
- Claim verification
- Conflict and uncertainty analysis
- Human approval and feedback
- Final research report
- In-memory checkpointing with MemorySaver

## Technologies

- Python
- LangGraph
- LangChain
- Groq
- Tavily
- Pydantic

## Installation

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file using `.env.example` as a template.

Add your Groq and Tavily API keys.

## Run

```bash
python -m app.main
```

## Project Structure

```text
app/
  config.py
  schemas.py
  chains.py
  tools.py
  state.py
  nodes.py
  graph.py
  main.py

tests/
data/
.env
.env.example
requirements.txt
README.md
.gitignore
```

## License

MIT
