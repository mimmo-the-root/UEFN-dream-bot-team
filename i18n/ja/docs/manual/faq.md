<!-- i18n: lang=ja source=docs/manual/faq.md reviewed=no srcsha=3b44443c072b -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../../fr/README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>機械翻訳: 修正を歓迎します。英語の原文（ソース版 1.124.133）: <a href="../../../../docs/manual/faq.md">docs/manual/faq.md</a>。</em></p>

# よくある質問

## キットは私のマップを変えますか？

変えるのは、コーダーに変更を頼んだときだけで、しかもエディター自身のツールを通してだけです。キット自身もファイルを書きます: `Claude/docs/` のドキュメント、`Claude/logs/` のログ、`Claude/hooks/` で管理するファイルです。

## 費用はかかりますか？

キットは無料です（MIT ライセンス）。Claude 自体の費用は、いつもどおりあなたが払います。キットはそれを抑えようとします: チェックや補助には安いモデルを使い、タスクを大きさで分け、履歴を切り詰めます。[チームの章](ch:your-team) に、各エージェントがどのモデルで動くかが書かれています。

## Obsidian、API キー、Discord アカウントは必要ですか？

3つとも不要です。セカンドブレインは任意です。コミュニティのキュレーターの分類器には任意の API キーが必要ですが、キットはそれなしでも動きます。Discord は質問に答える場所にすぎません。

## 複数のマップで使えますか？

はい、そのために作られています。フェーズ1は1回、フェーズ2はプロジェクトごとに行ってください。キットがジャンルについて学んだことは、あなたのマップの間で共有されます。各マップの非公開のメモは、そのマップの中に残ります。

## 私のコンピューターから何かが出ていきますか？

いいえ。コミュニティの共有をオンにして、教訓で Contribute を押し、正確な文面を確認した場合を除きます。マップの名前、コード、ブループリント、メモは決して出ていきません。[コミュニティ](ch:community) を参照してください。

## macOS や Linux で動きますか？

このマニュアルのコマンドは、まず Windows 向けに書かれています。UEFN が動くのがそこだからです。キットのスクリプトは Python とシェルで、コンソールサーバーは Python と PowerShell の両方にあります。

## Claude が UEFN のプロジェクトを見えないと言います。

MCP サーバーは、UEFN で開いているプロジェクトを扱います。まず正しいプロジェクトを開き、そのあと [Claude が UEFN を見失う](ch:troubleshooting#claude-loses-uefn) を確認してください。

## コンソールが空です。

`http://127.0.0.1:8765/` として開いてください。ファイルとしては開かないでください。上の点が赤い場合は、[コンソールに赤い状態が表示される](ch:troubleshooting#the-console-shows-a-red-status) を参照してください。

## What's new が空です。

[What's new ページが空](ch:troubleshooting#the-what-s-new-page-is-empty) を参照してください。

## 更新はどうすればいいですか？

セッションで `/kit-update --fetch` を実行し、そのあと新しいセッションを開いてください。[トラブルシューティング](ch:troubleshooting) を参照してください。

## エージェントを変更できますか？

はい。同じ名前のエージェントを、プロジェクトの `.claude/agents/` フォルダに置いてください。そのプロジェクトでだけ、ユーザーレベルのものより優先されます。

## 間違いの報告や機能の依頼はどこにしますか？

[GitHub](https://github.com/mimmo-the-root/UEFN-dream-bot-team/issues/new/choose) で issue を開くか、[Discord](https://discord.gg/WXF9UgzvRX) で質問してください。

## これは公式ですか？

いいえ。キットは Epic Games とは提携していません。Fortnite と UEFN は Epic Games の商標です。
