"""Step 2: Content Agent — turns ideas into full carousel posts."""

import json
from .base import call_agent, extract_json, load_prompt


def create_content(config: dict, ideas: list[dict]) -> list[dict]:
    """Convert research ideas into complete carousel posts."""
    system_prompt = load_prompt("content", config)
    user_prompt = json.dumps(ideas, indent=2, ensure_ascii=False)

    response = call_agent(system_prompt, user_prompt, config)
    posts = extract_json(response)

    if not isinstance(posts, list):
        raise ValueError(f"Expected list of posts, got: {type(posts)}")

    # Validate structure
    for i, post in enumerate(posts):
        if len(post.get("slides", [])) != config["slides_per_post"]:
            print(f"  Warning: Post {i+1} has {len(post.get('slides', []))} slides, expected {config['slides_per_post']}")
        if len(post.get("hashtags", [])) != config["num_hashtags"]:
            print(f"  Warning: Post {i+1} has {len(post.get('hashtags', []))} hashtags, expected {config['num_hashtags']}")

    return posts
