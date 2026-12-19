"""Build one poster version: HTML + PPTX from src/content.py, then PDF and PNG via Chrome.

    python3 ksc_poster/poster/build.py v1

Outputs go to ksc_poster/poster/<version>/ together with a copy of src/ (the exact source of that version).
Requires: python-pptx, Google Chrome (macOS), poppler (pdftoppm).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
NAME = "KSC2026_4state_poster"


def chrome(args, profile):
    base = [str(CHROME), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            "--disable-sync", "--disable-background-networking", "--no-pdf-header-footer",
            "--allow-file-access-from-files", "--virtual-time-budget=2000", f"--user-data-dir={profile}"]
    return subprocess.run(base + args, check=True, capture_output=True, text=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("version", help="version folder name, e.g. v1")
    parser.add_argument("--force", action="store_true", help="overwrite an existing version folder")
    parser.add_argument("--allow-overflow", action="store_true")
    args = parser.parse_args()

    out = ROOT / args.version
    if out.exists() and not args.force:
        sys.exit(f"{out} exists. Use a new version name, or --force to rebuild it.")
    out.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(SRC))
    import content
    from engine import to_html, to_pptx

    elements = content.build()
    html_path = out / f"{NAME}_{args.version}.html"
    pptx_path = out / f"{NAME}_{args.version}.pptx"
    pdf_path = out / f"{NAME}_{args.version}.pdf"
    html_path.write_text(to_html(elements, content.TITLE, content.PAGE_W, content.PAGE_H), encoding="utf-8")
    to_pptx(elements, pptx_path, content.PAGE_W, content.PAGE_H,
            notes=f"{content.TITLE} — {args.version}. 생성 원본: ksc_poster/poster/{args.version}/src/content.py")

    with tempfile.TemporaryDirectory(prefix="ksc-poster-chrome-") as profile:
        dom = chrome(["--dump-dom", html_path.as_uri()], profile).stdout
        match = re.search(r'data-layout-errors="([^"]*)"', dom)
        errors = json.loads(match.group(1).replace("&quot;", '"')) if match else None
        if errors is None:
            print("warning: layout check did not run")
        elif errors:
            print("Text boxes that overflow:")
            for err in errors:
                print("  ", err)
            if not args.allow_overflow:
                sys.exit(1)
        chrome([f"--print-to-pdf={pdf_path}", html_path.as_uri()], profile)

    subprocess.run(["pdftoppm", "-singlefile", "-png", "-r", "300", "-scale-to-x", "7016", "-scale-to-y", "9933",
                    str(pdf_path), str(out / f"{NAME}_{args.version}_300dpi")], check=True)
    subprocess.run(["pdftoppm", "-singlefile", "-png", "-scale-to", "2000",
                    str(pdf_path), str(out / f"{NAME}_{args.version}_preview")], check=True)

    snapshot = out / "src"
    if snapshot.exists():
        shutil.rmtree(snapshot)
    shutil.copytree(SRC, snapshot, ignore=shutil.ignore_patterns("__pycache__"))
    print(f"Built {out.relative_to(ROOT.parent.parent)}: html, pptx, pdf, png")


if __name__ == "__main__":
    main()
