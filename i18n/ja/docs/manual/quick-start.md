<!-- i18n: lang=ja source=docs/manual/quick-start.md reviewed=no srcsha=82b66ac950d3 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>機械翻訳: 修正を歓迎します。英語の原文（ソース版 1.124.133）: <a href="../../../docs/manual/quick-start.md">docs/manual/quick-start.md</a>。</em></p>

# クイックスタート

何もない状態から、最初の作業セッションまで。パート A はコンピューターごとに1回、パート B はプロジェクトごとに1回行います。

このページは短い手順です。[完全なインストール](ch:install) には、オプションの手順をすべて含む長い版があります。

## パート A: コンピューターごとに1回

1. **キットをダウンロードします。** [GitHub のリポジトリ](https://github.com/mimmo-the-root/UEFN-dream-bot-team) から（緑の Code ボタン、次に Download ZIP）入手し、覚えやすい場所に解凍してください。
2. **UEFN と Claude をつなぎます。** UEFN のインストールフォルダ（Windows では通常 `C:\Program Files\Epic Games\Fortnite`）に、次の内容の `.mcp.json` という名前のファイルを作ってから、UEFN を起動します。

```
{
  "mcpServers": {
    "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8000/mcp" }
  }
}
```

3. **UEFN でサーバーをオンにします。** Edit、Editor Preferences、Model Context Protocol の順に進み、*Auto Start Server* をオンにします。
4. **エージェントとスキルをインストールします。** キットの `user-level-agents/` フォルダの中身をすべて `~/.claude/agents/` にコピーします（Windows では `%USERPROFILE%\.claude\agents\`）。`user-level-skills/` の中の各フォルダを `~/.claude/skills/` にコピーします。`user-level-memory/CLAUDE.md` を `~/.claude/CLAUDE.md` にコピーするか、すでに持っている場合はその末尾に貼り付けます。
5. **自動更新用にコピーを残します。** `project-template/` フォルダ全体を `~/.claude/kit-template/` にコピーします。それ以降は、新しいセッションを開くたびに、いま作業しているプロジェクトのキットのファイルが更新されます。
6. **UEFN のサーバーを一度だけ登録します。** ターミナルで次を実行します。

```
claude mcp add --transport http unreal-mcp --scope user http://127.0.0.1:8000/mcp
```

> **チェックポイント** `claude mcp list` で、`unreal-mcp` がスコープ user として表示されます。

## パート B: プロジェクトごとに1回

> **近道** プロジェクトにまだキットがない場合は、その `Content/` フォルダからセッションを開いてください。キットはマップか Fab 製品かを尋ね、マップの場合は手順2から4を代わりに行うことを提案します（*A UEFN map project* と *A Fab product project* を参照）。以下の手順は手動の方法です。

1. UEFN で **Project Settings** を開き、このプロジェクトで *Python Editor Scripting* と *UEFN MCP Toolsets* を有効にします。
2. キットの `project-template/` フォルダの**中身**を、プロジェクトの `Content/` フォルダにコピーします。
3. **その `Content/` フォルダの中**でターミナルを開き、`claude` を起動します。
4. 次のように伝えます: *Read Claude/SETUP-INSTRUCTIONS.md and set up this project.* キットは接続を確認し、プロジェクトが何かを尋ね、残りを設定します。
5. 最初のセッションで **project-bootstrap** を頼みます。既存のコードがあれば、プロジェクトを把握して最初の仕様とバグの一覧を書きます。空のプロジェクトでは、何かを勝手に作らず、代わりに質問します。

> **チェックポイント** ブラウザで `http://127.0.0.1:8765/` を開きます。コンソールが動いていて、35 体のエージェントがすべて待機中と表示されます。

> **ヒント** コンソールは、ディスク上のファイルとしてではなく、そのウェブアドレスで開いてください。そうしないとローカルのサーバーと通信できません。

## 最初のアイデア

新しいゲームは、アイデアから始まります。作りたいものを Claude に伝えるか、アイデアを求めてください（「数日で完成できるゲームのアイデアを5つください」）。そのあと `/concept-card` で採点し、一番良いものを計画に変えるために **project-bootstrap** を頼みます。手順は [作業の一日](ch:daily-work) の節「Starting a new game: from the idea」にあります。コンテストについては [ジャムの章](ch:epic-ai-megajam) を参照してください。

## その後

いつもどおり作業します。コーディングのエージェントに機能を頼み、チェックを実行させ、終了する前にプランナーに `STATUS.md` を更新させてください。次の章 [チーム](ch:your-team) では、誰が何をするかを説明しています。
