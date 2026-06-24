import json
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class VideoStructureTests(unittest.TestCase):
    def test_episode_001_is_registered_with_render_command_and_link_slot(self):
        index_path = PROJECT_ROOT / "videos" / "video_index.json"

        index = json.loads(index_path.read_text(encoding="utf-8"))
        episode = index["episodes"][0]

        self.assertEqual(episode["id"], "001")
        self.assertEqual(episode["slug"], "quantum-linear-algebra")
        self.assertEqual(episode["scene"], "QuantumLinearAlgebraIntro")
        self.assertIn("youtube_url", episode)
        self.assertTrue(episode["render_command"].startswith("manim "))

    def test_episode_001_has_script_readme_and_scene(self):
        episode_dir = PROJECT_ROOT / "videos" / "001_quantum_linear_algebra"

        self.assertTrue((episode_dir / "script.md").exists())
        self.assertTrue((episode_dir / "README.md").exists())
        scene_path = episode_dir / "scene.py"
        self.assertTrue(scene_path.exists())
        self.assertIn("class QuantumLinearAlgebraIntro", scene_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
