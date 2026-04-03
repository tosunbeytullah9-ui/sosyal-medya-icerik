"""Step 3: Enhancer Agent — injects personal athlete voice."""

import json
from .base import call_agent, extract_json, load_prompt


def enhance(config: dict, posts: list[dict]) -> list[dict]:
    """Add personal athlete experience to carousel posts."""
    system_prompt = load_prompt("enhancer", config)
    user_prompt = json.dumps(posts, indent=2, ensure_ascii=False)

    response = call_agent(system_prompt, user_prompt, config)
    enhanced = extract_json(response)

    if not isinstance(enhanced, list) or len(enhanced) != len(posts):
        print(f"  Warning: Expected {len(posts)} enhanced posts, got {len(enhanced) if isinstance(enhanced, list) else 'non-list'}")

    return enhanced
