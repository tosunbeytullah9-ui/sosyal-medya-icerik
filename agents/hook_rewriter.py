"""Step 5: Hook Rewriter — rewrites hooks for posts scoring below threshold."""

import json
from .base import call_agent, extract_json, load_prompt


def rewrite_hooks(config: dict, posts: list[dict], scores: list[dict]) -> list[dict]:
    """Rewrite slide 1 for posts below score threshold. Returns modified posts."""
    threshold = config["score_threshold"]

    # Find posts that need hook rewriting
    low_indices = [
        i for i, s in enumerate(scores)
        if s.get("overall_score", 0) < threshold
    ]

    if not low_indices:
        return posts

    # Build context for the rewriter
    low_posts = []
    for i in low_indices:
        low_posts.append({
            "post_index": i,
            "slides": posts[i]["slides"],
            "feedback": scores[i].get("feedback", ""),
            "score": scores[i].get("overall_score", 0),
        })

    system_prompt = load_prompt("hook_rewriter", config)
    user_prompt = json.dumps(low_posts, indent=2, ensure_ascii=False)

    response = call_agent(system_prompt, user_prompt, config)
    rewrites = extract_json(response)

    # Apply rewrites
    for rewrite in rewrites:
        idx = rewrite["post_index"]
        new_hook = rewrite["new_hook"]
        print(f"  Post {idx+1}: '{posts[idx]['slides'][0]}' → '{new_hook}'")
        posts[idx]["slides"][0] = new_hook

    return posts
