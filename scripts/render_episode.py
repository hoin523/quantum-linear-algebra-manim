from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUALITY_FLAGS = {
    "low": "-pql",
    "medium": "-pqm",
    "high": "-pqh",
    "fourk": "-pqk",
}


def load_episode(episode_id: str) -> dict:
    index_path = PROJECT_ROOT / "videos" / "video_index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    for episode in index["episodes"]:
        if episode["id"] == episode_id:
            return episode
    raise SystemExit(f"Unknown episode id: {episode_id}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a registered Manim episode.")
    parser.add_argument("episode_id", help="Episode id, for example 001")
    parser.add_argument(
        "--quality",
        choices=sorted(QUALITY_FLAGS),
        default="low",
        help="Manim quality preset",
    )
    args = parser.parse_args()

    episode = load_episode(args.episode_id)
    scene_path = PROJECT_ROOT / episode["scene_file"]
    local_manim = Path(sys.executable).with_name("manim")
    manim = str(local_manim) if local_manim.exists() else "manim"
    command = [
        manim,
        QUALITY_FLAGS[args.quality],
        str(scene_path),
        episode["scene"],
    ]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
