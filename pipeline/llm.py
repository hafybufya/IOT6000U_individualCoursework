from pathlib import Path
from openai import OpenAI
from pipeline.config import OPENAI_API_KEY, OPENAI_MODEL
PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "system_prompt.md"
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8")

def generate_ai_response(user_message: str) -> str:
    """Call the configured AI provider. Raises an exception on API failure."""
    cleaned = user_message.replace("<<<", "").replace(">>>", "") # stop users faking delimiters
    client = OpenAI(api_key=OPENAI_API_KEY)
    result = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"<<<{cleaned}>>>"},
            ],
        temperature=0.4,
        max_tokens=350,
        )
    return result.choices[0].message.content or (
        "I couldn't create a response just now. Please try again."
        )