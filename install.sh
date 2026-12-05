#!/bin/sh
# 導入済み公開スキルを上流から入れ直すスクリプト。
# 実体はこのリポジトリには置かず、出典から取得して導入先へコピーする。
set -eu

DEST="${SKILLS_DIR:-$HOME/workspace/custom-skills}"
mkdir -p "$DEST"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

copy_skill() { # $1=取得元フォルダ $2=スキル名
  rm -rf "$DEST/$2"
  cp -R "$1" "$DEST/$2"
  rm -rf "$DEST/$2/.git"
  echo "installed: $2"
}

# --- 個別リポジトリ ---
cd "$WORK"
git clone --depth 1 -q https://github.com/anthropics/skills.git anthropics-skills
copy_skill "$WORK/anthropics-skills/skills/skill-creator" "skill-creator"

git clone --depth 1 -q https://github.com/obra/superpowers.git superpowers
copy_skill "$WORK/superpowers/skills/writing-plans" "writing-plans"

git clone --depth 1 -q https://github.com/escape9th/x-post-reader.git x-post-reader-repo
copy_skill "$WORK/x-post-reader-repo" "x-post-reader"

git clone --depth 1 -q https://github.com/freddiefujiwara/local-song-reel.git local-song-reel-repo
copy_skill "$WORK/local-song-reel-repo" "local-song-reel"

# --- コレクション（Releases v1.0.0 のパックから） ---
BASE="https://github.com/muse-skill-collection/muse-skills-collection/releases/download/v1.0.0"
install_from_pack() { # $1=パック名 $2...=スキル名
  pack="$1"; shift
  if [ ! -d "$WORK/$pack" ]; then
    curl -sL -o "$WORK/$pack.zip" "$BASE/$pack"
    mkdir -p "$WORK/$pack"
    unzip -q -o "$WORK/$pack.zip" -d "$WORK/$pack"
  fi
  for skill in "$@"; do
    src="$(find "$WORK/$pack" -type d -name "$skill" | head -1)"
    copy_skill "$src" "$skill"
  done
}

install_from_pack muse-skills-coding-engineering-testing-security-20261122.zip \
  agentic-actions-auditor
install_from_pack muse-skills-design-20261122.zip \
  design-review
install_from_pack muse-skills-knowledge-and-formats-20261122.zip \
  humanizer
install_from_pack muse-skills-art-image-video-audio-20261122.zip \
  songwriting-and-ai-music
install_from_pack muse-skills-data-home-developer-productivity-20261122.zip \
  spreadsheet-model-auditor
install_from_pack muse-skills-social-media-and-content-20261122.zip \
  ai-video-to-shorts-repurposing-engine cn-content-matrix ig-hook-extractor \
  ig-profile social-creative-builder studio-script threads-growth \
  thumbnail-design tiktok-photo-mode tiktok-script viral-reverse-engineering \
  youtube-scripts yt-hook-scripter

echo "done: $DEST"
