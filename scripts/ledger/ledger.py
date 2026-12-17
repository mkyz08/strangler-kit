#!/usr/bin/env python3
r"""台帳（Markdownの表）の定型の追記・更新をする。手で書くと採番・列の位置・`|`の混入を誤りやすいため。

台帳への書き込みはオーケストレーターに一本化する（`CLAUDE.md`原則8・`docs/rules/parallel_sessions.md` §2）。
サブエージェントは使わない。実行はmainの作業ツリー（台帳が`docs/`にある場所）で行う。

使い方（`python3 -I scripts/ledger/ledger.py <サブコマンド> ...`。`--docs`で`docs/`の場所を変えられる）:

  finding-add   --unit SCR-001 --kind 現行のバグ --reporter legacy-analyzer --summary "..." --action "修正" [--info "..."] [--ref パス] [--id FND-ALL-44]
                課題台帳に1行追加する。IDは`FND-<unit>-<2桁連番>`を自動採番（--idで`FND-ALL-NN`等を指定）
  unit-set      --id SCR-001 [--status 完了] [--owner ""] [--note "..."]
                移行単位一覧（`units_inventory.md`）の行のステータス・担当・備考を更新する。--ownerに""で空にする
  decl-add      --class "`Customer`" --kind "既存の共通クラスの変更（...）" --unit SCR-001 --session A
                共通部品カタログの「作成中」の表に宣言を追加する（宣言日は今日）
  decl-remove   --unit SCR-001
                その単位の宣言をすべて消す（取り込み後）
  catalog-add   --section frontend|backend|batch --part "`X`" --kind サービス --place "`common`" --use "..." --unit SCR-001
                共通部品カタログの該当セクションの表に行を追加する
  table-use     --table Customer --unit "SCR-001（更新 C/U: email）" [--column 使用単位|作成した単位|変更した単位|備考]
                テーブル一覧の行の列の末尾に追記する（既定の列は使用単位）。--newで行がなければ作る場合は--physical・--note
  log-add       --kind Q|T --cols "日付|事項|回答|影響|未確認"
                検証記録の「QA」または「ツールキットへの反映事項」の表に、次のIDで行を追加する（`|`区切りの列を渡す）
  checklist-set --file docs/screens/SCR-001_.../06_checklist.md (--item 5 | --finding 3) --status "済（…）" [--section "再レビュー"]
                [--by migration-reviewer] [--date YYYY-MM-DD] [--note "..."]
                完了チェックリストの行を更新する。--itemは項目の表（#）の「状態」「実施者」「完了日」「備考」、--findingは指摘の表（No）の「対応状況」。
                番号は文字列でよい（`2-1`等）。同じ番号が複数の表（再レビューで足した節の表等）にあれば書き換えずに止まるので、
                --sectionで節の見出しの語を指定する。
                **「（人間）」の行（設計レビュー承認・リリース判定承認）は、ユーザーが承認したときだけ**オーケストレーターが記録する（サブエージェントは記入しない）
  check         重複したID（課題台帳）・「作成中」の取り残し・一覧類の表の列数の崩れ・表のセルの`\|`が`\ |`に崩れた行・
                見出しの無い表（表の外に置かれた行）・設計書の台帳IDのうち台帳に無いもの・仮のIDの残りを点検して表示する

どのサブコマンドも、書き込んだ行を標準出力に表示する。`|`を含む文字は全角の`｜`に直して書く。
"""
import argparse
import datetime
import os
import re
import sys
from pathlib import Path


def today():
    return datetime.date.today().isoformat()


def clean(s):
    return (s or "").replace("|", "｜").replace("\n", " ").strip()


