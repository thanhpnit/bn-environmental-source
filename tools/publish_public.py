#!/usr/bin/env python3
"""Build the production bundle and publish dist/ to the public GitHub Pages repo.

The public repo is a generated mirror: it only ever contains the contents of
dist/ (minified HTML/CSS/JS and public assets). Source templates, tools and
content files are never pushed there.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = "thanhpnit"
PUBLIC_REPO = "bn-environmental-web"
PUBLIC_URL = f"https://github.com/{OWNER}/{PUBLIC_REPO}.git"
PAGES_URL = f"https://{OWNER}.github.io/{PUBLIC_REPO}/"


def run(cmd: list[str], cwd: Path | None = None, capture: bool = False) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=cwd or ROOT, text=True, capture_output=capture)
    if proc.returncode != 0:
        if capture and proc.stderr:
            print(proc.stderr.strip(), file=sys.stderr)
        sys.exit(f"command failed: {' '.join(cmd)}")
    return proc


def main() -> None:
    print("1/3 rebuilding site and production bundle…")
    run([sys.executable, "tools/build.py"])
    run([sys.executable, "tools/build_dist.py"])

    print("2/3 preparing public mirror…")
    with tempfile.TemporaryDirectory(prefix="bn-public-") as tmp:
        target = Path(tmp) / "site"
        clone = subprocess.run(
            ["git", "clone", "--depth", "1", PUBLIC_URL, str(target)],
            cwd=ROOT, text=True, capture_output=True,
        )
        if clone.returncode != 0:
            target.mkdir(parents=True)
            run(["git", "init", "-b", "main"], cwd=target)
            run(["git", "remote", "add", "origin", PUBLIC_URL], cwd=target)

        for item in target.iterdir():
            if item.name == ".git":
                continue
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()

        for item in (ROOT / "dist").iterdir():
            dest = target / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)

        run(["git", "add", "-A"], cwd=target)
        status = run(["git", "status", "--porcelain"], cwd=target, capture=True).stdout.strip()
        if status:
            print("3/3 pushing public site…")
            run(
                [
                    "git", "-c", "user.name=thanhpnit",
                    "-c", "user.email=thanhpnit@users.noreply.github.com",
                    "commit", "-m", "Update production site",
                ],
                cwd=target,
            )
            run(["git", "push", "origin", "HEAD:main"], cwd=target)
        else:
            print("public site is already up to date.")

    print(f"Published: {PAGES_URL}")


if __name__ == "__main__":
    main()
