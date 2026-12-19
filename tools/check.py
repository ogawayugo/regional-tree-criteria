"""台帳からカード、索引、帳票一覧を生成し、出典と配布物を検査する。"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references"
NAME = "regional-tree-criteria"
PREFS = """北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県
新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県
鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県""".split()
STATUS = {"checked": "原典照合済み", "conflict": "⚠️ 資料内不一致", "boundary": "収録範囲の限界"}
SCOPES = {"issuer_manual": "自治体の手引・指針", "regional_national_manual": "直轄国道の事務所別様式",
          "national_reference": "国の参考様式", "individual_contract": "個別発注",
          "historical_case": "過去の事例", "product_example": "民間製品の見本"}
FORM_STATUS = {"editable_original": "編集用原本", "pdf_form": "PDF様式", "pdf_example": "PDF記入例",
               "historical_example": "過去の記入例", "historical_form": "過去の様式", "image_example": "見本画像"}
FORBIDDEN = ("AI" + "診断", "診断" + "保証", "樹木医が" + "作った", "ゼロ知識" + "暗号化", "運営も" + "読めない")

def require(ok, where):
    if not ok:
        raise ValueError(where)

def string(x):
    return isinstance(x, str) and x.strip() and "\n" not in x

def fields(obj, names):
    for key in names.split():
        require(string(obj.get(key)), f"{obj.get('id', obj.get('doc_id', '項目'))} / {key}")

def rows(items, key="id"):
    require(isinstance(items, list) and items, key + " の配列が必要")
    for item in items:
        fields(item, key)
    result = {item[key]: item for item in items}
    require(len(result) == len(items), key + " が重複")
    return result

def strings(values):
    return isinstance(values, list) and all(map(string, values)) and len(set(values)) == len(values)

def page(x):
    return (type(x) is int and x > 0) or (string(x) and re.search(r"[1-9]", x))

def validate(data, forms):
    require(data["schema_version"] == 2, "schema_version")
    fields(data, "limitations")
    cards = rows(data["cards"])
    sources = []
    for key, c in cards.items():
        require(re.fullmatch("[a-z0-9-]+", key) and c["prefecture"] in PREFS + ["全国"], key)
        fields(c, "issuer issuer_kind scope verification")
        require("status" not in c or c["status"] in STATUS, key + " status")
        for k in ("facilities", "stages", "not_same_as", "boundaries"):
            require(strings(c[k]) and (c[k] or k in ("not_same_as", "boundaries")), f"{key} / {k}")
        docs = rows(c["documents"], "doc_id")
        sources.extend(docs.values())
        for d in docs.values():
            fields(d, "title edition url sha256")
            require(re.fullmatch("[a-f0-9]{64}", d["sha256"]), key + " SHA-256")
        facts = rows(c["facts"])
        for fid, f in facts.items():
            fields(f, "kind stage text status")
            require(f["status"] in STATUS, fid + " 照合状態 " + f["status"])
            require(type(f.get("always_show", False)) is bool, fid)
            require(type(f.get("index", True)) is bool, fid + " index")
            require(strings(f["facility"]) and f["facility"] and set(f["facility"]) <= set(c["facilities"]), fid)
            require(f["stage"] in ("共通", *c["stages"], "・".join(c["stages"])), fid + " 段階")
            peers = f.get("must_show_with", [])
            require(strings(peers) and set(peers) <= facts.keys() - {fid} and strings(f.get("do_not", [])), fid)
            require(peers or f["status"] != "conflict", fid + " 不一致の併記先")
            require(isinstance(f["sources"], list) and f["sources"], fid + " 出典")
            for s in f["sources"]:
                require(s["doc_id"] in docs, fid + " doc_id")
                for k in ("pdf_page", "printed_page", "section", "sheet"):
                    if k in s:
                        require((page if k.endswith("page") else string)(s[k]), fid + " / " + k)
                require(location(s), fid + " 出典位置")
                fields(s, "checked_at verification")
                require(date.fromisoformat(s["checked_at"]).isoformat() == s["checked_at"], fid + " checked_at")
    titles = {d["url"]: d["title"] for d in sources}
    for fid, f in rows(forms).items():
        fields(f, "profile_id issuer prefecture name stage_label scope status verified_at")
        date.fromisoformat(f["verified_at"])
        require(f["scope"] in SCOPES and f["status"] in FORM_STATUS, fid)
        require(f["prefecture"] in PREFS + ["全国"] and strings(f["limitations"]), fid)
        require(isinstance(f["sources"], list) and f["sources"], fid)
        sources.extend(f["sources"])
        for s in f["sources"]:
            fields(s, "url title edition")
            require(titles.setdefault(s["url"], s["title"]) == s["title"], fid + " 同一URLの資料名が不一致")
            positions = ("pdf_pages", "printed_pages", "example_pdf_pages")
            for k in positions:
                values = s.get(k)
                require(values is None or isinstance(values, list) and all(map(page, values)), fid + " / " + k)
            require(any(s.get(k) for k in positions) or string(s.get("sheet")) or string(s.get("section")), fid)
    urls = {d["landing"]: 200 for d in sources if "landing" in d}
    for d in sources:
        url = d["url"]
        if "link_check" in d:
            date.fromisoformat(d["link_check"]["date"])
            status = d["link_check"]["status"]
            require(100 <= status <= 599 and urls.setdefault(url, status) == status, "link_check " + url)
    urls = {d["url"]: 200 for d in sources} | urls
    for url in urls:
        p = urlsplit(url)
        require(p.scheme == "https" and p.hostname and p.username is None and p.port != 0
                and re.fullmatch(r"[\w-]+(?:\.[\w-]+)+", p.hostname) and not re.search(r"[\s\\]", url), "不正な出典URL")
    return cards, urls

def location(s):
    parts = [f"PDF{s['pdf_page']}頁"] if "pdf_page" in s else []
    if "printed_page" in s:
        value = str(s["printed_page"])
        parts.append(value if "p" in value else f"紙面{value}頁")
    return "／".join(parts + [s[k] for k in ("section", "sheet") if k in s])

def citation(s, doc):
    first_page = re.match(r"[1-9]\d*", str(s.get("pdf_page", "")))
    url = doc["url"] + (f"#page={first_page[0]}" if first_page else "")
    title = f"{doc['title']}（{doc['edition']}）"
    return f"[{title} {location(s)}]({url})"

def documents(docs):
    lines = ["## 収録資料"]
    for d in docs.values():
        note = "／" + d["edition_note"] if "edition_note" in d else ""
        info = f"- [{d['title']}]({d['url']})（{d['edition']}{note}）"
        if "landing" in d:
            info += f" [配布元]({d['landing']})"
        if "page_offset" in d:
            info += "　" + d["page_offset"]
        link = d.get("link_check")
        if not link:
            state = "リンク確認記録なし"
        elif link["status"] == 200:
            state = f"リンク確認済み（{link['date']}）"
        else:
            state = f"⚠️ 公式掲載を確認できず（{link['date']}確認）"
        lines.append(info + "　" + state)
    return lines

def render_card(c, limits):
    docs = {d["doc_id"]: d for d in c["documents"]}
    facts = sorted(c["facts"], key=lambda f: not f.get("always_show"))
    numbers = {f["id"]: i for i, f in enumerate(facts, 1)}
    region = f"（{c['prefecture']}）" if c["issuer"] != c["prefecture"] else ""
    lines = [f"# {c['issuer']}{region}", f"**対象**　{c['scope']}"]
    scopes = {f.get("scope") for f in facts}
    shared = facts[0].get("scope") if len(scopes) == 1 else None
    if shared and not facts[0].get("always_show"):
        lines.append(shared + "（" + "・".join(c["facilities"]) + "）")
    if c["not_same_as"]:
        lines.append("**別の管理者・発行主体**　" + "、".join(c["not_same_as"]))
    if facts[0].get("always_show"):
        lines.append("## 適用範囲と除外条件")
    split = len(lines)
    for f in facts:
        label = "必ず提示" if f.get("always_show") else f["stage"]
        kind = "" if f["kind"] == "資料内不一致" else "／" + f["kind"]
        lines.append(f"### {numbers[f['id']]}. {label}{kind}　{STATUS[f['status']]}")
        if f.get("scope") and not shared:
            lines.append(f["scope"] + "（" + "・".join(f["facility"]) + "）")
        lines.append(f["text"])
        for s in f["sources"]:
            when = "（" + s["checked_at"] + " 照合）"
            lines.append("出典　" + citation(s, docs[s["doc_id"]]) + when)
        if f.get("must_show_with"):
            lines.append("**必ず併記**　" + "、".join(f"項目{numbers[i]}" for i in f["must_show_with"]))
        lines.extend(f.get("do_not", []))
        if f.get("always_show"):
            split = len(lines)
    heading = ["## 段階別の記載"] if split < len(lines) else []
    lines[split:split] = [*documents(docs), c["verification"], *heading]
    notes = dict.fromkeys(s["verification"] for f in facts for s in f["sources"])
    # 定型の注意は収録資料と末尾にもあるため、個別の照合記録だけを補足する。
    notes.pop("該当箇所を原典と照合。個別契約への適用は未確認。", None)
    notes.pop(c["verification"], None)
    if notes:
        lines.extend(["## 原典照合の範囲", *notes])
    lines.extend(["## 未収録・未確認の範囲", *c["boundaries"], limits,
                  "最新版・個別契約への適用は要確認。[帳票一覧](../forms.md)でも発行主体・版・位置を照合する。",
                  "[地域と管理者の索引へ](../index.md)"])
    return "\n\n".join(lines) + "\n"

def render_index(cards, forms):
    lines = ["# 地域と管理者の索引", "", f"全{len(cards)}カード。市の資料には手順や帳票だけのものも含む。",
             "発行主体のリンクから対象・版・例外を確認する。要点だけで適用を決めない。", "",
             "|所在|発行主体・カード|対象施設／段階|要点|該当箇所|", "|---|---|---|---|---|"]
    by_pref = {p: [] for p in PREFS}
    pairs = []
    for key, c in cards.items():
        link = f"[{c['issuer']}](cards/{key}.md)"
        if c.get("status") == "boundary":
            link += "（判定基準未収録）"
        if c["prefecture"] in by_pref:
            by_pref[c["prefecture"]].append(link)
        if c["not_same_as"]:
            pairs.append(f"|{link}|{'、'.join(c['not_same_as'])}|{c['scope']}|")
        selected = [f for f in c["facts"] if f.get("index", True) or f["status"] == "conflict" or f.get("always_show")]
        summary = "<br>".join(("⚠️ " if f["status"] == "conflict" else "") + f["text"].split("。")[0] for f in selected)
        titles = {d["doc_id"]: d.get("short_title", "") for d in c["documents"]}
        refs = (s for f in selected for s in f["sources"])
        where = "<br>".join(dict.fromkeys(titles[s["doc_id"]] + (f"PDF{s['pdf_page']}頁" if "pdf_page" in s else location(s)) for s in refs))
        target = "・".join(c["facilities"]) + "／" + "・".join(c["stages"])
        lines.append(f"|{c['prefecture']}|{link}|{target}|{summary}|{where}|")
    lines.extend(["", "## 混同しやすい管理者・発行主体", "", "|カード|区別する相手|収録対象|", "|---|---|---|", *pairs,
                  "", "## 47都道府県の収録状況", "", "市のカードも含む。県内に収録があっても、県発行とは限らない。",
                  "未収録は、その自治体に基準が存在しないという意味ではない。全国の資料と帳票だけの収録は表の対象外。",
                  "", "|都道府県|収録した発行主体|", "|---|---|"])
    lines.extend(f"|{p}|{'、'.join(items) or '未収録'}|" for p, items in by_pref.items())
    extra = [f for f in forms if f["profile_id"] not in cards]
    names = {"nilim-1059": "国総研1059号", "nilim-669": "国総研669号", "pml-gairojyu-note": "民間製品の見本"}
    issuers = "、".join(dict.fromkeys(names.get(f["profile_id"], f["issuer"]) for f in extra))
    lines.extend(["", "## 帳票・カルテの所在", "", f"[帳票一覧](forms.md)の全{len(forms)}件から発行主体・版・段階・様式名を照合する。",
                  f"カード外の{len(extra)}件（{issuers}）も含む。帳票だけから判定基準を推定しない。",
                  "", "[基準台帳](criteria.json)からカードと索引を、[帳票台帳](forms.json)から帳票一覧を生成。"])
    return "\n".join(lines) + "\n"

def form_source(s):
    parts = []
    for key, label in (("pdf_pages", "PDF"), ("printed_pages", "紙面"), ("example_pdf_pages", "記入例PDF")):
        if s.get(key):
            parts.append(label + "・".join(map(str, s[key])) + "頁")
    if s.get("sheet"):
        parts.append("シート「" + s["sheet"] + "」")
    if s.get("section"):
        parts.append(s["section"])
    pages = s.get("pdf_pages") or s.get("example_pdf_pages")
    url = s["url"] + (f"#page={pages[0]}" if pages else "")
    role = s["role"] + "　" if s.get("role") else ""
    return f"{role}[{s['title']}（{s['edition']}） {'／'.join(parts)}]({url})"

def render_forms(forms):
    lines = [f"# 点検票・診断カルテの一覧（全{len(forms)}件）", "",
             "発行主体や帳票名でページ内を検索し、資料名のリンクから原典を開く。PDF頁はファイルの先頭から数え、紙面頁は印刷された番号を示す。", "",
             "## 凡例", "", "自治体の手引・指針と直轄国道の事務所別様式は、管理者と版を確認する。国の参考様式は、契約での指定を意味しない。",
             "個別発注はその契約に限る。過去の事例や民間製品の見本は現行の指定様式として扱わない。記入例と編集用原本を区別する。", "",
             "## 位置づけ別の帳票一覧", "",
             "|位置づけ・形式|発行主体|帳票名|段階|資料名・版・出典位置|注意事項|", "|---|---|---|---|---|---|"]
    order = {key: n for n, key in enumerate(SCOPES)}
    for f in sorted(forms, key=lambda f: (order[f["scope"]], f["issuer"])):
        kind = SCOPES[f["scope"]] + "<br>" + FORM_STATUS[f["status"]]
        sources = "<br>".join(map(form_source, f["sources"]))
        notes = "<br>".join(f["limitations"]) or "—"
        cells = (kind, f["issuer"], f["name"], f["stage_label"], sources, notes)
        lines.append("|" + "|".join(x.replace("|", r"\|") for x in cells) + "|")
    return "\n".join(lines + ["", "[地域と管理者の索引](index.md)　[帳票台帳（JSON）](forms.json)", ""])

# 単に再生成しても見逃す、旧根拠台帳の重要な記載と併記条件。
def regression(cards, pages):
    required = {
        "osaka-city": {
            "osaka.scope": "大阪市樹木管理者の街路樹・公園樹",
            "osaka.exclusion": "大阪港湾局所管の街路樹・臨港緑地等は適用対象から除外",
            "osaka.inspection": "樹木点検の区分はA/B/要診断木/D2。",
            "osaka.target": "点検・フォローアップで要診断木となった高木",
            "osaka.overall": "樹木医診断の総合判定はA/B/C/D1/D2の5区分で、表5-12の注記ではB～D2が基本、Aの基準は参考。",
            "osaka.followup": "フォローアップ点検の区分はB/要診断木/D2。",
            "osaka.conflict": "表6-1の「要診断木」は同頁6.5の本文で「要注意木」、D2は表で「危険木」、本文で「枯死」"},
        "hokkaido": {
            "hokkaido.main-first": "一次はA～D", "hokkaido.main-second": "二次はA/B1/B2/C",
            "hokkaido.second": "様式2の二次診断欄はA/B1/B2/C。",
            "hokkaido.third": "様式2の三次診断欄はA/B1/B2/B3/C。B3を含む。"},
        "hitachi": {
            "hitachi.text": "早期・優先撤去の選定条件の本文は腐朽率40%超。",
            "hitachi.table": "表5では腐朽空洞率40%以上が機器診断のC。",
            "hitachi.conflict": "40%ちょうどは本文の条件と表5の境界が一致しない。優先撤去への適用は確定せず、管理者への確認が必要。",
            "hitachi.figure3-table6": "図3の機器診断では40%以上がC。表6の総合判定でもCの条件の一つに腐朽空洞率40%以上"}}
    seen = {}
    for key, checks in required.items():
        facts = rows(cards[key]["facts"])
        docs = rows(cards[key]["documents"], "doc_id")
        body = pages[REF / "cards" / (key + ".md")]
        for fid, fragment in checks.items():
            f = facts[fid]
            status = "conflict" if fid.endswith(".conflict") else "checked"
            require(f["status"] == status and fragment in f["text"] and f["text"] in body, fid)
            if fid in ("osaka.scope", "osaka.exclusion"):
                require(f.get("always_show"), fid + " 常時表示")
            fields(f, "scope topic")
            if status == "conflict":
                sides = [s for i in f["must_show_with"] for s in facts[i]["sources"]]
                require(all(s in f["sources"] for s in sides), fid + " 不一致の出典")
            for s in f["sources"]:
                doc = docs[s["doc_id"]]
                require(seen.setdefault(s["source_id"], s) == s, fid + " 同一出典の不整合")
                require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", s["checked_at"]) and s["section"], fid)
                require(s["printed_page"] and s["pdf_page"] and citation(s, doc) in body, fid)
        for group in ({"osaka.target", "osaka.overall"}, {"osaka.followup", "osaka.conflict"},
                      {"hitachi.text", "hitachi.table", "hitachi.conflict"}):
            for fid in group & facts.keys():
                require(group - {fid} <= set(facts[fid]["must_show_with"]), fid + " 併記")
    positions = {k: (s["pdf_page"], s["printed_page"]) for k, s in seen.items()}
    require(positions == {"osaka-scope": (4, "1"), "osaka-inspection": (35, "32"), "osaka-target": (1, "33"),
                          "osaka-overall": (14, "46"), "osaka-followup": (16, "48"), "hokkaido-form": (4, "48"),
                          "hokkaido-first": (10, "8"), "hokkaido-second": (42, "40"),
                          "hitachi-text": (4, "2"), "hitachi-table": (12, "10"),
                          "hitachi-figure3": (13, "11"), "hitachi-table6": (14, "12")}, "照合済み12出典の頁")

def inspect_files(package):
    for path in package | {ROOT / "README.md"}:
        require(path.is_file() and not path.is_symlink(), f"配布・案内ファイルの欠落またはシンボリックリンク {path.name}")
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    header = re.match(r"---\nname: regional-tree-criteria\ndescription: ([^\n<>]{1,1024})\n---\n", skill)
    require(header and all(w in header[1] for w in ("街路樹", "公園樹", "出典"))
            and not re.search(r"^(?!\w)|:\s|\s#", header[1]), "SKILL.md frontmatter")
    require(len(skill.splitlines()) <= 150, "SKILL.md 行数")
    paths = package | set(ROOT.glob("*.md")) | set(REF.rglob("*")) | set((ROOT / "tools").rglob("*"))
    if (ROOT / ".git").exists():
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8")
        paths.update(ROOT / p for p in tracked.split("\0") if p)
    for path in sorted(paths):
        if not path.is_file() or path.is_symlink() or "__pycache__" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        require(not any(term in text for term in FORBIDDEN), f"禁止表現 {path.name}")
        current = re.split(r"(?m)^## v0\.", text, maxsplit=1)[0] if path == ROOT / "CHANGELOG.md" else text
        require("試用" + "版" not in current, f"旧版の表記 {path.name}")
        require(not re.search(r"(?i)(?:\b[a-z]:[\\/]|/(?:users|home)/)", text), f"私的パス {path.name}")
        if path.suffix == ".md":
            targets = re.findall(r"\]\(([^)]+)\)", text) + re.findall(r"(?m)^\s*\[[^]]+\]:\s*(\S+)", text)
            for target in targets:
                p = urlsplit(target)
                if p.scheme in ("https", "http", "mailto") or not p.path:
                    continue
                dest = (path.parent / unquote(p.path)).resolve()
                require(dest.is_relative_to(ROOT) and dest.exists(), f"{path.name} リンク切れ {target}")
                require(path not in package or dest in package, f"{path.name} 配布外 {target}")

def pack(output, package):
    require(output.suffix.lower() == ".zip", "出力先に .zip を指定")
    with ZipFile(output, "w") as z:
        for path in sorted(package, key=Path.as_posix):
            info = ZipInfo(NAME + "/" + path.relative_to(ROOT).as_posix())
            info.create_system = 3
            z.writestr(info, path.read_bytes())
    print("SHA-256", hashlib.sha256(output.read_bytes()).hexdigest())

def check_links(urls):
    failures = 0
    for url, expected in sorted(urls.items()):
        try:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 regional-tree-criteria"}), timeout=20) as response:
                status = response.status
        except OSError as error:
            status = getattr(error, "code", str(error))
        failures += status != expected
        print(status, url, f"（記録 {expected}）" if expected != 200 or status != expected else "")
    require(not failures, f"HTTP応答が想定と異なるURL {failures}件")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true")
    mode.add_argument("--pack", type=Path)
    mode.add_argument("--links", action="store_true")
    args = parser.parse_args()
    data = json.loads((REF / "criteria.json").read_bytes())
    forms = json.loads((REF / "forms.json").read_bytes())
    cards, urls = validate(data, forms)
    pages = {REF / "cards" / (k + ".md"): render_card(c, data["limitations"]) for k, c in cards.items()}
    pages[REF / "index.md"] = render_index(cards, forms)
    pages[REF / "forms.md"] = render_forms(forms)
    regression(cards, pages)
    for path, content in pages.items():
        expected = content.encode("utf-8")
        if args.build:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(expected)
        require(path.read_bytes() == expected, f"{path.name} 再生成が必要")
    orphans = set((REF / "cards").rglob("*.md")) - pages.keys()
    require(not orphans, "孤立カード " + "、".join(p.name for p in orphans))
    package = set(pages) | {ROOT / n for n in ("SKILL.md", "NOTICE.md", "LICENSE", "INSTALL.md",
                                               "references/criteria.json", "references/forms.json")}
    inspect_files(package)
    if args.pack:
        pack(args.pack, package)
    if args.links:
        check_links(urls)
    print(f"OK {len(cards)} cards, {sum(len(c['facts']) for c in cards.values())} facts, {len(forms)} forms, {len(pages)} Markdown files")

if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        sys.exit(f"ERROR: {exc}")