class Doc:
    def __init__(self, path):
        self.path = Path(path)
        self.lines = self.path.read_text(encoding="utf-8").split("\n")

    def save(self):
        self.path.write_text("\n".join(self.lines), encoding="utf-8")

    def headers(self, *must_contain):
        return [i for i, l in enumerate(self.lines) if l.startswith("|") and all(m in l for m in must_contain)]

    def find_header(self, *must_contain, start=0):
        for i in range(start, len(self.lines)):
            l = self.lines[i]
            if l.startswith("|") and all(m in l for m in must_contain):
                return i
        raise SystemExit(f"{self.path.name}: 見出し行が見つかりません: {must_contain}")

    def table_rows(self, header_idx):
        """見出し行の次の区切り行を飛ばして、表の行のindexを返す"""
        i = header_idx + 1
        if i < len(self.lines) and re.match(r"^\|[\s\-:|]+\|?\s*$", self.lines[i]):
            i += 1
        rows = []
        while i < len(self.lines) and self.lines[i].startswith("|"):
            rows.append(i)
            i += 1
        return rows

    @staticmethod
    def cells(line):
        # セルの中の`\|`（エスケープした縦棒）とバッククォートの中の縦棒では区切らない
        # （区切ると列がずれ、書き戻したときに別の列を書き換える。姉妹版の検証で見つかった）
        return [c.strip() for c in split_cells(line)]

    @staticmethod
    def build(cells):
        return "| " + " | ".join(cells) + " |"


def docs_path(args, name):
    p = Path(args.docs) / name
    if not p.exists():
        raise SystemExit(f"{p} がありません。mainの作業ツリー（または--docs）で実行してください")
    return p


# ---- finding-add ----
def finding_add(a):
    d = Doc(docs_path(a, "findings_register.md"))
    h = d.find_header("| ID |", "分類", "発見者")
    rows = d.table_rows(h)
    ids = [d.cells(d.lines[i])[0] for i in rows]
    if a.id:
        new_id = a.id
        if new_id in ids:
            raise SystemExit(f"{new_id} は既にあります")
    else:
        pre = f"FND-{a.unit}-"
        nums = [int(x[len(pre):]) for x in ids if x.startswith(pre) and x[len(pre):].isdigit()]
        new_id = f"{pre}{(max(nums) if nums else 0) + 1:02d}"
    line = d.build([new_id, clean(a.kind), clean(a.reporter), a.date or today(), clean(a.unit),
                    clean(a.summary), clean(a.action), clean(a.info) or "—", clean(a.ref)])
    # 同じ単位の最後の行の後ろ。なければ表の末尾
    same = [i for i in rows if d.cells(d.lines[i])[0].startswith(f"FND-{a.unit}-")]
    at = (same[-1] if same else rows[-1]) + 1
    d.lines.insert(at, line)
    d.save()
    print(line)


# ---- unit-set ----
def unit_set(a):
    d = Doc(docs_path(a, "units_inventory.md"))
    h = d.find_header("| ID |", "ステータス", "担当")
    head = d.cells(d.lines[h])
    ci = {k: head.index(k) for k in ("ステータス", "担当", "備考")}
    for i in d.table_rows(h):
        c = d.cells(d.lines[i])
        if c[0] == a.id:
            if a.status is not None:
                c[ci["ステータス"]] = clean(a.status)
            if a.owner is not None:
                c[ci["担当"]] = clean(a.owner)
            if a.note is not None:
                c[ci["備考"]] = clean(a.note)
            d.lines[i] = d.build(c)
            d.save()
            print(d.lines[i])
            return
    raise SystemExit(f"{a.id} が見つかりません")


# ---- カタログ ----
def decl_header(d):
    return d.find_header("クラス", "移行単位", "セッション")


def decl_add(a):
    d = Doc(docs_path(a, "components_catalog.md"))
    h = decl_header(d)
    rows = d.table_rows(h)
    line = d.build([a.cls, clean(a.kind), clean(a.unit), clean(a.session), a.date or today()])
    at = (rows[-1] if rows else h + 1) + 1
    d.lines.insert(at, line)
    d.save()
    print(line)


def decl_remove(a):
    d = Doc(docs_path(a, "components_catalog.md"))
    h = decl_header(d)
    removed = []
    for i in reversed(d.table_rows(h)):
        c = d.cells(d.lines[i])
        if c[2] == a.unit:
            removed.append(d.lines.pop(i))
    d.save()
    print(f"{len(removed)}行を消しました")
    for l in reversed(removed):
        print(l)


SECTIONS = {"frontend": "## フロントエンド", "backend": "## バックエンド", "batch": "## バッチ"}


