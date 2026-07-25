import os
from dotenv import load_dotenv
import logging
from enum import Enum
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()
# Configure basic logging to see the router in action
logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

# Initialize the Gemini Client
# Assumes GEMINI_API_KEY is set in your environment variables
client = genai.Client()


class PromptDifficulty(str, Enum):
    SIMPLE = "SIMPLE"
    COMPLEX = "COMPLEX"


class RouterDecision(BaseModel):
    difficulty: PromptDifficulty = Field(
        description="Categorize as 'SIMPLE' (summaries, translation, basic facts, simple text cleanup) or 'COMPLEX' (coding, multi-step math, architectural design, deep reasoning, debugging)."
    )
    reasoning: str = Field(
        description="A concise 1-sentence explanation for the classification."
    )


ROUTER_SYSTEM_INSTRUCTION = """
You are an ultra-fast API request classifier for an AI system.
Your job is to analyze incoming user prompts and route them based on required model capabilities:

1. Classify as 'SIMPLE' if the task involves basic retrieval, simple formatting, content summaries, translations, or simple Q&A.
2. Classify as 'COMPLEX' if the task involves writing or refactoring code, multi-step logic/math, complex architectural design, subtle edge-case reasoning, or handling ambiguous multi-part instructions.

Be concise and deterministic.
"""


def evaluate_prompt_difficulty(user_prompt: str) -> RouterDecision:
    """
    Evaluates prompt difficulty using Gemini 2.5 Flash.
    Includes fallback logic to default to SIMPLE if the routing call fails.
    """
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=ROUTER_SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=RouterDecision,
                temperature=0.0,  # Zero temperature for consistent categorization
            ),
        )
        return response.parsed

    except APIError as e:
        logging.warning(f"API Error during routing: {e}. Defaulting to SIMPLE.")
        return RouterDecision(difficulty=PromptDifficulty.SIMPLE, reasoning="Fallback due to API error")
    except Exception as e:
        logging.error(f"Unexpected error during routing: {e}. Defaulting to SIMPLE.")
        return RouterDecision(difficulty=PromptDifficulty.SIMPLE, reasoning="Fallback due to unexpected error")


def process_user_request(user_prompt: str) -> str:
    """
    Main entry point for processing a user's prompt.
    Routes to the appropriate model based on classification.
    """
    logging.info("Analyzing prompt complexity...")

    # Step 1: Fast classification
    decision = evaluate_prompt_difficulty(user_prompt)
    logging.info(f"Routing Decision: {decision.difficulty.value} | Reason: {decision.reasoning}")

    # Step 2: Model Routing Branch
    if decision.difficulty == PromptDifficulty.SIMPLE:
        target_model = "gemini-3.5-flash"
    else:
        target_model = "gemini-3.1-pro-preview"

    logging.info(f"Executing payload with: {target_model}")

    # Step 3: Execute full payload with selected model
    try:
        final_response = client.models.generate_content(
            model=target_model,
            contents=user_prompt,
        )
        return final_response.text
    except Exception as e:
        logging.error(f"Failed to generate final response with {target_model}: {e}")
        return "An error occurred while processing your request."


if __name__ == "__main__":
    # Test 1: A simple prompt
    simple_prompt = "Give me a one paragraph summary of how photosynthesis works."
    print("\n--- Testing Simple Prompt ---")
    answer_1 = process_user_request(simple_prompt)
    print(f"\nFinal Output:\n{answer_1}\n")
    print("-" * 40)

    # Test 2: A complex prompt
    complex_prompt = "Design a database schema in PostgreSQL for an e-commerce platform handling inventory, user carts, and checkout, then write the raw SQL commands to create the tables."
    print("\n--- Testing Complex Prompt ---")
    answer_2 = process_user_request(complex_prompt)
    print(f"\nFinal Output:\n{answer_2}\n")