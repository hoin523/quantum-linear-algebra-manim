from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "exports"
DEFAULT_WORK_DIR = PROJECT_ROOT / "media" / "rough_cut_work"
KOREAN_FONT_CANDIDATES = [
    Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
    Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"),
    Path("/System/Library/Fonts/Supplemental/NotoSansGothic-Regular.ttf"),
]


@dataclass(frozen=True)
class EpisodeBundle:
    episode: dict
    shotlist: dict
    edit_plan: dict
    assets: dict[str, dict]


def load_episode_bundle(project_root: Path, episode_id: str) -> EpisodeBundle:
    index_path = project_root / "videos" / "video_index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    episode = next((item for item in index["episodes"] if item["id"] == episode_id), None)
    if episode is None:
        raise SystemExit(f"Unknown episode id: {episode_id}")

    shotlist = json.loads((project_root / episode["shotlist_file"]).read_text(encoding="utf-8"))
    edit_plan = json.loads((project_root / episode["edit_plan_file"]).read_text(encoding="utf-8"))
    assets = load_assets(project_root / episode["asset_manifest_file"])
    return EpisodeBundle(episode=episode, shotlist=shotlist, edit_plan=edit_plan, assets=assets)


def load_assets(path: Path) -> dict[str, dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return {row["asset_id"]: row for row in rows}


def validate_edit_plan(edit_plan: dict) -> dict:
    clips = edit_plan.get("clips", [])
    if not clips:
        raise ValueError("edit_plan must contain at least one clip.")

    ids = [clip["id"] for clip in clips]
    if len(ids) != len(set(ids)):
        raise ValueError("clip ids must be unique.")

    total_duration = 0
    placeholder_count = 0
    for clip in clips:
        duration = clip.get("duration")
        if not isinstance(duration, int) or duration <= 0:
            raise ValueError(f"{clip.get('id', '<missing id>')} has invalid duration.")
        total_duration += duration
        if clip.get("source", {}).get("type") == "placeholder":
            placeholder_count += 1

    target = edit_plan.get("target_runtime_seconds")
    if target is not None and total_duration != target:
        raise ValueError(f"clip durations sum to {total_duration}, expected {target}.")

    return {
        "clip_count": len(clips),
        "total_duration": total_duration,
        "placeholder_count": placeholder_count,
    }


def ffmpeg_escape_path(path: Path) -> str:
    return str(path).replace("'", "'\\''")


def write_concat_file(work_dir: Path, clip_paths: Sequence[Path]) -> Path:
    concat_file = work_dir / "concat.txt"
    lines = [f"file '{ffmpeg_escape_path(path.relative_to(work_dir))}'" for path in clip_paths]
    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return concat_file


def find_font() -> Path | None:
    return next((path for path in KOREAN_FONT_CANDIDATES if path.exists()), None)


def run(command: Sequence[str], dry_run: bool = False) -> None:
    printable = " ".join(command)
    if dry_run:
        print(printable)
        return
    subprocess.run(command, check=True)


def clip_title(clip: dict) -> str:
    caption = clip.get("caption", "")
    narration = clip.get("narration", "")
    text = caption or narration or clip["id"]
    wrapped = "\n".join(textwrap.wrap(text, width=24))
    return wrapped[:220]


def load_font(size: int):
    from PIL import ImageFont

    for font_path in KOREAN_FONT_CANDIDATES:
        if font_path.exists():
            try:
                return ImageFont.truetype(str(font_path), size)
            except OSError:
                continue
    return ImageFont.load_default()


def make_placeholder_card(clip: dict, work_dir: Path, resolution: tuple[int, int]) -> Path:
    from PIL import Image, ImageDraw

    width, height = resolution
    image = Image.new("RGB", resolution, "#0f172a")
    draw = ImageDraw.Draw(image)

    border_margin = max(28, width // 24)
    draw.rounded_rectangle(
        [border_margin, border_margin, width - border_margin, height - border_margin],
        radius=18,
        outline="#22d3ee",
        width=max(2, width // 640),
    )

    title_font = load_font(max(26, width // 28))
    source_font = load_font(max(16, width // 58))
    caption = clip_title(clip)
    source_type = clip.get("source", {}).get("type", "unknown")
    source_label = f"[{source_type}]"

    title_box = draw.multiline_textbbox((0, 0), caption, font=title_font, spacing=18, align="center")
    title_width = title_box[2] - title_box[0]
    title_height = title_box[3] - title_box[1]
    title_xy = ((width - title_width) / 2, (height - title_height) / 2 - height * 0.04)
    draw.multiline_text(
        title_xy,
        caption,
        font=title_font,
        fill="#e5e7eb",
        spacing=18,
        align="center",
    )

    label_box = draw.textbbox((0, 0), source_label, font=source_font)
    label_width = label_box[2] - label_box[0]
    label_height = label_box[3] - label_box[1]
    label_pad_x = 18
    label_pad_y = 10
    label_x = (width - label_width) / 2
    label_y = title_xy[1] + title_height + height * 0.08
    draw.rounded_rectangle(
        [
            label_x - label_pad_x,
            label_y - label_pad_y,
            label_x + label_width + label_pad_x,
            label_y + label_height + label_pad_y,
        ],
        radius=10,
        fill="#1e293b",
        outline="#334155",
        width=1,
    )
    draw.text((label_x, label_y), source_label, font=source_font, fill="#94a3b8")

    card_path = work_dir / f"{clip['id']}_card.png"
    image.save(card_path)
    return card_path


def make_placeholder_clip(
    clip: dict,
    output_path: Path,
    work_dir: Path,
    resolution: tuple[int, int],
    fps: int,
    dry_run: bool = False,
) -> None:
    card_path = make_placeholder_card(clip, work_dir, resolution)
    command = [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-framerate",
        str(fps),
        "-i",
        str(card_path),
        "-t",
        str(clip["duration"]),
        "-vf",
        f"fps={fps},format=yuv420p",
        "-an",
        str(output_path),
    ]
    run(command, dry_run=dry_run)


def make_video_asset_clip(
    source_path: Path,
    clip: dict,
    output_path: Path,
    resolution: tuple[int, int],
    fps: int,
    dry_run: bool = False,
) -> None:
    width, height = resolution
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},format=yuv420p"
    )
    command = [
        "ffmpeg",
        "-y",
        "-stream_loop",
        "-1",
        "-i",
        str(source_path),
        "-t",
        str(clip["duration"]),
        "-vf",
        vf,
        "-an",
        str(output_path),
    ]
    run(command, dry_run=dry_run)


def resolve_asset_path(bundle: EpisodeBundle, clip: dict, project_root: Path) -> Path | None:
    source = clip.get("source", {})
    asset_id = source.get("asset_id")
    if not asset_id:
        return None

    asset = bundle.assets.get(asset_id)
    if not asset:
        return None

    filename = asset.get("filename", "")
    if not filename:
        return None

    path = project_root / filename
    return path if path.exists() else None


def selected_clips(edit_plan: dict, max_duration: int | None) -> list[dict]:
    clips = []
    total = 0
    for clip in edit_plan["clips"]:
        if max_duration is not None and total >= max_duration:
            break
        next_clip = dict(clip)
        if max_duration is not None and total + next_clip["duration"] > max_duration:
            next_clip["duration"] = max_duration - total
        if next_clip["duration"] > 0:
            clips.append(next_clip)
            total += next_clip["duration"]
    return clips


def build_rough_cut(
    project_root: Path,
    episode_id: str,
    output_path: Path,
    work_dir: Path,
    max_duration: int | None = None,
    dry_run: bool = False,
) -> None:
    bundle = load_episode_bundle(project_root, episode_id)
    validate_edit_plan(bundle.edit_plan)

    resolution = tuple(bundle.edit_plan.get("resolution", [1920, 1080]))
    fps = int(bundle.edit_plan.get("fps", 30))
    clips = selected_clips(bundle.edit_plan, max_duration)

    work_dir.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rendered_clips = []
    for index, clip in enumerate(clips, start=1):
        clip_output = work_dir / f"{index:03d}_{clip['id']}.mp4"
        source_path = resolve_asset_path(bundle, clip, project_root)
        if source_path is not None:
            make_video_asset_clip(source_path, clip, clip_output, resolution, fps, dry_run=dry_run)
        else:
            make_placeholder_clip(clip, clip_output, work_dir, resolution, fps, dry_run=dry_run)
        rendered_clips.append(clip_output)

    concat_file = write_concat_file(work_dir, rendered_clips)
    command = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-c",
        "copy",
        str(output_path),
    ]
    run(command, dry_run=dry_run)


def clean_work_dir(work_dir: Path) -> None:
    if work_dir.exists():
        shutil.rmtree(work_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an AI-assisted documentary rough cut.")
    parser.add_argument("episode_id", help="Episode id, for example 001")
    parser.add_argument("--output", type=Path, default=None, help="Output mp4 path")
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR)
    parser.add_argument("--max-duration", type=int, default=None, help="Limit output seconds for smoke tests")
    parser.add_argument("--dry-run", action="store_true", help="Print ffmpeg commands without running them")
    parser.add_argument("--clean", action="store_true", help="Remove previous rough cut work files first")
    args = parser.parse_args()

    output = args.output or DEFAULT_OUTPUT_DIR / f"{args.episode_id}_rough_cut.mp4"
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    work_dir = args.work_dir if args.work_dir.is_absolute() else PROJECT_ROOT / args.work_dir

    if args.clean:
        clean_work_dir(work_dir)

    build_rough_cut(
        project_root=PROJECT_ROOT,
        episode_id=args.episode_id,
        output_path=output,
        work_dir=work_dir,
        max_duration=args.max_duration,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