def catalog_add(a):
    d = Doc(docs_path(a, "components_catalog.md"))
    sec = next((i for i, l in enumerate(d.lines) if l.startswith(SECTIONS[a.section])), None)
    if sec is None:
        raise SystemExit(f"セクションが見つかりません: {SECTIONS[a.section]}")
    h = d.find_header("| 部品 |", "用途", "追加した単位", start=sec)
    rows = d.table_rows(h)
    line = d.build([a.part, clean(a.kind), clean(a.place), clean(a.use), clean(a.unit)])
    d.lines.insert((rows[-1] if rows else h + 1) + 1, line)
    d.save()
    print(line)


# ---- table-use ----
def table_use(a):
    d = Doc(docs_path(a, "tables_inventory.md"))
    h = d.find_header("| 現行テーブル |", "使用単位")
    head = d.cells(d.lines[h])
    col = head.index(a.column)
    for i in d.table_rows(h):
        c = d.cells(d.lines[i])
        if c[0] == a.table or c[1] == a.table:
            c[col] = (c[col] + "、" if c[col] else "") + clean(a.unit)
            d.lines[i] = d.build(c)
            d.save()
            print(d.lines[i])
            return
    if not a.new:
        raise SystemExit(f"{a.table} が見つかりません（新設なら--new --physical NAME）")
    c = ["—（新設）", clean(a.physical or a.table), "新設（データ移行なし）", "", "", "", clean(a.note)]
    c[col] = clean(a.unit)
    rows = d.table_rows(h)
    line = d.build(c)
    d.lines.insert(rows[-1] + 1, line)
    d.save()
    print(line)


# ---- log-add ----
def log_add(a):
    d = Doc(docs_path(a, "verification_log.md"))
    prefix = a.kind + "-"
    rows = [i for i, l in enumerate(d.lines) if re.match(rf"^\| {a.kind}-\d+ \|", l)]
    if not rows:
        raise SystemExit(f"{a.kind}-の行が見つかりません")
    nums = [int(re.match(rf"^\| {a.kind}-(\d+) \|", d.lines[i]).group(1)) for i in rows]
    new_id = f"{prefix}{max(nums) + 1:02d}"
    cols = [clean(x) for x in a.cols.split("|")]
    line = d.build([new_id] + cols)
    # 同じ表の最後の行（連続した行の末尾）に追加
    last = max(rows)
    d.lines.insert(last + 1, line)
    d.save()
    print(line)


FND_RE = re.compile(r"FND-[A-Z]+(?:-\d{3})?-\d{2}(?![\d-])")
PROVISIONAL_RE = re.compile(r"（新規候補）|台帳候補（仮|仮ID ?FND-|FND-[A-Z]+-[A-Z]-\d{2}|FND-[A-Z]+(?:-\d{3})?-\?\d*|[・、]\?\d+(?![\d.])")
LIST_DOCS = ["findings_register.md", "units_inventory.md", "tables_inventory.md", "components_catalog.md", "glossary.md"]
SEP_RE = re.compile(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?")


def split_cells(line):
    """表の1行をセルに分ける。バッククォートの中と`\\|`の縦棒は区切りにしない。"""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, tick, i = [], "", False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "\\|"
            i += 2
            continue
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            cells.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur)
    return cells


