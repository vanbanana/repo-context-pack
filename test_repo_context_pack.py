import json
import tempfile
import unittest
from pathlib import Path

from repo_context_pack import build_pack, format_markdown, is_repo


class RepoContextPackTest(unittest.TestCase):
    def test_build_pack_basic(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo1 = root / "r1"
            repo2 = root / "r2"
            for r in (repo1, repo2):
                (r / ".git").mkdir(parents=True)
                (r / "src").mkdir(parents=True)
            (repo1 / "src" / "a.py").write_text("print('x')\n", encoding="utf-8")
            (repo2 / "src" / "b.ts").write_text("export const x = 1\n", encoding="utf-8")

            self.assertTrue(is_repo(repo1))
            pack = build_pack([repo1, repo2], max_files=100)
            self.assertEqual(pack["repo_count"], 2)
            self.assertEqual(len(pack["repos"]), 2)

            md = format_markdown(pack)
            self.assertIn("# Repo Context Pack", md)

            dumped = json.dumps(pack, ensure_ascii=False)
            self.assertIn("r1", dumped)
            self.assertIn("r2", dumped)


if __name__ == "__main__":
    unittest.main()
