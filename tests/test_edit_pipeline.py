import json
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))


class EditPipelineTests(unittest.TestCase):
    def test_episode_001_has_documentary_editing_files_registered(self):
        index = json.loads((PROJECT_ROOT / "videos" / "video_index.json").read_text(encoding="utf-8"))
        episode = index["episodes"][0]

        self.assertEqual(episode["id"], "001")
        self.assertEqual(episode["target_runtime_seconds"], 600)
        self.assertTrue((PROJECT_ROOT / episode["shotlist_file"]).exists())
        self.assertTrue((PROJECT_ROOT / episode["edit_plan_file"]).exists())
        self.assertTrue((PROJECT_ROOT / episode["asset_manifest_file"]).exists())

    def test_edit_plan_validates_ten_minute_runtime_and_unique_clip_ids(self):
        from build_rough_cut import load_episode_bundle, validate_edit_plan

        bundle = load_episode_bundle(PROJECT_ROOT, "001")
        summary = validate_edit_plan(bundle.edit_plan)

        self.assertEqual(summary["clip_count"], 18)
        self.assertEqual(summary["total_duration"], 600)
        self.assertEqual(summary["placeholder_count"], 9)

    def test_concat_file_escapes_clip_paths_for_ffmpeg(self):
        from build_rough_cut import write_concat_file

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            clip = tmp_path / "clip with 'quote'.mp4"
            clip.touch()

            concat_file = write_concat_file(tmp_path, [clip])

            self.assertEqual(
                concat_file.read_text(encoding="utf-8").strip(),
                "file 'clip with '\\''quote'\\''.mp4'",
            )

    def test_placeholder_card_image_can_be_created_without_ffmpeg_drawtext(self):
        from build_rough_cut import make_placeholder_card

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            card = make_placeholder_card(
                {
                    "id": "c999",
                    "caption": "AI 러프컷 카드",
                    "source": {"type": "placeholder"},
                },
                tmp_path,
                (640, 360),
            )

            self.assertTrue(card.exists())
            self.assertGreater(card.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
