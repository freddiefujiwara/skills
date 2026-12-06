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

from catalog import ROOT, load_catalog, render_readme


RAW = "https://raw.githubusercontent.com/"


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


def stage(work, catalog):
    root = work / "skills"
    root.mkdir()
    downloads = []
    groups = {}
    for skill in catalog["skills"]:
        name, source = skill["name"], skill["source"]
        if "pack" in source:
            groups.setdefault(source["pack"], {})[name] = source["license"]
        else:
            for dest, filename in source["files"].items():
                downloads.append((RAW + source["revision"] + "/" + filename, root / name / dest))
    for tag in groups:
        asset = catalog["packs"][tag]["asset"]
        downloads.append((catalog["pack_base_url"] + asset, work / asset))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda pair: fetch(*pair), downloads))
        licenses = {license_file for group in groups.values() for license_file in group.values()}
        for tag, group in groups.items():
            pack = catalog["packs"][tag]
            unpack(work / pack["asset"], root, group, pack["sha256"])
        list(pool.map(lambda source: fetch(RAW + source, work / "licenses" / source), sorted(licenses)))
    for group in groups.values():
        for name, source in group.items():
            shutil.copyfile(work / "licenses" / source, root / name / "LICENSE")
    return root


def normalized_skill(name, text, yaml, dot_description=None):
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if match is None:
        raise ValueError(f"Invalid frontmatter: {name}")
    meta = yaml.safe_load(match[1])
    if not isinstance(meta, dict) or meta.get("name") != name:
        raise ValueError(f"Unexpected skill name: {name}")
    description = dot_description if dot_description is not None else meta.get("description")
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


def export_dot(root, output, yaml, descriptions=None):
    output.parent.mkdir(parents=True, exist_ok=True)
    descriptions = descriptions or {}
    if not any(root.glob("*/SKILL.md")):
        raise ValueError("No skills to export")
    with tempfile.TemporaryDirectory(prefix=".dot-export-", dir=output.parent) as td:
        pending = Path(td) / "export.zip"
        with ZipFile(pending, "x", compression=ZIP_DEFLATED) as archive:
            for item in sorted(root.rglob("*")):
                if not item.is_file():
                    continue
                rel = item.relative_to(root)
                if len(rel.parts) == 2 and item.name == "SKILL.md":
                    archive.writestr(str(rel), normalized_skill(rel.parts[0], item.read_text(encoding="utf-8"), yaml, descriptions.get(rel.parts[0])))
                else:
                    archive.write(item, rel)
        # Atomic, and never overwrites a pre-existing export.
        os.link(pending, output)


def export_claude(root, destination):
    skills = sorted(root.iterdir())
    if not skills or any(not (skill / "SKILL.md").is_file() for skill in skills):
        raise ValueError("Each Claude export must contain SKILL.md")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".claude-export-", dir=destination.parent) as td:
        pending = []
        for skill in skills:
            path = Path(td) / f"{skill.name}.zip"
            with ZipFile(path, "x", compression=ZIP_DEFLATED) as archive:
                for item in sorted(skill.rglob("*")):
                    if item.is_file():
                        archive.write(item, item.relative_to(root).as_posix())
            pending.append(path)
        # Reserve a new directory exclusively so an existing export is never replaced.
        destination.mkdir()
        completed = []
        try:
            for path in pending:
                target = destination / path.name
                os.link(path, target)
                completed.append(target)
        except OSError:
            for target in completed:
                target.unlink()
            if not any(destination.iterdir()):
                destination.rmdir()
            raise


def install_folders(root, destination, replace):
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
                    # Keep backups outside the active skill directory.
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
    parser = argparse.ArgumentParser(description="Prepare the same catalog for Muse, ChatGPT Dot, Claude Web, Claude Code, and Gemini CLI.")
    parser.add_argument("--target", choices=("muse", "dot", "both", "claude", "claude-code", "gemini-cli"), default="muse")
    parser.add_argument("--replace", action="store_true", help="replace local Muse, Claude Code, or Gemini CLI skills, keeping a backup")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="print common skill names without downloading")
    mode.add_argument("--update-readme", action="store_true", help="regenerate the README catalog table")
    mode.add_argument("--check-readme", action="store_true", help="check the README catalog table without writing")
    args = parser.parse_args()
    catalog = load_catalog()
    skills = catalog["skills"]
    names = [skill["name"] for skill in skills]
    if args.update_readme or args.check_readme:
        path = ROOT / "README.md"
        current = path.read_text(encoding="utf-8")
        updated = render_readme(current, skills)
        if current != updated:
            if args.check_readme:
                parser.exit(1, "README.md is out of date. Run ./install.sh --update-readme.\n")
            path.write_text(updated, encoding="utf-8")
        return
    if args.list:
        print("\n".join(names))
        return
    if args.target in ("dot", "claude") and args.replace:
        parser.error("--replace only applies to local Muse, Claude Code, or Gemini CLI installations")
    wants_dot = args.target in ("dot", "both")
    wants_claude = args.target == "claude"
    claude_dir = Path(os.environ.get("CLAUDE_SKILLS_DIR", "claude-skills")).expanduser().absolute()
    if wants_claude and (claude_dir.exists() or claude_dir.is_symlink()):
        parser.error("Claude ZIP directory already exists. Choose a new CLAUDE_SKILLS_DIR path.")
    output = Path(os.environ.get("DOT_SKILLS_ZIP", "dot-skills.zip")).expanduser().absolute()
    if wants_dot:
        if output.exists() or output.is_symlink():
            parser.error("Dot ZIP already exists. Choose a new DOT_SKILLS_ZIP path.")
        try:
            import yaml
        except ImportError:
            parser.error("Dot ZIP export requires PyYAML. Install it in your Python environment first.")
    with tempfile.TemporaryDirectory(prefix="skills-install-") as td:
        root = stage(Path(td), catalog)
        if {p.name for p in root.iterdir()} != set(names):
            raise ValueError("Downloaded skill set did not match the catalog")
        if wants_dot:
            export_dot(root, output, yaml, {skill["name"]: skill.get("dot_description") for skill in skills})
            print(f"Dot import ZIP: {output}")
        if wants_claude:
            export_claude(root, claude_dir)
            print(f"Claude Web: {len(names)} individual ZIPs in {claude_dir}")
        local_targets = {
            "muse": ("SKILLS_DIR", "~/workspace/custom-skills"),
            "claude-code": ("CLAUDE_CODE_SKILLS_DIR", "~/.claude/skills"),
            "gemini-cli": ("GEMINI_CLI_SKILLS_DIR", "~/.gemini/skills"),
        }
        local = local_targets.get("muse" if args.target == "both" else args.target)
        if local:
            env_name, default = local
            destination = Path(os.environ.get(env_name, default)).expanduser().absolute()
            install_folders(root, destination, args.replace)


if __name__ == "__main__":
    main()
