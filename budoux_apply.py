# -*- coding: utf-8 -*-
"""文章に BudouX で文節区切り（ゼロ幅スペース）を入れ、文節の途中で改行されないようにします。
  ・トップページ : index.src.html を読み、index.html を生成します。文言を直すときは index.src.html を編集してください。
  ・下層ページ   : company.html などを直接書き換えます（何度実行しても結果は同じです）。
使い方: python3 budoux_apply.py   （通常は python3 build.py から自動で呼ばれます）
CSS 側の body{word-break:keep-all;overflow-wrap:anywhere} と組み合わせて働きます。"""
import budoux, re
from bs4 import BeautifulSoup, NavigableString, Comment
parser = budoux.load_default_japanese_parser()
ZW = "\u200b"
BRAND = "ユイノハ"  # 屋号の途中では改行させない
BRAND_RE = re.compile(ZW.join(BRAND).replace(ZW, ZW + "?"))
SKIP = ("script", "style", "title", "option", "textarea")

def seg(text):
    text = text.replace(ZW, "")  # 再実行しても二重に入らないようにする
    if not re.search(r"[ぁ-んァ-ン一-龥]", text): return text
    return BRAND_RE.sub(BRAND, ZW.join(parser.parse(text)))

def apply(src, dst):
    soup = BeautifulSoup(open(src, encoding="utf-8"), "html.parser")
    n = 0
    for node in list(soup.body.descendants):
        if not isinstance(node, NavigableString) or isinstance(node, Comment) or not node.strip(): continue
        if any(p.name in SKIP for p in node.parents): continue
        if "ms" in (node.parent.get("class") or []): continue  # アイコン名はそのまま
        node.replace_with(NavigableString(seg(str(node)))); n += 1
    open(dst, "w", encoding="utf-8").write(str(soup))
    print(dst, "segmented text nodes:", n)

apply("index.src.html", "index.html")
for name in ["company.html", "tokushoho.html", "privacy.html", "policy.html"]:
    apply(name, name)
