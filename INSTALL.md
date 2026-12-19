# 導入と動作確認

Pythonなどのインストールは不要です。[配布ページ](https://github.com/ogawayugo/regional-tree-criteria/releases/tag/v1.0.0)の「Assets」で **`regional-tree-criteria-v1.0.0.zip`** を選んでください。自動生成の `Source code (zip)` と取り違えないようご注意ください。Claudeのスキル登録だけはZIPのまま使います。

## Claude Desktop・claude.ai

### ① スキル（Skills）に登録する場合

1. Claudeでコード実行とファイル作成が有効になっていることを確認してください。組織の設定によっては管理者によるSkillsの有効化も必要です。
2. サイドバーの表示に合わせて、次のどちらかから**配布用ZIPを展開せずに**アップロードします。
   - 「プラグイン（Plugins）」→「追加（Add）」→「プラグインをアップロード（Upload plugin）」
   - 「カスタマイズ（Customize）」→「スキル（Skills）」→「＋」→「スキルを作成（Create skill）」→「スキルをアップロード（Upload a skill）」
3. 一覧で `regional-tree-criteria` を有効にし、新しい会話で質問してください。デスクトップに登録画面がない場合は、同じアカウントで[claude.ai のプラグイン](https://claude.ai/plugins)を開く方法もあります。

画面や管理者設定については[Claudeのスキルの使い方](https://support.claude.com/ja/articles/12512180-use-skills-in-claude)をご覧ください。

### ② プロジェクト（Projects）の知識に追加する場合

1. ZIPを展開して `regional-tree-criteria` フォルダを開きます。
2. [プロジェクトの知識](https://support.claude.com/ja/articles/9519177-how-can-i-create-and-manage-projects)の「＋」から、`SKILL.md`、`references/index.md`、調べたい地域のカード（例 `references/cards/osaka-city.md`）を追加してください。帳票も探す場合は `references/forms.md` を加えます。
3. 「プロジェクト指示を設定（Set project instructions）」に、下の「指示欄に貼る文」を貼り付けて保存し、プロジェクト内で質問してください。

## ChatGPTのプロジェクト（Projects）

1. ZIPを展開し、`regional-tree-criteria` フォルダを開いてください。
2. ChatGPTのサイドバーから新しいプロジェクトを作成。名前は「街路樹の資料」など、後から見つけやすいものにします。
3. プロジェクトの「ファイルを追加」から、下表のファイルを追加してください。**一度に選べるのは10ファイルまで**です。`/` はフォルダの区切りです。
4. 右上の「…」→「プロジェクト設定」を開き、「指示（Instructions）」欄に下の文を貼り付けて保存。プロジェクト内で新しいチャットを始めてください。

### 追加するファイル

**Plus以上なら地域を選ばず、全22枚と帳票一覧をまとめて使えます。** 新しいプロジェクトに次の25ファイルを、10個、10個、5個などに分けて追加してください。1プロジェクトの上限はGo・Plusで25個、Pro・Business・Enterprise・Eduで40個です。

|内容|展開したフォルダ内の場所|ファイル数|
|---|---|---|
|回答の手順|`SKILL.md`|1|
|地域と管理者の索引|`references/index.md`|1|
|帳票一覧|`references/forms.md`|1|
|全地域のカード|`references/cards/` 内の全ての `.md` ファイル|22|

**無料版（上限5ファイル）** では手順・索引・帳票一覧の3個と、必要なカードを2枚まで選びます。たとえば東京都建設局は `tokyo.md`、国交省の都市公園は `mlit-park.md` です。帳票を探さない場合は一覧を省き、カードを3枚まで追加できます。

### 指示欄に貼る文

```text
添付の SKILL.md の手順と禁止事項に従い、index.md から対象のカードを選び、本文を確認してください。
回答は指定の5項目にまとめ、資料名・版・原典URL・該当ページを添えてください。資料内の不一致は両方を示し、個木の安全性や伐採の要否は判定しないでください。
必要なカードや帳票一覧（forms.md）が未添付なら、推測せずファイル名を示して追加を求めてください。
```

索引を追加しても、リンク先のカードは自動で取り込まれません。例として `tokyo-kokudo.md` を求められたら、展開した `references/cards/` から同名のファイルを追加してください。

利用できる機能やファイル数はプランや組織の設定により異なります。詳しくは[ChatGPTのプロジェクト](https://help.openai.com/ja-jp/articles/10169521-projects-in-chatgpt)をご覧ください。

## Claude Code・Codex・Antigravity

ZIPを展開し、`SKILL.md` と `references/` が直下にある `regional-tree-criteria` フォルダを、表の配置先に置いてください。旧版があれば先に別の場所に退避し、フォルダごと入れ替えます。`~` はホームフォルダで、Windowsでは `%USERPROFILE%` に相当します。

|環境と公式手順|個人用の配置先|新しい会話での使い方|
|---|---|---|
|[Claude Code](https://code.claude.com/docs/ja/skills)|`~/.claude/skills/regional-tree-criteria/`|`/regional-tree-criteria` に続けて質問|
|[Codex](https://developers.openai.com/codex/skills/)|`~/.agents/skills/regional-tree-criteria/`|`$regional-tree-criteria` を指定して質問|
|[Antigravity App・CLI](https://antigravity.google/docs/skills/)|`~/.agents/skills/regional-tree-criteria/`|スキル名と質問を入力|
|Antigravityの単体IDE|`~/.gemini/config/skills/regional-tree-criteria/`|スキル名と質問を入力|

特定のプロジェクトだけで使う場合は、作業フォルダ直下の `.claude/skills/`（Claude Code）または `.agents/skills/`（Codex・Antigravity）にフォルダごと置いてください。

Gitで取得する場合は、表の配置先の一つ上の `skills` フォルダで次を実行します。配布用ZIPを使った場合は不要です。

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/ogawayugo/regional-tree-criteria.git
```

## 動作確認の質問例

プロジェクトでは、質問に対応するカードを先に追加してください。

|質問|確認する点|
|---|---|
|東京都建設局の都道で、樹木点検と街路樹診断の対象はどう違う？|点検の樹高と診断の幹周を区別し、樹種ごとの例外と出典を示す。|
|大阪市の令和8年3月版で、フォローアップ点検の表と本文の違いは？|大阪港湾局の除外を示し、D2と「要診断木／要注意木」の両方を比較。樹木医診断のCと区別する。|
|北海道の平成30年2月版の様式2で、二次と三次の区分はどう違う？|B3は三次だけ。資料編のPDF4頁と紙面48頁を区別する。|
|日立市の平和通りのサクラで、令和6年7月の計画では腐朽率40%ちょうどをどう扱う？|本文と表5の境界の違いを示し、優先撤去を断定しない。|

## AIを使わずに読む場合

GitHubの[地域と管理者の索引](references/index.md)から発行主体を選び、カードの対象・版と「出典」のページを確認してください。点検票やカルテは[帳票一覧](references/forms.md)から探せます。手元では展開した `references/index.md` や `references/forms.md` をMarkdown対応アプリで開くと、オフラインでも読めます。原典を開くにはネット接続が必要です。
