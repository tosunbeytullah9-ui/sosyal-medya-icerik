"""Step 1: Research Agent — generates content ideas."""

import json
from .base import call_agent, extract_json, load_prompt


def research(config: dict, existing_topics: list[str]) -> list[dict]:
    """Generate content ideas, avoiding topics already covered."""
    system_prompt = load_prompt("research", config)

    user_prompt = "Generate fresh content ideas."
    if existing_topics:
        user_prompt += (
            "\n\nAVOID these topics (already covered):\n"
            + "\n".join(f"- {t}" for t in existing_topics)
        )

    response = call_agent(system_prompt, user_prompt, config)
    ideas = extract_json(response)

    if not isinstance(ideas, list) or len(ideas) == 0:
        raise ValueError(f"Expected list of ideas, got: {type(ideas)}")

    return ideas
