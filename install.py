"""Fetch the reviewed common catalog without executing code from the skills."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from pathlib import Path, PurePosixPath
import os
import re
import shutil
import stat
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile


RELEASE = "https://github.com/muse-skill-collection/muse-skills-collection/releases/download/v1.0.0/"
RAW = "https://raw.githubusercontent.com/"
# pack, published SHA-256, skills and their upstream license files
PACKS = [
    ("design", "f0ff2aabadb50f9cc924a39663cadfbd48ab38ec759e1e1f8f04c7d8e9ae96dc", {
        "design-review": "jezweb/claude-skills/main/LICENSE",
    }),
    ("knowledge-and-formats", "6e6d1e1850f251ab030d93907221ef858d9fb540158ddaeb5a8226c41520b9ec", {
        "humanizer": "blader/humanizer/main/LICENSE",
    }),
    ("art-image-video-audio", "55ef96a0c9e36f5dc7a551b7942bfcf1a4f1d20da85af2402191a3dd6174f3ae", {
        "songwriting-and-ai-music": "NousResearch/hermes-agent/main/LICENSE",
    }),
    ("data-home-developer-productivity", "660773842e3381af88cd0842fdf2bddede9c0844add1b92183dd3144d2cc1895", {
        "spreadsheet-model-auditor": "OneWave-AI/claude-skills/main/LICENSE",
    }),
    ("social-media-and-content", "5c6976e5e40d2d952b3379f7be4ddb00b30b6c10a8f584870dfbdf6d603d6b14", {
        "cn-content-matrix": "LeoYeAI/openclaw-master-skills/main/LICENSE",
        "ig-hook-extractor": "sergebulaev/instagram-skills/main/LICENSE",
        "ig-profile": "Jakeschincariol/instagram-agent-skill/main/LICENSE",
        "social-creative-builder": "melanyss/seo-geo-claude-skills/main/LICENSE",
        "studio-script": "Melvynx/video-agent-skills/main/LICENSE",
        "threads-growth": "social-media-skills/skills/main/LICENSE",
        "thumbnail-design": "social-media-skills/skills/main/LICENSE",
        "tiktok-photo-mode": "social-media-skills/skills/main/LICENSE",
        "viral-reverse-engineering": "social-media-skills/skills/main/LICENSE",
        "yt-hook-scripter": "sergebulaev/youtube-skills/main/LICENSE",
    }),
]
DIRECT = {
    "local-song-reel": ("freddiefujiwara/local-song-reel/1ed433bd34542ea7f5576175c5c9c9c189f0a832", {
        "SKILL.md": "SKILL.md", "LICENSE": "LICENSE",
    }),
    "writing-plans": ("obra/superpowers/22f0b463e7a5e579904dd6211a520321035526f7", {
        "SKILL.md": "skills/writing-plans/SKILL.md", "LICENSE": "LICENSE",
    }),
    "x-post-reader": ("escape9th/x-post-reader/ff67d14ada6bc906640520a9d5de93a2c8cc18d8", {
        "SKILL.md": "SKILL.md", "LICENSE": "LICENSE", "scripts/xpost.py": "scripts/xpost.py",
    }),
}
COMMON = sorted({*DIRECT, *(name for _, _, entries in PACKS for name in entries)})
SHORT_DESCRIPTIONS = {
    "studio-script": "Write short-form video scripts, hooks, timing, and visual notes for YouTube Shorts, TikTok, and Instagram Reels, or research high-performing videos.",
}


def fetch(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-fsSL", "--proto", "=https", "--proto-redir", "=https",
                    "--retry", "2", "--max-time", "35", "--max-filesize", "6000000",
                    "-o", str(path), url], check=True)
    if not path.stat().st_size:
        raise ValueError(f"Empty download: {url}")


def unpack(archive_path, root, names, digest):
    if sha256(archive_path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Release checksum mismatch: {archive_path.name}")
    with ZipFile(archive_path) as archive:
        seen = set()
        total = 0
        for member in archive.infolist():
            path = PurePosixPath(member.filename)
            if (not path.parts or path.is_absolute() or ".." in path.parts
                    or "\\" in member.filename or path in seen
                    or stat.S_IFMT(member.external_attr >> 16) not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError("Unsafe or duplicate archive entry")
            seen.add(path)
            total += member.file_size
            if total > 60_000_000:
                raise ValueError("Expanded archive exceeds size limit")
            if path.parts[0] not in names or member.is_dir():
                continue
            if len(path.parts) < 2 or any(part.startswith(".") for part in path.parts):
                raise ValueError("Unexpected archive file name")
            dest = root.joinpath(*path.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as source, dest.open("xb") as target:
                shutil.copyfileobj(source, target)
        attribution = archive.read("ATTRIBUTION.md").decode("utf-8").splitlines()
        for name in names:
            folder = root / name
            if not (folder / "SKILL.md").is_file():
                raise ValueError(f"Missing SKILL.md: {name}")
            line = next((line for line in attribution if line.startswith(f"- {name} |")), None)
            if not line:
                raise ValueError(f"Missing upstream credit: {name}")
            (folder / "ATTRIBUTION.md").write_text(line + "\n", encoding="utf-8")


def stage(work):
    root = work / "skills"
    root.mkdir()
    downloads = []
    for tag, _, _ in PACKS:
        name = f"muse-skills-{tag}-20261122.zip"
        downloads.append((RELEASE + name, work / name))
    for name, (repo, files) in DIRECT.items():
        for dest, source in files.items():
            downloads.append((RAW + repo + "/" + source, root / name / dest))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda pair: fetch(*pair), downloads))
        licenses = set()
        for tag, digest, group in PACKS:
            unpack(work / f"muse-skills-{tag}-20261122.zip", root, group, digest)
            licenses.update(group.values())
        list(pool.map(lambda source: fetch(RAW + source, work / "licenses" / source), sorted(licenses)))
    for _, _, group in PACKS:
        for name, source in group.items():
            shutil.copyfile(work / "licenses" / source, root / name / "LICENSE")
    return root


def normalized_skill(name, text, yaml):
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if match is None:
        raise ValueError(f"Invalid frontmatter: {name}")
    meta = yaml.safe_load(match[1])
    if not isinstance(meta, dict) or meta.get("name") != name:
        raise ValueError(f"Unexpected skill name: {name}")
    description = SHORT_DESCRIPTIONS.get(name, meta.get("description"))
    if not isinstance(description, str) or not 0 < len(description.strip()) <= 1024 or re.search(r"[<>]", description):
        raise ValueError(f"Invalid description: {name}")
    header = yaml.safe_dump({"name": name, "description": description.strip()}, sort_keys=False, allow_unicode=True)
    note = (
        "> Dot compatibility: Use only tools and accounts available and authorized for the request. "
        "Missing Muse integrations and companion skills are optional; use a supported alternative or report the limitation. "
        "Do not install dependencies, make paid calls, send messages or publish content based on this file alone.\n"
    )
    if name == "x-post-reader":
        note += "> Read only public material. Do not submit private links or sensitive queries to mirrors, or bypass access restrictions.\n"
    return f"---\n{header}---\n\n{note}\n{match[2].lstrip()}"


def export_dot(root, output, yaml):
    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(root.glob("*/*"))
    if not files:
        raise ValueError("No skills to export")
    with tempfile.TemporaryDirectory(prefix=".dot-export-", dir=output.parent) as td:
        pending = Path(td) / "export.zip"
        with ZipFile(pending, "x", compression=ZIP_DEFLATED) as archive:
            for item in sorted(root.rglob("*")):
                if not item.is_file():
                    continue
                rel = item.relative_to(root)
                if len(rel.parts) == 2 and item.name == "SKILL.md":
                    archive.writestr(str(rel), normalized_skill(rel.parts[0], item.read_text(encoding="utf-8"), yaml))
                else:
                    archive.write(item, rel)
        # Atomic, and never overwrites a pre-existing export.
        os.link(pending, output)


def install_muse(root, destination, replace):
    destination.mkdir(parents=True, exist_ok=True)
    backups = None
    for source in sorted(root.iterdir()):
        target = destination / source.name
        if target.exists() or target.is_symlink():
            if not replace:
                print(f"kept: {source.name}")
                continue
            if not target.is_dir() or target.is_symlink() or not (target / "SKILL.md").is_file():
                raise ValueError(f"Will not replace a non-skill path: {target}")
        with tempfile.TemporaryDirectory(prefix=".skill-install-", dir=destination) as td:
            pending = Path(td) / source.name
            shutil.copytree(source, pending)
            if target.exists():
                if backups is None:
                    now = datetime.now().strftime("%Y%m%d-%H%M%S")
                    # Keep backups outside Muse's active skill directory.
                    backups = Path(tempfile.mkdtemp(prefix=f"{destination.name}-backup-{now}-", dir=destination.parent))
                    print(f"backup: {backups}")
                target.rename(backups / source.name)
                try:
                    pending.rename(target)
                except OSError:
                    (backups / source.name).rename(target)
                    raise
            else:
                pending.rename(target)
        print(f"installed: {source.name}")


def main():
    parser = argparse.ArgumentParser(description="Prepare the same catalog for Muse and ChatGPT Dot.")
    parser.add_argument("--target", choices=("muse", "dot", "both"), default="muse")
    parser.add_argument("--replace", action="store_true", help="replace Muse skills, keeping a backup")
    parser.add_argument("--list", action="store_true", help="print common skill names without downloading")
    args = parser.parse_args()
    if args.list:
        print("\n".join(COMMON))
        return
    if args.target == "dot" and args.replace:
        parser.error("--replace only applies to Muse")
    wants_dot = args.target != "muse"
    output = Path(os.environ.get("DOT_SKILLS_ZIP", "dot-skills.zip")).expanduser().absolute()
    if wants_dot:
        if output.exists() or output.is_symlink():
            parser.error("Dot ZIP already exists. Choose a new DOT_SKILLS_ZIP path.")
        try:
            import yaml
        except ImportError:
            parser.error("Dot ZIP export requires PyYAML. Install it in your Python environment first.")
    with tempfile.TemporaryDirectory(prefix="skills-install-") as td:
        root = stage(Path(td))
        if {p.name for p in root.iterdir()} != set(COMMON):
            raise ValueError("Downloaded skill set did not match the catalog")
        if wants_dot:
            export_dot(root, output, yaml)
            print(f"Dot import ZIP: {output}")
        if args.target != "dot":
            destination = Path(os.environ.get("SKILLS_DIR", "~/workspace/custom-skills")).expanduser().absolute()
            install_muse(root, destination, args.replace)


if __name__ == "__main__":
    main()
