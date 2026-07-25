import os
from dotenv import load_dotenv
from google import genai

#Load environment variables

load_dotenv()

# Initialize the client.
# It automatically picks up the GEMINI_API_KEY environment variable if set.
client = genai.Client()

model_id = "gemini-3.5-flash"
prompt = "Explain quantum computing in one simple sentence."

count_result = client.models.count_tokens(
    model=model_id,
    contents=prompt
)
print(f"Tokens in prompt: {count_result.total_tokens}")


response = client.models.generate_content(
    model=model_id,
    contents=prompt
)

usage = response.usage_metadata

print("\n--- Usage Metadata ---")
print(f"Input (Prompt) tokens: {usage.prompt_token_count}")
print(f"Output (Response) tokens: {usage.candidates_token_count}")
print(f"Total tokens billed: {usage.total_token_count}")