# 地域別の樹木診断基準

日本の街路樹・公園樹について、点検や診断の区分、適用条件、帳票の所在を原典の該当箇所までたどれる資料集とAI用スキルです。

**[試用版 v0.2.0](https://github.com/ogawayugo/regional-tree-criteria/releases/tag/v0.2.0)。行政の公式資料ではありません。** 個木の安全性や伐採の要否は判断できません。実際の業務では管理者・対象施設・発注仕様書の指定版を照合してください。

## 資料を探す

[地域と管理者の索引](references/index.md)で発行主体を選ぶと、カードに資料名、版、公式URL、該当ページや表番号がまとまっています。GitHubでも、手元に保存したMarkdownでも閲覧できます。AIで使う場合は[導入と動作確認](INSTALL.md)をご覧ください。参照時にPythonは不要です。

|収録内容|対象|
|---|---|
|22カード|5都道府県（埼玉県は沿革のみ）、14市、東京国道事務所、国土交通省の都市局と道路局|
|47都道府県の収録状況|県内の市の資料を含む。未収録でも基準が存在しないとは限らない。|
|[帳票台帳](references/forms.json) 84帳票|点検票・診断カルテなど。過去の適用例や民間製品の見本は出典と用途を区別して収録。|

### 管理者や段階で読み分ける例

- 都内の街路樹は、[東京都建設局](references/cards/tokyo.md)の都道と[東京国道事務所](references/cards/tokyo-kokudo.md)の管理区間で点検対象・実施者・区分が異なります。
- [道路局](references/cards/mlit-road.md)のA/B/Cは定期巡回の優先順位です。[都市局](references/cards/mlit-park.md)の都市公園では点検票と診断の総合判定例を分けて確認してください。
- [神奈川県](references/cards/kanagawa.md)のⅢ-2の伐採時期、[大阪市](references/cards/osaka-city.md)のフォローアップのD2、[日立市](references/cards/hitachi.md)の腐朽率40%ちょうどは、同じ資料の中に異なる記載があります。カードでは両方の出典をたどれます。

## 確認範囲と利用条件

2026年12月19日までの調査をもとに、原典と照合した箇所と過去の調査から引き継いだ箇所を区別しています。[埼玉県](references/cards/saitama.md)はマニュアルの沿革に限り、判定基準は未収録です。[京都市](references/cards/kyoto-city.md)の個別発注添付資料は同日の確認でHTTP 404となり、現在の公式掲載は確認できません。全資料の最新版や個別契約への適用は未確認です。

原典の複製は同梱していません。**本リポジトリ独自整理部分の再利用ライセンスは現時点で未設定です。** 詳しくは[出典と利用条件](NOTICE.md)をご覧ください。

## 保守と検査

カードの正本は[基準台帳](references/criteria.json)（schema v2）です。文書の版・URLと各項目の出典位置は `doc_id` で結び、常に示す項目を `always_show`、併記先を `must_show_with` に記録します。カードと索引を更新するときは正本と必要に応じて帳票台帳を編集し、リポジトリ直下で次のコマンドを実行してください。

```sh
python tools/check.py --build
python tools/check.py
python tools/check.py --pack regional-tree-criteria.zip
```

保守用の [tools/check.py](tools/check.py) に必要なのはPython 3.9以上の標準ライブラリだけです。`--build` で再生成し、引数なしで台帳と生成結果をオフライン検査できます。`--pack` は検査後に配布用ZIPを作成し、SHA-256を表示します。ZIPの中身はスキル、導入手順、利用条件と参照資料です。

台帳のURLへ接続するのは、任意の `python tools/check.py --links` を実行したときだけです。HTTP応答を `link_check` の記録（未記録なら200）と比較し、新たなリンク切れや掲載の再開を検知します。応答だけで資料の内容や現行性は検証できません。

修正の提案は[Issues](https://github.com/ogawayugo/regional-tree-criteria/issues)へ、カードID、版、該当箇所、確認した内容を添えてください。樹木の所在地や個人情報、非公開の契約資料は投稿しないでください。[過去の更新履歴](CHANGELOG.md)も参照できます。
