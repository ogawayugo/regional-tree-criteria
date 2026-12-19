# 台帳の更新と配布前の検査

保守にはPython 3.9以上の標準ライブラリを使います。以下はすべてリポジトリ直下で実行してください。

## 原典を確認して台帳を更新

- [基準台帳](../references/criteria.json)（schema v2）を編集します。カードと索引は自動生成のため、直接編集すると次の生成で上書きされます。
- 資料の版、公式URL、取得ファイルのSHA-256を確認し、各項目の出典を `doc_id` で結びます。PDF頁と紙面頁、節・表・図やシート名、照合日 `checked_at`、確認範囲 `verification` を記録してください。保存原本の場合はその旨を明記し、URLの応答と区別します。
- 項目の状態は `checked`（照合済み）、`conflict`（資料内不一致）、`boundary`（収録範囲の限界）のいずれかです。常に示す項目は `always_show`、併記先は `must_show_with` で指定してください。
- 帳票の所在は[帳票台帳](../references/forms.json)で管理します。原票の表題・様式番号を `name` に、各出典の資料名を `title` に記録してください。同じURLの資料名はカードと台帳で統一します。過去の適用例、個別発注、製品見本は用途と制約も確認してください。

## 再生成・検査・配布用ZIPの作成

```sh
python tools/check.py --build
python tools/check.py
python tools/check.py --links
python tools/check.py --pack regional-tree-criteria-v1.0.0.zip
```

`--build` はカード、索引、[帳票一覧](../references/forms.md)を再生成し、引数なしでは台帳と生成結果、配布対象、文面、相対リンクをオフラインで検査します。差分を読み、数値や例外が原典どおりか確認してください。

外部へ接続するのは `--links` のみです。台帳のURLのHTTP応答を `link_check` の記録（省略時は200）と比較します。相違があれば移転・改訂・掲載再開を調べてください。応答だけでは資料の内容や現行性は分かりません。

`--pack` は検査後に指定先のZIPを作成または上書きし、SHA-256を表示します。中身は `regional-tree-criteria/` 以下の `SKILL.md`、`INSTALL.md`、`NOTICE.md`、`LICENSE`、索引、カード、帳票一覧、両台帳です。原典ファイルや保守ツールは含めません。
