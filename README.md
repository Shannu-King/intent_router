# AI Intent Router

An intelligent context-aware prompt router built in Python that systematically channels user queries to specialized AI experts.

## Overview
This service adopts a powerful System Design concept common in LLM application scaffolding known as **Prompt Routing**. Instead of handling all user inputs with a large, error-prone monolith prompt, it divides and conquers:
1. **Classifier**: Emits a lightweight LLM call to structurally identify the nature of the prompt.
2. **Router**: Queries an "expert persona" LLM initialized conditionally based on that intent label. 

This enables drastically improved domain-specific behaviors across categories like Development (`code`), Data Analysis (`data`), and Human Verification (`writing`).

## Features
- JSON-ensured Classifier Schema structure (`{"intent": "X", "confidence": Y }`)
- Safe "Unclear" conversational fallback boundaries when parsing errors or low confidences occur.
- Detailed JSON Line Observability Logging built-in.
- Strictly decoupled Persona Prompt Configuration (`prompts.json` config map).

## Project Setup

### 1. Requirements
Ensure you have either **Docker and Docker Compose** installed *or* a local setup of **Python 3.9+**. 

### 2. Configure Environment Options 
Copy the default environment variable template to a real `.env` file containing your active API credentials.
```bash
cp .env.example .env
```
Inside `.env`, populate:
```ini
OPENAI_API_KEY=sk-your-real-api-token-here
```

### 3. Usage with Containerization (Recommended)
You can build and rapidly execute the application entirely out of a Docker instance via docker-compose:
```bash
docker-compose up --build
```
This builds the service securely, runs the script processing the target test arrays, propagates the output out to the bound runtime terminal, and syncs safely to the local `route_log.jsonl` output folder via the Compose Volume. 

### 4. Running Locally / Native Python 
To run natively without containers, fetch standard dependencies matching the repository tree bounds and execute via CLI:
```bash
pip install -r requirements.txt
python router.py
```

## Repository Structure 
- `router.py`: Main engine encompassing API wrapper constraints and routing conditional.
- `prompts.json`: The externalized list of system personas to mount on prompt hits. 
- `route_log.jsonl`: The appended observability logs tracking confidence and resolution times.
- `Dockerfile` / `docker-compose.yml`: Infrastructure abstractions to compile the system securely.
- `.env.example`: Secure template parameterizing API references gracefully.
