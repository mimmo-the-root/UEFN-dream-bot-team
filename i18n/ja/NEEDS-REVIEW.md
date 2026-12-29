# 日本語版（ja）の確認が必要な箇所

<p><em>機械翻訳の確認メモ。ソース版 1.124.133。翻訳の修正は歓迎します。</em></p>

## 実行したチェック

- `python tools/i18n_check.py --all`: 145 ファイル、エラー 0 件。
- 逆翻訳（別モデルによる英語への戻し訳と意味の比較）: **未実行**。
- コンソールのレイアウト確認（3 つの幅、Playwright）: **未実行**。Playwright がこの環境にインストールされていないためです。
- テスト: `tests.test_console_i18n`、`tests.test_i18n_lint`、`tests.test_kit_config`、`tests.test_kit_config_history`、`tests.test_console_language_palette_paging`、`tests.test_changelog_notes` はすべて成功。

## pkg-933 の更新（2026-12-24）: 実際に比べたもの

次の 11 ファイルについて、翻訳の元になった英語の原文（`srcsha` が一致するコミット）と現在の英語の原文を比べ、違っている行だけを訳し直しました: `README.md`、`docs/manual/` の `community.md`、`fab-product-project.md`、`install.md`、`quick-start.md`、`spending-fewer-tokens-with-mcp.md`、`the-console.md`、`the-second-brain.md`、`troubleshooting.md`、`welcome.md`、`your-team.md`。

これらのファイルの残りの部分は英語と読み比べていません。新しい逆翻訳とレイアウト確認も行っていません。下の一覧と、上の「ソース版」の番号は、以前の実行のものです。各ファイルのヘッダーの原文バージョンは手で書き換えました（`--stamp` は使っていません）。

## 既定の判断（DEFAULT）

- 用語集（`i18n/glossary.json`）の日本語欄はまだ空です。そのため、用語は次の既定で訳しました。Verse、UEFN、MCP、Claude Code、ツール名、スキル名、コマンド名、ファイル名は英語のまま。それ以外（Roadmap、Release、Pipeline など）は、意味が通る日本語にしました。
- 丁寧語（です・ます）で統一しました。
- 表（MCP ツール一覧）の「see mcp_map.py --find」は「mcp_map.py --find で確認」、「no recipe」は「レシピなし」と訳しました。ツール名は変えていません。
- 各ファイルの先頭に、機械翻訳であることと英語の原文へのリンクを付けました。

## キー、プライバシー、削除、支払いに関わる文

確認を優先してください。意味がずれると、ユーザーの判断に影響します。

- `docs/manual/free-models.md`（ja 版）: 無料プロバイダーの API キーの説明（「長いパスワード」の比喩）、有料プロバイダーの料金の説明（DeepSeek、ZenMux の従量課金）、モデルキーパーが有料モデルを呼ばないという約束。
- `docs/manual/free-models.md`（ja 版）: 「Plan, then free (PAID)」で、プランのログインがプログラムを通ること、およびプランの利用規約に関する注意。
- `docs/manual/the-console.md`（ja 版）: 「Nothing of yours is deleted」（あなたのファイルは削除されない）、「Delete everything」「Delete this one」（退避フォルダーの削除、2 回クリックで確認）、アーカイブの 30 日後の削除、`logs.keep_days` による 7 日後の削除。
- `docs/manual/the-console.md`（ja 版）: 「Put in pipeline」「Take out」と、キューに入ったパッケージの扱い。
- `docs/manual/skill-catalog.md`（ja 版）: 「The kit does not delete skills you added yourself」（あなたが追加したスキルは削除されない）。
- `docs/manual/skills-and-lessons.md`（ja 版）: 「local/」の私的な層。地図の名前、タスク ID、メモ、証拠は外に出ないという約束。
- `i18n/ja/console.json`: `console.settings.pipeline.subagents.help`（有料ワーカーだけが補助エージェントを開始する）、`console.settings.pipeline.archive_retention_days.help`（アーカイブの削除。あなたのファイルではない）、`console.settings.budget.block_pct.help`（有料の作業がブロックされる週の使用率）。
- キーの値は、この訳の中に一切書いていません。キーの名前（API キーの種類）だけを説明しています。

## その他の既定（DEFAULT）の選択

- `the-console.md`（ja）: 「Update banner」の見出しは、英語版と同じく本文のない節としました。
- `mcp-tool-reference.md`（ja）: 英語版の表の見出し（ツールセット名）は、識別子なので英語のままです。説明の段落は訳しました。
- `the-console.md`（ja）: **Tokens per agent (last 30 days)** などの画面の表示名は、英語のまま残しています。画面に出る英語の名前と一致させるためです。
- 英語版のガイドは **UEFN 6.0.0** と **43.00** の数字を含みます。ja 版でも同じ数字を使い、変えていません。

## What was really compared (pkg-982, 2026-12-24)

A second model (Claude Sonnet, read only) compared with the English, by sample: README.md and the manual pages quick-start, faq, community, daily-work, install, troubleshooting, part of the-console; console.review.json and about 160 keys of console.json (messages.json not read).

Rewritten after the review: the router modes and provider table in free-models, and the Roadmap, Flow and Knowledge parts of the-console.

Every other page was NOT read. It was only checked by script: i18n_check (placeholders, code blocks, links, headings, keys), i18n_fresh and a search for code spans and numbers lost against the English.

Not checked: the console layout at three widths (postponed by the owner), a native speaker. Fonts: checked on 2026-12-24 on one Windows PC, headless Edge, with sample strings of console.review.json in the Review page's font stack: every character shows. The manual pages and other systems were not looked at. Known open: in README.md some relative links (LICENSE, docs/...) do not resolve from this folder.

## What was really compared (2026-12-29, update to the current English)

The new or changed Japanese passages were translated back into English and compared with the English diff (facts, numbers, negations, warnings): README.md (badge label, tool states, recipe status row, v1.128.17 entry), install.md (new protection rules section), epic-ai-megajam.md, how-the-kit-thinks.md and fab-product-project.md (one sentence each), and the messages.json strings that were still in English. No wrong meaning was found. The review was by the same model that wrote the text, not an independent one.

The other stale files (console.skills.json, mcp-engine.md, mcp-tool-reference.md, spending-fewer-tokens-with-mcp.md, the-console.md, the-second-brain.md, troubleshooting.md) already matched the changed English when checked against the diff and were only restamped; their other text was not re-read. Not checked: a native speaker, the console layout.
