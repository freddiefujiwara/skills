# skills

藤原史和（Fumikazu Fujiwara）が Muse と ChatGPT の Dot で使う、公開スキルの管理リポジトリです。

dotfiles と同じ考え方で管理しています。このリポジトリ自体にはスキルの実体を置かず、「何を・どこから入れたか」の一覧と、入れ直すためのスクリプトだけを置きます。

- 公開したい自作スキルは、専用リポジトリで個別に公開します（下記）
- 非公開のスキル（日々の作業から自動で学んだもの）は、ここには含めません

## MuseとDotで共通のスキルを使う

同じ公開スキル17件を、Museにはフォルダとして導入し、Dot向けには取り込み用ZIPとして出力します。対象一覧は ./install.sh --list で確認できます。

    ./install.sh --target muse   # 既定。~/workspace/custom-skills に追加
    ./install.sh --target dot    # dot-skills.zip を生成
    ./install.sh --target both   # Museに追加し、Dot用ZIPも生成

- **Muse**: 同名のスキルは既定で残します。入れ直す場合は ./install.sh --target muse --replace。以前のスキルは導入先の外にバックアップします。導入先は SKILLS_DIR で指定できます。
- **Dot**: 生成したZIPをDotとの会話に添付し、「このZIP内のスキルをインストールしてください」と依頼します。シェルからDotのアカウントへ直接インストールするものではありません。同名スキルがすでにある場合は、更新するか明示してください。ZIP名は DOT_SKILLS_ZIP で指定できます。既存のZIPは上書きしません。
- **前提**: Python 3 と curl。Dot用ZIPの生成には Python 環境に PyYAML が必要です。取得したスキルに含まれるコードは実行しません。
- Museでの導入履歴は下記の別セクションに記載しています。環境固有の skill-creator と、共通配布の対象外にした agentic-actions-auditor、ai-video-to-shorts-repurposing-engine、tiktok-script、youtube-scripts はこのインストーラーでは追加・置換しません。導入済みのものを削除することもありません。
- スキルの取り込みと、アカウント・外部サービスの設定は別です。たとえば曲生成には利用可能なSuno環境が必要です。

## Dotで利用できる公開スキル

2026-12-06確認。Dotで読み込めるカスタムスキルのうち、公開ソースのある17件です。Museとの共通導入対象で、`./install.sh --list` でも確認できます。Dot標準のスキルと非公開のスキルは含めません。外部サービスを使う処理は、利用環境に応じて別途設定が必要です。

| スキル | 用途 | 公開元 |
|---|---|---|
| `cn-content-matrix` | 中国語圏のSNS向けに投稿案を媒体ごとに展開 | [LeoYeAI/openclaw-master-skills](https://github.com/LeoYeAI/openclaw-master-skills) |
| `design-review` | Web画面の見た目とレイアウトをレビュー | [jezweb/claude-skills](https://github.com/jezweb/claude-skills) |
| `humanizer` | 文章の不自然な言い回しを整える | [blader/humanizer](https://github.com/blader/humanizer) |
| `ig-hook-extractor` | Instagram投稿の冒頭の型を分析 | [sergebulaev/instagram-skills](https://github.com/sergebulaev/instagram-skills) |
| `ig-profile` | Instagramプロフィールを見直す | [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) |
| `local-song-reel` | 散歩動画からオリジナル曲と歌詞テロップ付きリールを作る | [freddiefujiwara/local-song-reel](https://github.com/freddiefujiwara/local-song-reel) |
| `social-creative-builder` | SNSごとに投稿文やカルーセル案を作る | [melanyss/seo-geo-claude-skills](https://github.com/melanyss/seo-geo-claude-skills) |
| `songwriting-and-ai-music` | 歌詞や音楽生成用のスタイル指定を作る | [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) |
| `spreadsheet-model-auditor` | 表計算の数式・参照・集計を点検 | [OneWave-AI/claude-skills](https://github.com/OneWave-AI/claude-skills) |
| `studio-script` | 短尺動画の台本や冒頭案を作る | [Melvynx/video-agent-skills](https://github.com/Melvynx/video-agent-skills) |
| `threads-growth` | Threadsの投稿や運用方針を考える | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `thumbnail-design` | サムネイルの構図・文言・比較案を作る | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `tiktok-photo-mode` | TikTokの複数画像投稿を構成 | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `viral-reverse-engineering` | 反応の大きい投稿を分解し、要因を分析 | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `writing-plans` | 仕様を実装手順とテストに分解 | [obra/superpowers](https://github.com/obra/superpowers) |
| `x-post-reader` | Xの公開投稿やスレッドを読む | [escape9th/x-post-reader](https://github.com/escape9th/x-post-reader) |
| `yt-hook-scripter` | YouTube動画の話し出しを考える | [sergebulaev/youtube-skills](https://github.com/sergebulaev/youtube-skills) |

## Museへの導入履歴

### 個別リポジトリから

| スキル | 出典 | 導入日 |
|---|---|---|
| skill-creator | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/skill-creator) | 2026-12-03 |
| writing-plans | [obra/superpowers](https://github.com/obra/superpowers/tree/main/skills/writing-plans) | 2026-12-03 |
| x-post-reader | [escape9th/x-post-reader](https://github.com/escape9th/x-post-reader) | 2026-12-03 |

### コレクションから

出典は [muse-skill-collection/muse-skills-collection](https://github.com/muse-skill-collection/muse-skills-collection)（Releases v1.0.0 のパック配布）です。導入日はすべて 2026-12-03〜04 です。

| スキル | パック |
|---|---|
| agentic-actions-auditor | muse-skills-coding-engineering-testing-security-20261122.zip |
| ai-video-to-shorts-repurposing-engine | muse-skills-social-media-and-content-20261122.zip |
| cn-content-matrix | muse-skills-social-media-and-content-20261122.zip |
| design-review | muse-skills-design-20261122.zip |
| humanizer | muse-skills-knowledge-and-formats-20261122.zip |
| ig-hook-extractor | muse-skills-social-media-and-content-20261122.zip |
| ig-profile | muse-skills-social-media-and-content-20261122.zip |
| social-creative-builder | muse-skills-social-media-and-content-20261122.zip |
| songwriting-and-ai-music | muse-skills-art-image-video-audio-20261122.zip |
| spreadsheet-model-auditor | muse-skills-data-home-developer-productivity-20261122.zip |
| studio-script | muse-skills-social-media-and-content-20261122.zip |
| threads-growth | muse-skills-social-media-and-content-20261122.zip |
| thumbnail-design | muse-skills-social-media-and-content-20261122.zip |
| tiktok-photo-mode | muse-skills-social-media-and-content-20261122.zip |
| tiktok-script | muse-skills-social-media-and-content-20261122.zip |
| viral-reverse-engineering | muse-skills-social-media-and-content-20261122.zip |
| youtube-scripts | muse-skills-social-media-and-content-20261122.zip |
| yt-hook-scripter | muse-skills-social-media-and-content-20261122.zip |

## 自作の公開スキル

| スキル | リポジトリ |
|---|---|
| local-song-reel | [freddiefujiwara/local-song-reel](https://github.com/freddiefujiwara/local-song-reel) |

## ライセンス

このリポジトリの一覧とスクリプトは MIT です。各スキルのライセンスは、それぞれの出典に従います。