# ---- checklist-set ----
def checklist_set(a):
    d = Doc(a.file)
    if a.item is not None:
        hs = d.headers("| # |", "項目", "状態")
        key, num = "状態", a.item
    else:
        hs = d.headers("| No |", "指摘内容", "対応状況")
        key, num = "対応状況", a.finding
    if a.section:
        # 見出し（#で始まる行）に a.section を含む節の中の表だけを見る（再レビューで足した節等）
        sec = [i for i, l in enumerate(d.lines) if l.startswith("#") and a.section in l]
        if not sec:
            raise SystemExit(f"{d.path.name}: 見出しに「{a.section}」を含む節が見つかりません")
        start = sec[0]
        level = len(d.lines[start]) - len(d.lines[start].lstrip("#"))
        end = next((i for i in range(start + 1, len(d.lines))
                    if re.match(r"^(#+)\s", d.lines[i]) and len(re.match(r"^(#+)", d.lines[i]).group(1)) <= level),
                   len(d.lines))
        hs = [h for h in hs if start < h < end]
    if not hs:
        raise SystemExit(f"{d.path.name}: 表の見出し行が見つかりません（{'項目の表' if a.item is not None else '指摘の表'}）")
    # 番号が当たる表を探す（同じ番号が複数の表にあれば --section で節を指定させる。最初の表を黙って書き換えない）
    found = [(h, i) for h in hs for i in d.table_rows(h) if d.cells(d.lines[i])[0] == str(num)]
    if len(found) > 1:
        raise SystemExit(f"{num} の行が{len(found)}つの表にあります（{'・'.join(str(i + 1) + '行目' for _h, i in found)}）。"
                         "--section で節の見出しの語を指定してください")
    if not found:
        raise SystemExit(f"{num} の行が見つかりません")
    h, i = found[0]
    head = d.cells(d.lines[h])

    def idx(prefix):
        return next(j for j, x in enumerate(head) if x.startswith(prefix))

    c = d.cells(d.lines[i])
    c[idx(key)] = clean(a.status)
    if a.item is not None:
        if a.by is not None:
            c[idx("実施者")] = clean(a.by)
        c[idx("完了日")] = a.date or today()
        if a.note is not None:
            c[idx("備考")] = clean(a.note)
    d.lines[i] = d.build(c)
    d.save()
    print(d.lines[i])


# ---- check ----
def check(a):
    d = Doc(docs_path(a, "findings_register.md"))
    ids = [m.group(1) for l in d.lines for m in [re.match(r"^\| (FND-[A-Z0-9-]+) \|", l)] if m]
    dup = sorted({x for x in ids if ids.count(x) > 1})
    print("課題台帳の重複ID:", ", ".join(dup) if dup else "なし")
    c = Doc(docs_path(a, "components_catalog.md"))
    h = decl_header(c)
    left = [c.lines[i] for i in c.table_rows(h)]
    print("「作成中」の宣言:", f"{len(left)}行" if left else "なし")
    for l in left:
        print("  ", l[:120])
    # 一覧類の表で、行の列数が見出しの列数と違うもの（セルの余分・不足による表の崩れ）
    broken = []
    for name in LIST_DOCS:
        path = os.path.join(a.docs, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        n = None
        for no, line in enumerate(lines, 1):
            t = line.strip()
            if not t.startswith("|"):
                n = None
                continue
            if n is None:
                if no < len(lines) and SEP_RE.fullmatch(lines[no].strip()):
                    n = len(split_cells(t))
                continue
            if SEP_RE.fullmatch(t):
                continue
            k = len(split_cells(t))
            if k != n:
                broken.append(f"{name}:{no}（見出し{n}列・この行{k}列）")
    print("一覧類の表の列数:", "問題なし" if not broken else f"{len(broken)}件")
    for b in broken:
        print("  ", b)
    # docs/以下の.md（templates・rules・_workを除く）の表の崩れ
    escaped, orphan = [], []
    for root, dirs, files in os.walk(a.docs):
        dirs[:] = sorted(x for x in dirs if x not in ("templates", "rules", "_work"))
        for fn in sorted(files):
            if not fn.endswith(".md"):
                continue
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, a.docs)
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            fence = False
            for no, line in enumerate(lines, 1):
                if line.lstrip().startswith(("```", "~~~")):
                    fence = not fence
                if fence or not line.strip().startswith("|"):
                    continue
                # セルの中のエスケープした縦棒（`\|`）が`\ |`に崩れた行（`\|`が列の区切りになり、セルの文章が別の列にずれる）
                if re.search(r"\\ +\|", line):
                    escaped.append(f"{rel}:{no}")
                # 見出しの行と区切りの行の無い表（表の外に置かれた行。表の無い節に行だけを足した等）
                if no > 1 and lines[no - 2].strip().startswith("|"):
                    continue  # 表の途中の行
                if no < len(lines) and SEP_RE.fullmatch(lines[no].strip()):
                    continue  # 見出しの行
                orphan.append(f"{rel}:{no} {line.strip()[:60]}")
    print("表のセルの崩れた縦棒（`\\ |`。`\\|`の崩れ）:", "なし" if not escaped else f"{len(escaped)}件")
    for b in escaped:
        print("  ", b)
    print("見出しの無い表（表の外の行）:", "なし" if not orphan else f"{len(orphan)}件")
    for b in orphan:
        print("  ", b)
    # 設計書（docs/以下の.md。templates・rules・commonを除く）に書かれた台帳IDのうち台帳に無いもの・仮のIDの残り
    known = {m.group(1) for l in d.lines for m in [re.match(r"^\| (FND-[A-Z0-9-]+) \|", l)] if m}
    missing, provisional = [], []
    for root, dirs, files in os.walk(a.docs):
        dirs[:] = [x for x in dirs if x not in ("templates", "rules")]
        for fn in files:
            if not fn.endswith(".md") or fn in ("findings_register.md", "verification_log.md"):
                continue
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, a.docs)
            with open(path, encoding="utf-8") as f:
                for no, line in enumerate(f.read().splitlines(), 1):
                    if re.match(r"\|\s*\d{4}-\d{2}-\d{2}\s*\|", line):
                        continue  # 改訂履歴の行（訂正前のIDを記録していることがある）
                    for m in FND_RE.finditer(line):
                        if m.group(0) not in known:
                            missing.append(f"{rel}:{no} {m.group(0)}")
                    pm = PROVISIONAL_RE.search(line)
                    if pm:
                        provisional.append(f"{rel}:{no} {pm.group(0)}")
    print("設計書の台帳ID: 台帳に無いID", "なし" if not missing else f"{len(missing)}件")
    for b in missing[:40]:
        print("  ", b)
    print("設計書の仮の印（新規候補・仮ID）", "なし" if not provisional else f"{len(provisional)}件")
    for b in provisional[:40]:
        print("  ", b)


