"""Derive image versions from release and release-candidate tags in Git history."""

import re
import subprocess


class VersionError(Exception):
    pass


def image_version(directory):
    def git(*args):
        try:
            return subprocess.check_output(
                ["git", "-C", directory, *args], stderr=subprocess.PIPE, text=True
            ).strip()
        except (OSError, subprocess.CalledProcessError) as exc:
            detail = exc.stderr.strip() if isinstance(exc, subprocess.CalledProcessError) else str(exc)
            raise VersionError("git %s failed: %s" % (" ".join(args), detail)) from exc

    if git("rev-parse", "--is-shallow-repository") != "false":
        raise VersionError("a complete Git history is required; unshallow the repository")

    head = git("rev-parse", "--verify", "HEAD^{commit}")
    tag_pattern = re.compile(
        r"^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
        r"(?:-rc\.(0|[1-9][0-9]*))?$"
    )
    tags_by_commit = {}
    for tag in git("tag", "--merged", "HEAD", "--list", "v*").splitlines():
        match = tag_pattern.fullmatch(tag)
        if match:
            commit = git("rev-parse", "--verify", "refs/tags/%s^{commit}" % tag)
            major, minor, patch, candidate = match.groups()
            version = tuple(map(int, (major, minor, patch)))
            candidate = int(candidate) if candidate is not None else None
            tags_by_commit.setdefault(commit, []).append((tag, version, candidate))

    for commit, tags in tags_by_commit.items():
        if len(tags) > 1 and not (
            len(tags) == 2
            and tags[0][1] == tags[1][1]
            and (tags[0][2] is None) != (tags[1][2] is None)
        ):
            raise VersionError("multiple release tags on commit %s" % commit)

    releases = [(commit, *tag) for commit, tags in tags_by_commit.items() for tag in tags]
    if not releases:
        raise VersionError("no reachable vMAJOR.MINOR.PATCH or vMAJOR.MINOR.PATCH-rc.N tag found")

    releases.sort(key=lambda release: (*release[2], release[3] is None, release[3] or 0))
    for index, (commit, tag, _, _) in enumerate(releases):
        for later_commit, later_tag, _, _ in releases[index + 1:]:
            if commit == later_commit:
                continue
            try:
                result = subprocess.run(
                    ["git", "-C", directory, "merge-base", "--is-ancestor", later_commit, commit],
                    stderr=subprocess.PIPE, text=True, check=False,
                )
            except OSError as exc:
                raise VersionError("git merge-base failed: %s" % exc) from exc
            if result.returncode == 0:
                raise VersionError("release tag %s does not increase from %s" % (tag, later_tag))
            if result.returncode != 1:
                raise VersionError("git merge-base failed: %s" % result.stderr.strip())

    commit, tag, (major, minor, patch), candidate = releases[-1]
    distance = int(git("rev-list", "--count", "%s..HEAD" % commit))
    if candidate is not None:
        version = "%d.%d.%d-rc.%d" % (major, minor, patch, candidate)
        if distance:
            version += ".dev.%d" % distance
    elif distance:
        version = "%d.%d.%d-dev.%d" % (major, minor, patch + 1, distance)
    else:
        version = "%d.%d.%d" % (major, minor, patch)
    version += "+g" + head[:8]
    if git("status", "--porcelain", "--untracked-files=normal"):
        version += ".dirty"
    return version
