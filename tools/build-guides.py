"""Build the two plain-text guides from the maintained Markdown pages."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("quickstart", "decision-guide", "use-cases", "examples", "limitations", "migration", "comparison")


def build():
    config = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
    base = 'https://github.com/israellot/JsonSlim/blob/main'
    raw = 'https://raw.githubusercontent.com/israellot/JsonSlim/main'
    heading = f"# {config['projectTitle']}\n\n> {config['description']}\n"
    index = [heading, "## Guides\n"]
    full = [heading]
    for name in PAGES:
        path = ROOT / "docs" / f"{name}.md"
        page = path.read_text(encoding="utf-8")
        title = page.splitlines()[0].removeprefix("# ")
        index.append(f"- [{title}]({raw}/docs/{name}.md)")

        def absolute(match):
            target, anchor, fragment = match[1].partition("#")
            if "://" in target or not target:
                return match[0]
            dest = (path.parent / target).resolve()
            if not dest.is_file():
                raise ValueError(f"Broken link in {path}: {target}")
            return f"]({base}/{dest.relative_to(ROOT).as_posix()}{anchor}{fragment})"

        full.append(re.sub(r"\]\(([^)]+)\)", absolute, page).rstrip() + "\n")
    index.extend([
        "",
        "## Optional",
        "",
        f"- [Combined guide]({raw}/llms-full.txt)",
        "- [NuGet package](https://www.nuget.org/packages/JsonSlim)",
        "- [Agent skill](https://github.com/israellot/agent-skills/tree/main/skills/dotnet-json-performance)",
    ])
    return {"llms.txt": "\n".join(index) + "\n", "llms-full.txt": "\n".join(full)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, content in build().items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with python3 {Path(__file__).relative_to(ROOT)}")
        else:
            path.write_bytes(content.encode("utf-8"))
