# 地域別の樹木診断基準

**[正式版 v1.0.0](https://github.com/ogawayugo/regional-tree-criteria/releases/tag/v1.0.0)**　利用にPythonなどのインストールは不要です。

日本の街路樹・公園樹の点検や診断で、基準やカルテの掲載ページを探すためのAI用スキルと資料集です。管理者・施設・点検や診断の段階・資料の版ごとに、判定区分や適用条件、原典のページや表番号をカードにまとめました。

行政の公式資料ではありません。個々の木の安全性や伐採の要否は判断できません。業務では発注仕様書の指定版と正誤表を確認し、必ず原典に当たってください。

## すぐ始める3ステップ

1. [配布ページ](https://github.com/ogawayugo/regional-tree-criteria/releases/tag/v1.0.0)の「Assets」から **`regional-tree-criteria-v1.0.0.zip`** をダウンロード。`Source code (zip)` は開発用のファイルを含む別のZIPです。
2. 普段使うAIに登録。ClaudeのスキルにはZIPのまま、ChatGPTのプロジェクトには展開して追加します。Plus以上なら全22枚のカードと帳票一覧、索引、手順書の計25ファイルが収まります。無料版での選び方やClaude Code、Codexの設定は[導入と動作確認](INSTALL.md)をご覧ください。
3. 日本語で質問。たとえば「東京都建設局の都道で、樹木点検と街路樹診断の対象はどう違う？　出典のページも教えて」と入力してください。

**AIを使わずに読む場合**は、GitHubの[地域と管理者の索引](references/index.md)から発行主体を選んでください。カードの「出典」や[帳票一覧](references/forms.md)の資料名から原典を開けます。

## 収録範囲と読み分けの例

[22枚のカード](references/index.md)に5都道府県・14市・東京国道事務所・国土交通省の道路局と都市局の資料を収録しました。索引には47都道府県の収録状況もあります。[帳票一覧](references/forms.md)は点検票や診断カルテなど84件。過去の適用例や民間製品の見本も区別して掲載しています。

|調べたいこと|読み分けのポイント|
|---|---|
|都内の街路樹はどの資料で点検する？|都道は[東京都建設局](references/cards/tokyo.md)、直轄国道のうち[東京国道事務所](references/cards/tokyo-kokudo.md)の管理区間は同事務所の資料を確認。対象木や点検者が異なります。|
|横浜市内の県道なら県の資料を使う？|市が管理する区間は[神奈川県のマニュアル](references/cards/kanagawa.md)の対象外です。路線名だけで決めず、調査区間の[道路管理者](https://www.pref.kanagawa.jp/docs/n5h/cnt/f704/p8050.html)を確認してください。|
|国交省のAは何を表す？|[道路局](references/cards/mlit-road.md)のA/B/Cは定期巡回の優先順位。[都市局の公園指針](references/cards/mlit-park.md)では、点検票の判定欄と診断の総合判定例A～Dを分けて読みます。|
|腐朽率が40%ちょうどなら？|[日立市の平和通り](references/cards/hitachi.md)では優先撤去の条件が本文で「腐朽率40%超」、機器診断のCが表5で「腐朽空洞率40%以上」。両方を示し、境界の扱いは管理者に確認してください。[大阪市のD2](references/cards/osaka-city.md)や[神奈川県のⅢ-2](references/cards/kanagawa.md)にも記載の違いがあります。|
|埼玉県のB3の定義は？|[埼玉県](references/cards/saitama.md)はマニュアルの沿革のみ。判定基準の本文は未収録のため、他地域の定義を当てはめず、発注者に指定版や貸与資料を確認してください。|

照合記録は2026年12月19日までのものです。[京都市の個別発注資料](references/cards/kyoto-city.md)は公式サイトでの掲載を確認できず、保存原本で照合しました。市全体への適用は未確認です。

## 利用条件・出典・誤記の連絡先

独自に整理した構成・要約・索引・台帳データはCC BY 4.0で利用できます。原典の権利は各発行元などに帰属し、原典自体は同梱していません。表示例と免責は[出典と利用条件](NOTICE.md)、適用範囲は[LICENSE](LICENSE)をご覧ください。

誤りを見つけた場合は[Issues](https://github.com/ogawayugo/regional-tree-criteria/issues)に、カード名、資料名と版、ページや表番号、原典と異なる点をお知らせください。**樹木の所在地・個人情報・非公開の契約資料は投稿しないでください。**

台帳の更新・検査手順は [tools/README.md](tools/README.md) を参照してください。
