"""Shared API call logic, retry, and JSON extraction."""

import json
import re
import time
import os

import anthropic


client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env


def load_prompt(name: str, config: dict) -> str:
    """Load a prompt template from prompts/ and fill in config values."""
    prompts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts")
    path = os.path.join(prompts_dir, f"{name}.txt")
    with open(path, "r", encoding="utf-8") as f:
        template = f.read()
    return template.format(**config)


def call_agent(system_prompt: str, user_prompt: str, config: dict) -> str:
    """Send a single message to Claude. Returns the text response."""
    for attempt in range(config["max_retries"]):
        try:
            response = client.messages.create(
                model=config["model"],
                max_tokens=config["max_tokens"],
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return response.content[0].text
        except anthropic.RateLimitError:
            wait = config["retry_delay_seconds"] * (2 ** attempt)
            print(f"  Rate limited, waiting {wait}s...")
            time.sleep(wait)
        except anthropic.APIError as e:
            if attempt == config["max_retries"] - 1:
                raise
            print(f"  API error: {e}, retrying...")
            time.sleep(config["retry_delay_seconds"])
    raise RuntimeError("Max retries exceeded")


def extract_json(text: str):
    """Extract JSON from a response that may contain markdown fences."""
    # Try markdown fence first
    match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    # Try plain fence
    match = re.search(r"```\s*([\[{].*?)\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    # Find first [ or {
    for i, ch in enumerate(text):
        if ch in "[{":
            try:
                return json.loads(text[i:])
            except json.JSONDecodeError:
                continue
    raise ValueError(f"No valid JSON found in response:\n{text[:500]}")
