"""ABET Student Outcomes, model settings and API clients shared by the
generation and evaluation scripts."""

import json
import os
import re
import time
from pathlib import Path

OPENAI_MODEL = "gpt-5.5"
CLAUDE_MODEL = "claude-opus-4-7"
GEMINI_MODEL = "gemini-2.5-pro"

ABET_STUDENT_OUTCOMES = """
SO1: An ability to identify, formulate, and solve complex engineering problems by applying principles of engineering, science, and mathematics.

SO2: An ability to apply engineering design to produce solutions that meet specified needs with consideration of public health, safety, and welfare, as well as global, cultural, social, environmental, and economic factors.

SO3: An ability to communicate effectively with a range of audiences.

SO4: An ability to recognize ethical and professional responsibilities in engineering situations and make informed judgments, which must consider the impact of engineering solutions in global, economic, environmental, and societal contexts.

SO5: An ability to function effectively on a team whose members together provide leadership, create a collaborative and inclusive environment, establish goals, plan tasks, and meet objectives.

SO6: An ability to develop and conduct appropriate experimentation, analyze and interpret data, and use engineering judgment to draw conclusions.

SO7: An ability to acquire and apply new knowledge as needed, using appropriate learning strategies.
"""


def ask_openai(prompt: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return client.responses.create(model=OPENAI_MODEL, input=prompt).output_text


def ask_claude(prompt: str) -> str:
    from anthropic import Anthropic

    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=6000,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def ask_gemini(prompt: str, json_output: bool = False, temperature=None,
               max_retries: int = 5) -> str:
    """Gemini call with linear back-off on server errors."""
    from google import genai
    from google.genai import errors

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    config = {}
    if json_output:
        config["response_mime_type"] = "application/json"
    if temperature is not None:
        config["temperature"] = temperature

    for attempt in range(max_retries):
        try:
            return client.models.generate_content(
                model=GEMINI_MODEL, contents=prompt, config=config).text
        except errors.ServerError as exc:
            wait = 20 * (attempt + 1)
            print(f"Gemini server error ({exc}); retrying in {wait} s")
            time.sleep(wait)
    raise RuntimeError("Gemini failed after repeated server errors.")


def extract_json(text: str) -> dict:
    """Parse a JSON object, tolerating extra text around it."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise ValueError("No valid JSON object found in model output.")


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
