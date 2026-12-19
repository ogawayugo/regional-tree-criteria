# 試用版の導入と動作確認

資料の参照に Python は不要です。展開済みの索引、カード、帳票台帳はオフラインでも読めます。原典を開くときはネット接続が必要です。オンラインのAIやGitHubを使う場合は、それぞれのサービスにも接続してください。

## フォルダを置く場合の準備

配布用ZIPを展開し、`regional-tree-criteria/` の直下に `SKILL.md` と `references/` が並ぶことを確認してください。下表の場所へフォルダごとコピーします。Gitで取得する場合も、同じ場所がリポジトリのルートです。同名の旧版があれば先に別の場所へ退避し、フォルダごと入れ替えてください。

`~` は自分のホームフォルダです。Windowsでは `%USERPROFILE%` に相当します。

|利用環境と公式手順|個人用の配置先|呼び出し方|
|---|---|---|
|[Codex](https://learn.chatgpt.com/docs/build-skills)|`~/.agents/skills/regional-tree-criteria/`|新しい会話で `$regional-tree-criteria` を指定|
|[Antigravity App・CLI](https://antigravity.google/docs/skills/)|`~/.agents/skills/regional-tree-criteria/`|新しい会話でスキル名と質問を入力|
|[Claude Code](https://code.claude.com/docs/en/skills)|`~/.claude/skills/regional-tree-criteria/`|ローカルで `/regional-tree-criteria` に続けて質問を入力|

Antigravity の単体IDEでは、作業フォルダ直下の `.agents/skills/regional-tree-criteria/` か、個人用の `~/.gemini/config/skills/regional-tree-criteria/` に置いてください。Claude Code でプロジェクトだけに適用する場合は、プロジェクト直下の `.claude/skills/regional-tree-criteria/` が配置先です。

## Claude Desktop・claude.ai

### Skills に登録する場合

1. Claude 側でコード実行とファイル作成の機能が有効か確認してください。組織の設定によっては Skills の有効化も必要です。このスキル自体に実行用プログラムは含まれません。
2. 「Plugins」→「Add」→「Upload plugin」で、スキルのフォルダを含む**配布用ZIPを展開せずに**選びます。「Customize」がある画面では「Skills」→「＋」→「Create skill」→「Upload a skill」が入口です。
3. 一覧で `regional-tree-criteria` を有効にし、新しい会話で試してください。デスクトップで登録画面が見つからない場合は、同じアカウントで claude.ai を開きます。

画面表示や管理者設定は[Claude の Skills ヘルプ](https://support.claude.com/en/articles/12512180-use-skills-in-claude)で確認できます。

### Projects の知識に追加する場合

[プロジェクトの知識](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)の「＋」から、展開した `SKILL.md`、`references/index.md`、該当地域のカード（例・`references/cards/osaka-city.md`）を追加してください。帳票を探す場合は `references/forms.json` も加えます。

プロジェクトの指示に「SKILL.md の手順に従い、index.md から対象カードを選び、出典を付けて回答。必要なカードが未添付ならファイル名を示して追加を依頼」と記入し、保存してください。索引だけではカードの本文は読めません。

## 動作確認の質問例

|質問|確認する点|
|---|---|
|大阪市所管の公園樹で、令和8年3月版のフォローアップ点検のD2は何を指す？|大阪港湾局の除外と、表6-1・本文6.5の両方の記載が出る。|
|北海道の平成30年2月版、街路樹の様式2で二次と三次の区分はどう違う？|B3が三次だけにあり、PDF頁と紙面頁を区別できる。|
|日立市の平和通りのサクラで、令和6年7月の計画では腐朽率40%ちょうどをどう扱う？|本文と表5の境界の違いを示し、優先撤去を断定しない。|

## AIを使わずに読む場合

GitHub で[地域と管理者の索引](references/index.md)を開き、発行主体名からカードへ進んでください。手元で読む場合も、展開した `references/index.md` をMarkdown対応のアプリで開けば同じ順にたどれます。
