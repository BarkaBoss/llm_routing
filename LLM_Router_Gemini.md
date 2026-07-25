# Prompt Router with Gemini 2.5 Flash & Gemini 2.5 Pro

## Learning Objectives

- Understand AI prompt routing
- Build a prompt classifier using Gemini 2.5 Flash
- Use structured JSON responses with Pydantic
- Implement model routing between Gemini Flash and Gemini Pro
- Handle API failures gracefully

---

# 1. Introduction

Large Language Models have different strengths.

| Model            | Best For |
|------------------|---|
| Gemini 3.5 Flash | Fast responses, summaries, translations, simple Q&A |
| Gemini 3.1 Pro   | Coding, reasoning, architecture, debugging |

```text
User Prompt
      │
      ▼
Gemini Flash/Open Model Router
      │
      ▼
Is it SIMPLE or COMPLEX?
      │
 ┌────┴─────┐
 ▼          ▼
Flash      Pro
```

# 2. Project Structure

```text
prompt_router/
│
├── app.py
└── .env
```

# 3. Install Required Packages

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

```bash
pip install google-genai pydantic
pip install python-dotenv
```

# 4. Import Required Libraries

```python
import os
from dotenv import load_dotenv
import logging
from enum import Enum
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from google.genai.errors import APIError
```

Explanation:

- `os` – environment variables
- `logging` – application logging
- `Enum` – fixed values
- `Pydantic` – structured JSON validation
- `google.genai` – Gemini SDK

# 5. Configure Logging and load API key from .env file
```python
load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s - %(message)s"
)
```

# 6. Initialize the Gemini Client

```python
client = genai.Client()
```

Set your API key before running.
- Get your API key from [Google AI Studio](https://aistudio.google.com/api-keys)
- Create a .env file
- Add `GEMINI_API_KEY=<your-api-key>`

# 7. Create Structured Schemas

```python
class PromptDifficulty(str, Enum):
    SIMPLE = "SIMPLE"
    COMPLEX = "COMPLEX"
```

```python
class RouterDecision(BaseModel):
    difficulty: PromptDifficulty = Field(
        description="Categorize as SIMPLE or COMPLEX."
    )
    reasoning: str = Field(
        description="Short explanation."
    )
```

# 8. Router System Instruction

```python
ROUTER_SYSTEM_INSTRUCTION = \"\"\"
You are an ultra-fast API request classifier...
Classify requests as SIMPLE or COMPLEX.
\"\"\"
```

# 9. Prompt Evaluator

```python
def evaluate_prompt_difficulty(user_prompt: str) -> RouterDecision:
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=ROUTER_SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=RouterDecision,
                temperature=0.0,
            ),
        )
        return response.parsed

    except APIError as e:
        logging.warning(f"API Error: {e}")
        return RouterDecision(
            difficulty=PromptDifficulty.SIMPLE,
            reasoning="Fallback due to API error",
        )

    except Exception as e:
        logging.error(f"Unexpected Error: {e}")
        return RouterDecision(
            difficulty=PromptDifficulty.SIMPLE,
            reasoning="Fallback due to unexpected error",
        )
```

# 10. Main Request Processor

```python
def process_user_request(user_prompt: str) -> str:
    logging.info("Analyzing prompt complexity...")

    decision = evaluate_prompt_difficulty(user_prompt)

    if decision.difficulty == PromptDifficulty.SIMPLE:
        target_model = "gemini-3.5-flash"
    else:
        target_model = "gemini-3.1-pro-preview"

    final_response = client.models.generate_content(
        model=target_model,
        contents=user_prompt,
    )

    return final_response.text
```

# 11. Example Usage

```python
if __name__ == "__main__":
    simple_prompt = "Give me a one paragraph summary of how photosynthesis works."
    print(process_user_request(simple_prompt))

    complex_prompt = (
        "Design a PostgreSQL database schema for an e-commerce platform "
        "and generate SQL."
    )
    print(process_user_request(complex_prompt))
```

# Summary

You built an AI prompt router that:

- Classifies prompts using Gemini 3.5 Flash or Open Models
- Uses Pydantic structured outputs
- Routes simple requests to Flash
- Routes complex requests to Gemini 3.1 Pro
- Includes logging and fallback error handling
