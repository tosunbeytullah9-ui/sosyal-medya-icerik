#!/usr/bin/env python3
"""Instagram carousel content generation pipeline.

Usage:
    python generate_content.py                  # Generate 5 posts (default)
    python generate_content.py --num-posts 3    # Generate 3 posts
    python generate_content.py --dry-run        # Research step only
"""

import argparse
import json
import os
import sys
from datetime import datetime

import yaml

from agents.research import research
from agents.content import create_content
from agents.enhancer import enhance
from agents.analyzer import analyze
from agents.hook_rewriter import rewrite_hooks


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_existing_posts(filepath: str) -> list:
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_posts(posts: list, config: dict):
    """Append new posts to main file and optionally write dated copy."""
    filepath = config["output_file"]
    existing = load_existing_posts(filepath)
    existing.extend(posts)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(posts)} new posts to {filepath} (total: {len(existing)})")

    if config.get("dated_output"):
        os.makedirs("output", exist_ok=True)
        dated = f"output/{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.json"
        with open(dated, "w", encoding="utf-8") as f:
            json.dump(posts, f, indent=2, ensure_ascii=False)
        print(f"Dated copy saved to {dated}")


def run_pipeline(config: dict):
    existing = load_existing_posts(config["output_file"])
    existing_topics = [p["slides"][0] for p in existing if p.get("slides")]

    # Step 1: Research
    print("\n[1/5] Research Agent — generating ideas...")
    ideas = research(config, existing_topics)
    print(f"  Generated {len(ideas)} ideas")
    for i, idea in enumerate(ideas):
        print(f"  {i+1}. {idea.get('hook', idea.get('topic', 'N/A'))}")

    # Step 2: Content creation
    print("\n[2/5] Content Agent — creating carousels...")
    posts = create_content(config, ideas)
    print(f"  Created {len(posts)} posts")

    # Step 3: Voice enhancement
    print("\n[3/5] Enhancer Agent — injecting personal voice...")
    posts = enhance(config, posts)
    print(f"  Enhanced {len(posts)} posts")

    # Step 4: Viral analysis
    print("\n[4/5] Viral Analyzer — scoring posts...")
    scores = analyze(config, posts)
    for i, s in enumerate(scores):
        score = s.get("overall_score", "?")
        print(f"  Post {i+1}: {score}/100 — {s.get('feedback', '')[:80]}")

    # Step 5: Hook rewriting (conditional)
    threshold = config["score_threshold"]
    low_scoring = [i for i, s in enumerate(scores) if s.get("overall_score", 0) < threshold]

    if low_scoring:
        print(f"\n[5/5] Hook Rewriter — rewriting {len(low_scoring)} hooks (below {threshold})...")
        for attempt in range(config.get("max_hook_rewrites", 2)):
            posts = rewrite_hooks(config, posts, scores)
            print(f"  Re-scoring after rewrite {attempt + 1}...")
            scores = analyze(config, posts)
            low_scoring = [i for i, s in enumerate(scores) if s.get("overall_score", 0) < threshold]
            if not low_scoring:
                break
    else:
        print(f"\n[5/5] Hook Rewriter — all posts above {threshold}, skipping")

    # Merge scores into posts
    for post, score in zip(posts, scores):
        post["score"] = score.get("overall_score", 0)

    # Save
    save_posts(posts, config)

    print("\n--- Pipeline complete ---")
    return posts


def main():
    parser = argparse.ArgumentParser(description="Generate Instagram carousel content")
    parser.add_argument("--config", default="config.yaml", help="Path to config file")
    parser.add_argument("--num-posts", type=int, help="Override number of posts to generate")
    parser.add_argument("--dry-run", action="store_true", help="Run research step only, print ideas")
    args = parser.parse_args()

    config = load_config(args.config)

    if args.num_posts:
        config["num_posts"] = args.num_posts

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is not set.")
        print("Set it with: export ANTHROPIC_API_KEY='sk-ant-...'")
        sys.exit(1)

    if args.dry_run:
        existing = load_existing_posts(config["output_file"])
        existing_topics = [p["slides"][0] for p in existing if p.get("slides")]
        print("[DRY RUN] Research Agent only\n")
        ideas = research(config, existing_topics)
        print(json.dumps(ideas, indent=2, ensure_ascii=False))
    else:
        run_pipeline(config)


if __name__ == "__main__":
    main()
