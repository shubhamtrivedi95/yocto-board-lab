from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from boardfarm.sem_version import image_version, VersionError


def semver_precedence(version):
    core, separator, prerelease = version.split("+", 1)[0].partition("-")
    identifiers = tuple(
        (0, int(part)) if part.isdigit() else (1, part)
        for part in prerelease.split(".")
    ) if separator else ()
    return tuple(map(int, core.split("."))), not separator, identifiers


class ImageVersionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.commit("initial")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.repo), *args], stderr=subprocess.PIPE, text=True
        ).strip()

    def commit(self, message):
        self.git("commit", "--allow-empty", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def test_release_and_development_versions(self):
        self.git("tag", "-a", "v0.0.1", "-m", "release")
        initial = self.git("rev-parse", "HEAD")
        self.assertEqual(image_version(str(self.repo)), "0.0.1+g" + initial[:8])

        first = self.commit("first")
        self.assertEqual(image_version(str(self.repo)), "0.0.2-dev.1+g" + first[:8])
        second = self.commit("second")
        self.assertEqual(image_version(str(self.repo)), "0.0.2-dev.2+g" + second[:8])
        self.git("tag", "v0.1.0")
        self.assertEqual(image_version(str(self.repo)), "0.1.0+g" + second[:8])
        next_commit = self.commit("next")
        self.assertEqual(image_version(str(self.repo)), "0.1.1-dev.1+g" + next_commit[:8])

    def test_dirty_changes_are_marked_without_changing_precedence(self):
        self.git("tag", "v1.0.0")
        clean = image_version(str(self.repo))
        (self.repo / "untracked").write_text("new")
        self.assertEqual(image_version(str(self.repo)), clean + ".dirty")
        self.git("add", "untracked")
        self.assertEqual(image_version(str(self.repo)), clean + ".dirty")

    def test_candidate_lifecycle_and_same_commit_promotion(self):
        self.git("tag", "v0.0.1")
        versions = [image_version(str(self.repo))]
        self.commit("development")
        versions.append(image_version(str(self.repo)))
        self.commit("first candidate")
        self.git("tag", "-a", "v0.0.2-rc.1", "-m", "candidate")
        candidate = image_version(str(self.repo))
        self.assertEqual(candidate, "0.0.2-rc.1+g" + self.git("rev-parse", "HEAD")[:8])
        versions.append(candidate)
        self.commit("after candidate")
        between = image_version(str(self.repo))
        self.assertEqual(between, "0.0.2-rc.1.dev.1+g" + self.git("rev-parse", "HEAD")[:8])
        versions.append(between)
        self.commit("next candidate")
        self.git("tag", "v0.0.2-rc.2")
        versions.append(image_version(str(self.repo)))
        self.git("tag", "v0.0.2")
        promoted = image_version(str(self.repo))
        self.assertEqual(promoted, "0.0.2+g" + self.git("rev-parse", "HEAD")[:8])
        versions.append(promoted)
        self.commit("next release")
        self.assertTrue(image_version(str(self.repo)).startswith("0.0.3-dev.1+"))
        versions.append(image_version(str(self.repo)))
        self.assertEqual(sorted(versions, key=semver_precedence), versions)
        self.assertEqual(len(set(map(semver_precedence, versions))), len(versions))

    def test_candidate_without_stable_release_and_numeric_order(self):
        self.git("tag", "v1.0.0-rc.9")
        candidate = image_version(str(self.repo))
        self.assertTrue(candidate.startswith("1.0.0-rc.9+"))
        self.commit("next candidate")
        between = image_version(str(self.repo))
        self.assertTrue(between.startswith("1.0.0-rc.9.dev.1+"))
        self.git("tag", "v1.0.0-rc.10")
        next_candidate = image_version(str(self.repo))
        self.assertTrue(next_candidate.startswith("1.0.0-rc.10+"))
        self.assertLess(semver_precedence(candidate), semver_precedence(between))
        self.assertLess(semver_precedence(between), semver_precedence(next_candidate))

    def test_candidate_after_final_release_cannot_go_backwards(self):
        self.git("tag", "v1.0.0")
        self.commit("late candidate")
        self.git("tag", "v1.0.0-rc.1")
        with self.assertRaisesRegex(VersionError, "does not increase"):
            image_version(str(self.repo))

    def test_merge_uses_highest_reachable_candidate(self):
        self.git("tag", "v1.0.0-rc.1")
        self.git("checkout", "-qb", "side")
        self.commit("side candidate")
        self.git("tag", "v1.0.0-rc.9")
        self.git("checkout", "-q", "-")
        self.commit("main candidate")
        self.git("tag", "v1.0.0-rc.10")
        self.commit("main development")
        self.assertTrue(image_version(str(self.repo)).startswith("1.0.0-rc.10.dev.1+"))
        self.git("merge", "--no-ff", "-qm", "merge", "side")
        self.assertTrue(image_version(str(self.repo)).startswith("1.0.0-rc.10.dev.3+"))

    def test_rejects_backwards_candidates_and_incompatible_same_commit_tags(self):
        self.git("tag", "v1.0.0-rc.2")
        self.commit("older candidate")
        self.git("tag", "v1.0.0-rc.1")
        with self.assertRaisesRegex(VersionError, "does not increase"):
            image_version(str(self.repo))
        self.git("tag", "-d", "v1.0.0-rc.1")
        self.git("tag", "v1.1.0-rc.1")
        self.git("tag", "v1.1.0-rc.2")
        with self.assertRaisesRegex(VersionError, "multiple release tags"):
            image_version(str(self.repo))

    def test_merged_branch_release_tag_is_used(self):
        self.git("tag", "v1.0.0")
        self.git("checkout", "-qb", "side")
        self.commit("side")
        self.git("tag", "v9.0.0")
        self.git("checkout", "-q", "-")
        self.commit("main")
        self.git("merge", "--no-ff", "-qm", "merge", "side")
        self.assertEqual(image_version(str(self.repo)), "9.0.1-dev.2+g" + self.git("rev-parse", "HEAD")[:8])

    def test_merge_of_older_release_does_not_lower_version(self):
        self.git("tag", "v1.0.0")
        self.git("checkout", "-qb", "side")
        self.commit("side")
        self.git("tag", "v1.1.0")
        self.git("checkout", "-q", "-")
        self.commit("main")
        self.git("tag", "v2.0.0")
        self.commit("main development")
        self.assertTrue(image_version(str(self.repo)).startswith("2.0.1-dev.1+"))
        self.git("merge", "--no-ff", "-qm", "merge", "side")
        self.assertTrue(image_version(str(self.repo)).startswith("2.0.1-dev.3+"))

    def test_rejects_non_increasing_and_multiple_release_tags(self):
        self.git("tag", "v1.1.0")
        self.commit("next")
        self.git("tag", "v1.0.0")
        with self.assertRaisesRegex(VersionError, "does not increase"):
            image_version(str(self.repo))
        self.git("tag", "-d", "v1.0.0")
        self.git("tag", "v2.0.0")
        self.git("tag", "v3.0.0")
        with self.assertRaisesRegex(VersionError, "multiple release tags"):
            image_version(str(self.repo))

    def test_missing_release_and_shallow_history_fail(self):
        self.git("tag", "v01.0.0")
        self.git("tag", "v1.0.0-rc.01")
        with self.assertRaisesRegex(VersionError, "no reachable vMAJOR"):
            image_version(str(self.repo))
        self.git("tag", "v1.0.0")
        self.commit("next")
        with tempfile.TemporaryDirectory() as clone_dir:
            shallow = Path(clone_dir) / "shallow"
            subprocess.run(
                ["git", "clone", "-q", "--depth", "1", self.repo.as_uri(), str(shallow)],
                check=True,
            )
            with self.assertRaisesRegex(VersionError, "complete Git history"):
                image_version(str(shallow))


if __name__ == "__main__":
    unittest.main()
