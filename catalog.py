"""Read the common catalog and render the matching README block."""
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parent
START = "<!-- BEGIN GENERATED SKILLS -->"
END = "<!-- END GENERATED SKILLS -->"


def check_relative(value):
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", value):
        raise ValueError(f"Invalid catalog path: {value}")
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError(f"Invalid catalog path: {value}")


def load_catalog(path=ROOT / "skills.json"):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+/releases/download/[\w.-]+/", data["pack_base_url"]):
        raise ValueError("Invalid release URL")
    for pack in data["packs"].values():
        if not re.fullmatch(r"[\w.-]+\.zip", pack["asset"]) or not re.fullmatch(r"[0-9a-f]{64}", pack["sha256"]):
            raise ValueError("Invalid archive name or checksum")
    skills = data["skills"]
    names = set()
    for skill in skills:
        name = skill["name"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or name in names:
            raise ValueError(f"Invalid or duplicate skill name: {name}")
        names.add(name)
        if not skill["summary"].strip() or any(c in skill["summary"] for c in "|\r\n"):
            raise ValueError(f"Invalid README summary: {name}")
        if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", skill["upstream"]):
            raise ValueError(f"Invalid public source: {name}")
        source = skill["source"]
        if "pack" in source:
            if source["pack"] not in data["packs"]:
                raise ValueError(f"Unknown release pack: {name}")
            check_relative(source["license"])
        else:
            if not re.fullmatch(r"[\w.-]+/[\w.-]+/[0-9a-f]{40}", source["revision"]):
                raise ValueError(f"Direct sources require a pinned Git revision: {name}")
            if not {"SKILL.md", "LICENSE"}.issubset(source["files"]):
                raise ValueError(f"Direct source lacks SKILL.md or LICENSE: {name}")
            for dest, src in source["files"].items():
                check_relative(dest)
                check_relative(src)
    return {**data, "skills": sorted(skills, key=lambda s: s["name"])}


def render_readme(text, skills):
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("Expected one pair of generated README markers")
    prefix, rest = text.split(START)
    if END not in rest:
        raise ValueError("README markers are out of order")
    _, suffix = rest.split(END)
    rows = ["| Skill | What it does | Source |", "|---|---|---|"]
    for skill in skills:
        url = skill["upstream"]
        rows.append(f'| `{skill["name"]}` | {skill["summary"]} | [{url.removeprefix("https://github.com/")}]({url}) |')
    return prefix + START + "\n" + "\n".join(rows) + "\n" + END + suffix
