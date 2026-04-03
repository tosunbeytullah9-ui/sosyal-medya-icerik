"""Step 4: Viral Analyzer Agent — scores posts on virality metrics."""

import json
from .base import call_agent, extract_json, load_prompt


def analyze(config: dict, posts: list[dict]) -> list[dict]:
    """Score each post on hook strength, clarity, virality, shareability, save potential."""
    system_prompt = load_prompt("analyzer", config)
    user_prompt = json.dumps(posts, indent=2, ensure_ascii=False)

    response = call_agent(system_prompt, user_prompt, config)
    scores = extract_json(response)

    if not isinstance(scores, list) or len(scores) != len(posts):
        print(f"  Warning: Expected {len(posts)} scores, got {len(scores) if isinstance(scores, list) else 'non-list'}")

    return scores
