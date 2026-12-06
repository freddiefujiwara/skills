# skills

藤原史和（Fumikazu Fujiwara）が Muse と ChatGPT の Dot で使う、公開スキルの管理リポジトリです。

dotfiles と同じ考え方で管理しています。このリポジトリ自体にはスキルの実体を置かず、「何を・どこから入れたか」の一覧と、入れ直すためのスクリプトだけを置きます。

- 公開したい自作スキルは、専用リポジトリで個別に公開します（下記）
- 非公開のスキル（日々の作業から自動で学んだもの）は、ここには含めません

## MuseとDotで共通のスキルを使う

同じ公開スキルを、Museにはフォルダとして導入し、Dot向けには取り込み用ZIPとして出力します。対象一覧は ./install.sh --list で確認できます。

    ./install.sh --target muse   # 既定。~/workspace/custom-skills に追加
    ./install.sh --target dot    # dot-skills.zip を生成
    ./install.sh --target both   # Museに追加し、Dot用ZIPも生成

- **Muse**: 同名のスキルは既定で残します。入れ直す場合は ./install.sh --target muse --replace。以前のスキルは導入先の外にバックアップします。導入先は SKILLS_DIR で指定できます。
- **Dot**: 生成したZIPをDotとの会話に添付し、「このZIP内のスキルをインストールしてください」と依頼します。シェルからDotのアカウントへ直接インストールするものではありません。同名スキルがすでにある場合は、更新するか明示してください。ZIP名は DOT_SKILLS_ZIP で指定できます。既存のZIPは上書きしません。
- **前提**: Python 3 と curl。Dot用ZIPの生成には Python 環境に PyYAML が必要です。取得したスキルに含まれるコードは実行しません。
- [Museでの導入履歴](docs/muse-history.md)は過去の記録です。環境固有の skill-creator と、共通配布の対象外にした agentic-actions-auditor、ai-video-to-shorts-repurposing-engine、tiktok-script、youtube-scripts はこのインストーラーでは追加・置換しません。導入済みのものを削除することもありません。
- スキルの取り込みと、アカウント・外部サービスの設定は別です。たとえば曲生成には利用可能なSuno環境が必要です。

## Claudeで利用する場合

    ./install.sh --target claude

共通カタログから `claude-skills/` に **1スキル1ZIP** を生成します。たとえば `local-song-reel.zip` の中には `local-song-reel/SKILL.md` とその付属ファイルが入ります。Claude Webの Customize → Skills → ＋ → Create skill → Upload a skill で、必要なZIPを1件ずつ取り込みます。このコマンドはZIPの準備だけで、自動アップロードはしません。[Claude Web公式手順](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

出力先は `CLAUDE_SKILLS_DIR` で変更できます。既存ディレクトリは上書きしません。個別ZIPの生成にはPyYAMLは不要で、`--target both` は従来どおりMuseとDotのみです。

## Claude Codeにローカル導入する場合

    ./install.sh --target claude-code

ZIPを作らず、共通カタログのスキルを `~/.claude/skills/` に直接追加します。同名のスキルは既定で残し、`--replace` を付けた場合だけ、導入先ディレクトリの外にバックアップしてから入れ直します。プロジェクト専用にする場合は、対象プロジェクトのパスを指定します。

    CLAUDE_CODE_SKILLS_DIR=/path/to/project/.claude/skills ./install.sh --target claude-code

Claude Web用の `--target claude` とは別です。[Claude Code公式手順](https://code.claude.com/docs/en/skills)

## Gemini CLIにローカル導入する場合

    ./install.sh --target gemini-cli

共通カタログのスキルを `~/.gemini/skills/` に直接追加します。ZIPの作成・展開は不要です。同名のファイルやフォルダは既定で残し、`--replace` 指定時だけバックアップしてから当該スキルを置き換えます。プロジェクト用の `.gemini/skills/` など別の配置先は `GEMINI_CLI_SKILLS_DIR` で指定できます。

Gemini CLIを起動し直すか `/skills reload` を実行し、`/skills list` で確認します。ほかの場所に同名がある場合はGemini CLI自身の優先順位が適用されます。[Gemini CLI公式手順](https://geminicli.com/docs/cli/skills/)

## Gemini Webで利用する場合

登録は1スキルずつです。「カスタマイズ → スキル → 作成 → アップロード」で、展開したスキルフォルダか、`SKILL.md` を含む個別ZIPを選択します。付属ファイルが不要なら `SKILL.md` 単体でも登録できます。17件をまとめたDot用ZIPを一括登録する手順ではありません。[Gemini Web公式手順](https://support.google.com/gemini/answer/17094296?co=GENIE.Platform%3DDesktop&hl=ja)

## Dotで利用できる公開スキル

Museとの共通導入対象です。Dot標準・非公開のスキルは含めません。外部サービスの設定は別途必要です。

<!-- BEGIN GENERATED SKILLS -->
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
<!-- END GENERATED SKILLS -->

## 一覧を更新する

編集するのは [skills.json](skills.json) だけです。名前・用途・公開元・取得先を更新したら、次のコマンドでREADMEの一覧を生成して、両方を同じPRに含めてください。

    ./install.sh --update-readme
    ./install.sh --check-readme

CIは一覧が古いままなら失敗します。チェックと生成にはスキル本体のダウンロードは不要です。

## テスト

CIはREADMEの一覧チェックと、カタログ・インストーラーのPythonテストを実行します。ローカルで単体テストを実行するには、Python環境に requirements-test.txt の依存関係を導入し、次を実行してください。

    python3 -m unittest discover -s test -v

テストは一時フォルダと仮の配布ファイルを使い、実際のスキルはインストールしません。個々のスキルを呼び出したときの出力や外部サービス連携は別の検証範囲です。

## ライセンス

このリポジトリの一覧とスクリプトは MIT です。各スキルのライセンスは、それぞれの出典に従います。
