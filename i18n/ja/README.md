<!-- i18n: lang=ja source=README.md reviewed=no srcsha=29957bda1ecc -->
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../it/README.md) &#183; [Espa&#241;ol](../es-419/README.md) &#183; [Portugu&#234;s (BR)](../pt-BR/README.md) &#183; [Fran&#231;ais](../fr/README.md) &#183; [Deutsch](../de/README.md) &#183; [&#26085;&#26412;&#35486;](README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../ko/README.md)
<!-- /langs -->

<p><em>機械翻訳: 修正を歓迎します。英語の原文（ソース版 1.124.133）: <a href="../../README.md">README.md</a>。</em></p>

<p align="center"><img src="../../docs/images/logo.jpg" alt="Dream Bot Team for UEFN: AI agents for Fortnite maps" width="640"></p>

# UEFN Dream Bot Team: Fortnite マップのための AI エージェントと MCP ツール

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases) [![Tests](https://img.shields.io/github/actions/workflow/status/mimmo-the-root/UEFN-dream-bot-team/tests.yml?branch=main&label=tests&style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/actions/workflows/tests.yml) [![GitHub stars](https://img.shields.io/github/stars/mimmo-the-root/UEFN-dream-bot-team?style=flat-square)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/stargazers)
![UEFN: Unreal Editor for Fortnite](https://img.shields.io/badge/UEFN-Unreal_Editor_for_Fortnite-blueviolet?style=flat-square&logo=fortnite&logoColor=white) ![Verse code](https://img.shields.io/badge/Verse-code-informational?style=flat-square) ![format: Agent Skills](https://img.shields.io/badge/format-Agent_Skills-0A7BBF?style=flat-square) ![last commit](https://img.shields.io/github/last-commit/mimmo-the-root/UEFN-dream-bot-team?style=flat-square) ![Claude Code kit](https://img.shields.io/badge/Claude_Code-kit-orange?style=flat-square) ![Fortnite maps](https://img.shields.io/badge/Fortnite-maps-blue?style=flat-square) [![Sitemap](https://img.shields.io/badge/sitemap-xml-lightgrey?style=flat-square)](https://mimmo-the-root.github.io/UEFN-dream-bot-team/sitemap.xml) [![Downloads](https://img.shields.io/github/downloads/mimmo-the-root/UEFN-dream-bot-team/total?style=flat-square&label=kit%20downloads&color=success)](https://github.com/mimmo-the-root/UEFN-dream-bot-team/releases)
![UEFN MCP tools mapped](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.mcp_tools&label=UEFN%20MCP%20tools%20known%20%2843.00%20list%29&color=informational&style=flat-square) ![proven UEFN MCP recipes](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.recipes_earlier_uefn&label=MCP%20recipes%20proven%20on%20an%20earlier%20UEFN&color=informational&style=flat-square) ![AI agents](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.agents&label=AI%20agents&color=success&style=flat-square) ![skills](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.skills&label=skills&color=informational&style=flat-square) ![lessons](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmimmo-the-root%2FUEFN-dream-bot-team%2Fmain%2Fdocs%2Fkit-stats.json&query=%24.lessons&label=genre%20lessons&color=success&style=flat-square)


**Dream Bot Team** は、無料でオープンソースの Claude Code キットです。AI エージェントのチームで **UEFN**（Unreal Editor for Fortnite）のマップを作成、テスト、改善します。ゲームを説明すると、チームが計画を立て、**UEFN MCP** で作り、**Verse** のコードを書きます。そして2人の独立したレビュアーが自分たちの作業を確認し、あなたの判断が必要な手順では必ず止まって確認を求めます。何も黙って削除されず、あなたが指示するまで何も公開されません。

**[この考え方について](docs/PHILOSOPHY.md)**（5分）| **[この物語](docs/MANIFESTO.md)** | **[マニュアル](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)**

v1.114 は**最初のマイルストーン**であり、終わりではありません。アイデアから遊べる MVP までの全工程と、さらに改善を続けるための土台が完成しました。ここで止まるつもりはありません。

## What you get（主な機能）

- **35 体のエージェント、それぞれが1つの役割を持ちます**（チームのエージェント20体、ラボ用の UEFN MCP サブエージェント5体、エディターのツールの一部をそれぞれ担当するエリアエージェント10体）。コードを書いたエージェントが、そのコードをレビューすることはありません。
- **計画優先のループ。** アイデア、仕様、計画、タスク、環境、ビルド、監査、納品。タスクは2人の独立したレビュアーが同意したときだけ完了とみなされます。あなたの担当の手順は「あなたの番」と表示され、完了（緑）として表示されることはありません。
- **UEFN MCP の全体を対応付けて追跡。** UEFN 6.0.0 で 109 のツールセットと 1676 のツール（サーバーが宣言するとおり、668 が読み取り、905 が書き込み、103 が実行。43.00 では 807、42.40 では 388）。キット自身が見つけて比較するので、静かなアップデートや名前の変わったツールにも気づけます。各ツールは次の5つの状態のどれかに入ります: この UEFN で実証済み、以前の UEFN で実証済みで、ここで再実行可能、回答済み、未試行、再実行待ち。既知のエディタークラッシュの原因は実行を拒否します。
- **無料モデルの監視役（既定でオン）。** 小さなバックグラウンドの補助が、無料モデルだけを確認します（10分ごとに1回、1日あたり最大100回の呼び出し。有料モデルは、どのルーターのモードでも確認しません）。オフにするには、コンソールのモデルページにある Model keeper（モデル監視）のスイッチを使うか、ファイル `Claude/KEEPER-STOP` を作成します。費用はかかりません。
- **223 のゲームメカニクスのカタログ**（`/mechanic`）: 各メカニクスに必要なもの、エッジケース、よくあるバグ、UEFN での実装方法。
- **Agent Console。** ローカルのダッシュボードです。誰が作業中か、ゲームがどこまで進んだか、何があなたを待っているか、何にいくらかかったかを表示します。計画に対してゲームを比べる Score ページもあります。
- **あなたのマップから学びます。** データはあなたのコンピューターに保存されます。教訓の共有は任意で、既定では非公開です。
- **Fab モード**（販売する製品向け）: キットがパッケージを Epic のルールと照合し、出品ページと取扱説明書を書きます。製品には何もインストールしません。
- **無料、MIT ライセンス。** 1つのアイランドにも、50個のアイランドにも使えます。

## What is proven, and what is not（実証済みのものと、そうでないもの）

実際のエディターで動かしたものと、オフラインで確認しただけのものを区別しています。すべてのリリースでこの表を繰り返します。

| Part | Status |
|---|---|
| UEFN MCP のレシピ（614 のうち 599） | それぞれが、以前の UEFN（43.00 以前）の実機エディターで実行され、読み戻し確認されました。現在の UEFN のビルド（6.0.0）ではまだ実証されていません。実証として数えるのは UEFN のビルドが記録されたときだけなので、以前の UEFN で実証済み、ここで再実行可能として示しています |
| Chicken Roundup のパイロットマップ（MCP で構築、Verse がコンパイルされ、参照が読み戻し確認済み） | 実機エディターで構築され、読み戻し確認済みです。プレイヤーと一緒の完全なラウンドは検証中です。この行は、実際にプレイされた時点で変わります |
| コンソールのページ、設計ルール、キットのテスト | テストと `ui_lint.py` でオフライン確認済みです。`tools/shoot_consoles.py` は、すべてのページを実際のブラウザで開きます |
| Fab のチェック、経済シミュレーター、ジャムのチェック、静的な Verse チェック | サンプルプロジェクトでオフライン確認済みです |

## When you do NOT need this kit（このキットが不要な場合）

- 1つのデバイスや Verse の1行だけを変えるとき。Claude Code に直接頼んでください。キットの計画、レビュー、文書は、10分の修正には余計な負担です。
- Verse をすでに快適に書けて、アシスタントが1つあれば足りるとき。キットは、多くのマップを同時に扱う場合や、監査の記録を残したい場合に役立ちます。
- プロジェクトが UEFN ではないとき。レシピ、MCP の対応表、エージェントはすべて Unreal Editor for Fortnite のためのものです。
- Claude Code を使わないとき、またはプロジェクトに余計なファイルを入れたくないとき。マップのプロジェクトには `Claude/` フォルダとプロジェクトのルールが追加されます（Fab 製品には何も追加されません）。
- トークン使用量をできるだけ抑えたいとき。レビュアーを2人置き、生きたドキュメントを持つのは、意図的にトークンを使うためです。

## From an idea to a playable game（アイデアから遊べるゲームまで）

| Step | You type | Claude writes | You decide |
|---|---|---|---|
| アイデア、ジャンル、仕様 | `/spec "your idea"` | `GAME-SPEC.md`（5行のループ、ストーリー、成功基準、リスク、出典） | ジャンル、承認1回 |
| 原則と計画 | `/game-plan` | `CONSTITUTION.md`、`PLAN.md` | 承認1回 |
| タスク | `/task-list` | `ROADMAP.md` のタスク表 | 何もありません |
| チェック | `/consistency` | 読み取り専用のレポート | 最初に直すもの |
| 環境とプレイテスト | `/environment`、`/environment --playtest` | 環境の一覧、`PLAYTEST.md` | あなたにしかできない手順 |
| 監査 | `/audit` | `AUDIT.md`: 小さなバグは修正済み、重大なものは一覧化 | 重大なものそれぞれの対応 |
| 納品 | `/delivery` | `DELIVERY-GATE.md` | 各項目に自分でチェックを入れ、非公開のリリースを作る |

### Try the pilot demo（パイロットのデモを試す）

キットには Chicken Roundup が入っています: 仕様、計画、タスク、プレイテストのチェックリストです。**実際のマップでは使わないでください。** 新しい空の UEFN プロジェクトを作り、その `Content` フォルダで Claude Code を開いて `/kit-update` を実行します。そのあと `/demo`（あなたと一緒に）または `/demo --auto`（AI が各手順を承認）を実行します。Docs ページのストップウォッチで実行時間を計ります。赤で止まったら、書かれていることだけをして、続けてください。

## The Agent Console（Agent Console）

すべてのページで同じデザインシステムを使います。色は状態を表します（緑は完了、琥珀は「あなたの番」、赤はブロック、水色は実行中、灰色は未着手）。動きは軽いものだけで、コントラストは読みやすく、言葉は分かりやすくしています。[コンソールの設計](docs/console/DESIGN.md) と [コンソールの製品像](docs/console/PRODUCT.md) を参照してください。

**Console**（チームの作業中の様子、デモデータ）:

![Agent Console](docs/images/agent-console.png)

**Docs**（アイデアから納品まで。次の操作と、あなたの番の内容）:

![Docs page, Plan tab](docs/images/agent-console-docs-plan.png)

**Skills**（あなたを待っているものと、キットが学んだこと）:

![Knowledge page](docs/images/agent-console-skills.png)

**Flow**（パイプラインを盤面として表示し、エージェントごとのトークンを示します）:

![Flow page](docs/images/agent-console-flow-of-flows.png)

そのほか: **Stats**（時間とトークン）、**Score**（ゲームを計画と基準ごとに比較）、**News**（キットの変更点）、**Models**（無料ルーティングとキー）、**Fab**（製品のパッケージが準備できているか）。

## 新着情報（v1.108 - v1.124.150）

- **v1.124.108 から v1.124.150**: 自動パイプラインには、全体のオン／オフのスイッチが 1 つと、タスクまたはリリースごとのスイッチがあります。自分で掃除し、ログをローテーションします。問題ページには、まだ直っていないものだけが一覧になります。Flow ページは、パイプラインが何をしているかを常に表示します。コンソールとマニュアルは、より多くの言語で使えます（`i18n/`）。
- **v1.124.107**: ウォッチドッグのテストは、Claude Code も OpenCode もインストールされていないマシン（GitHub のランナー）でも通ります。
- **v1.124.95**: キットは UEFN のプロジェクトでだけ動き、自分が起動したコンソールだけを停止します。ポートを保持しているだけのプログラムは止めません。
- **v1.124.94**: 自動パイプラインは、インストールされている作業者（Claude Code のヘッドレス実行、または OpenCode。設定 `pipeline.worker`）を自分で起動します。作業者のプログラムがないときは、そのことを明示します。
- **v1.124.92**: Cod がスクリプトで、すべてのリレーのパッケージを確保します（実行中のフォルダ、有効なリース、HEARTBEAT、ロードマップのタスク）。作業中もタスクページが正しく表示されます。
- **v1.124.68**: What's new ページからゲームジャムのカードを外し、保留中のファイル一覧は自動で再試行されます。
- **v1.124.67**: `exit` でコンソールサーバーとパイプラインのガーディアンを閉じます。キットの更新後に出ていた Stop フックのエラーも直りました。
- **v1.124.66**: リリースチェックが GitHub で通るようになりました。止まったテストでランナーがクラッシュしなくなり、Windows 専用のラボリセットのテストは他の環境ではスキップされます。

- **v1.124.61**: ルーターのセキュリティ修正。ヘッダーの値でレスポンスを分割できなくなりました。トランスクリプトの縮小は1回の読み取りでテキストを処理します。Origin のチェックは末尾の改行を拒否します。

- **v1.124.60**: 3つのコストモード（有料／混在／無料）。進行プローブは開始済みのパッケージを保持します。モデル監視は上限なしです。ホットキャッシュは作業者ごとです。ガーディアンとウォッチドッグを修理しました。モデルの決定ルートを1つにまとめました。

- **v1.119、エリアごとに1エージェント。** 10 体のエージェントがそれぞれ、807 のエディターツールの一部を担当します（読み取り、レベルと PCG、アセット、デバイス、Scene Graph、Verse とセッション、UI、エフェクトと音声、プロファイリング、Sequencer）。ガードが各エージェントを自分のエリアに保ちます。
- **v1.118、メカニクス。** 223 のメカニクスのカタログ（`/mechanic find`、`show`、`check`）。9 ジャンルの参照教訓 90 件。納品ゲートのアクセシビリティチェック。教訓パックの「すべて承認」。Knowledge の数値はラボに従います。
- **v1.117、UEFN 43.00。** 新しいツール名、新規・改名・削除されたツールの自動検出、Epic のスキル、すべてのリリース向けの `uefn-version-upgrade`、クエスト、プロファイリングと PCG のスキル。Docs ページに各リリースのループバーを表示し、コンソールはワーカーのスクリプトを表示します。
- **v1.116、正直なチェック。** 確認できなかったチェックは、合格ではなく「未評価」と報告されます（納品ゲート、Score、`/kit-doctor`）。40 KB を超えるドキュメントは、全部ではなく一部ずつ読まれます。
- **v1.115、ジャンルのガイドと設計ルール。** 戦略（タワーディフェンス）、シューター、デスラン、プラットフォーマー、アドベンチャーと RPG、シミュレーションとタイクーン、さらにサバイバルとローグライクの入門ガイド。7 つのメカニクスのレシピ（ルートボックス、ウェーブ、ショップ、レベル、ニーズ、順序付きの手順、チェックポイント）。手応え、レイアウト、カメラ、音、敵のための短い設計ルール。Motion ボタンと上部の光が再び動きます。
- **v1.114、学習と設計。** `/spec` と `/game-plan` はキットの知識から始まり、出典を書きます。`/environment` は、あなたにしかできないことを一覧にします。すべてのコンソールページに1つのデザインシステム（`console-ui` スキルと `ui_lint.py`）。動きを軽くし、数字を揃え、横の縞を外しました。アイデアと哲学を文章と図で示します。
- **v1.113、仕様からタスクへ。** `/game-plan`、`/task-list`、`/consistency`。
- **v1.112、アイデアから始める。** ジャンル、3つの案、測定可能な基準付きの `/spec`。
- **v1.111、共有するものは1つのワークフロー。** 教訓、レシピ、スキル、MCP の証拠が、同じ状態とボタンを共有します。
- **v1.110、タブ式の Knowledge ページ、LEARN、Fab チェックリスト。**
- **v1.109、Fab 製品、経済シミュレーター、安全な編集**（エディターのロック、取り消し計画、静的な Verse チェック）。
- **v1.108、ジャムの準備と Score ページ。** キットは GitHub から自分で更新します。

すべてのバージョンは [CHANGELOG.md](CHANGELOG.md) にあります。

## はじめに（Getting started）

**[マニュアル](https://mimmo-the-root.github.io/UEFN-dream-bot-team/)** をお読みください。15分のクイックスタート、完全なセットアップ（マシンごとに1回、プロジェクトごとに1回）、チーム、コンソールのページごとの説明、トラブルシューティングが載っています。コンソールサーバーの起動中は、同じマニュアルがキットの中で `http://127.0.0.1:8765/manual/` に表示されます。セットアップには、何がインストールされるかを確認できるように、あえて手動の手順がいくつかあります。

## Repo layout（リポジトリの構成）

```
project-template/       Files copied into each map project's Content/ folder (hooks, document
                         templates, the Agent Console, the project rules)
user-level-agents/       The 35 agent definitions, installed once into ~/.claude/agents/
user-level-memory/       Base rules loaded in every session
user-level-skills/       Shared skills, installed once into ~/.claude/skills/
second-brain-template/   Optional Obsidian vault for reusable mechanics
docs/                    The manual, the console design, the philosophy and manifesto, decisions
CHANGELOG.md             Version history
```

## 貢献（Contributing）

Issues と pull request を歓迎します。詳しくは [`CONTRIBUTING.md`](CONTRIBUTING.md) を参照してください。キット自体でバグを見つけた場合は、関係するエージェントまたはフックと、期待した結果と実際の結果を書いて issue を作成してください。[行動規範](CODE_OF_CONDUCT.md) に従ってください。セキュリティの問題は、[`SECURITY.md`](.github/SECURITY.md) に書かれているとおり非公開で報告してください。Skills のメカニクスの設計案は、第三者のプロジェクト（MIT、`THIRD-PARTY-NOTICES.md` を参照）から取り入れています。

## ライセンス（License）

MIT、詳しくは [`LICENSE`](LICENSE) を参照してください。自由に使い、フォークし、自分のチームの設定に組み込んでください。