def main():
    p = argparse.ArgumentParser(description="台帳の定型の追記・更新", formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog=__doc__)
    p.add_argument("--docs", default="docs")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("finding-add")
    s.add_argument("--unit", required=True); s.add_argument("--kind", required=True)
    s.add_argument("--reporter", required=True); s.add_argument("--summary", required=True)
    s.add_argument("--action", required=True); s.add_argument("--info", default="")
    s.add_argument("--ref", default=""); s.add_argument("--id"); s.add_argument("--date")
    s.set_defaults(f=finding_add)

    s = sub.add_parser("unit-set")
    s.add_argument("--id", required=True); s.add_argument("--status"); s.add_argument("--owner"); s.add_argument("--note")
    s.set_defaults(f=unit_set)

    s = sub.add_parser("decl-add")
    s.add_argument("--class", dest="cls", required=True); s.add_argument("--kind", required=True)
    s.add_argument("--unit", required=True); s.add_argument("--session", required=True); s.add_argument("--date")
    s.set_defaults(f=decl_add)

    s = sub.add_parser("decl-remove")
    s.add_argument("--unit", required=True)
    s.set_defaults(f=decl_remove)

    s = sub.add_parser("catalog-add")
    s.add_argument("--section", choices=list(SECTIONS), required=True)
    s.add_argument("--part", required=True); s.add_argument("--kind", required=True)
    s.add_argument("--place", required=True); s.add_argument("--use", required=True); s.add_argument("--unit", required=True)
    s.set_defaults(f=catalog_add)

    s = sub.add_parser("table-use")
    s.add_argument("--table", required=True); s.add_argument("--unit", required=True)
    s.add_argument("--column", default="使用単位", choices=["使用単位", "作成した単位", "変更した単位", "備考"])
    s.add_argument("--new", action="store_true"); s.add_argument("--physical"); s.add_argument("--note", default="")
    s.set_defaults(f=table_use)

    s = sub.add_parser("log-add")
    s.add_argument("--kind", choices=["Q", "T"], required=True); s.add_argument("--cols", required=True)
    s.set_defaults(f=log_add)

    s = sub.add_parser("checklist-set")
    s.add_argument("--file", required=True)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--item", type=str)
    g.add_argument("--finding", type=str)
    s.add_argument("--section", help="見出しにこの語を含む節の中の表だけを見る（例: \"再レビュー\"）")
    s.add_argument("--status", required=True); s.add_argument("--by"); s.add_argument("--date"); s.add_argument("--note")
    s.set_defaults(f=checklist_set)

    s = sub.add_parser("check")
    s.set_defaults(f=check)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
