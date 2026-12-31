#!/usr/bin/env python3
"""저장소의 Markdown 문서를 docs/ 아래 HTML로 바꿉니다(GitHub Pages: main 브랜치 /docs).

실행: 저장소 루트에서  python site/build.py      (필요: python -m pip install -r site/requirements.txt)
원본 Markdown은 수정하지 않습니다. README.md → index.html, README.en.md → index.en.html, 그 밖의 문서는 소문자 이름의 .html이 됩니다.
임시 폴더에 먼저 만들고 링크·앵커·출력 경로를 검사한 뒤 통과했을 때만 docs/를 교체합니다.
"""
import datetime
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
REPO = "https://github.com/wikibook/claude-stock"
TITLE = "코딩 없이 시작하는 AI 주식 투자"
PUBLISH_DIRS = ("README.md", "setup/", "skills/", "telegram/")  # 공개 대상. 그 밖의 Markdown은 사이트에 넣지 않습니다.
PAIRS = {"README.md": "README.en.md"}  # 한국어 ↔ 영어 쌍(같은 폴더 안의 파일 이름)

TEXT = {
    "ko": {"lang_name": "한국어", "nav": [("skills/", "클로드 스킬"), ("setup/", "KIS Trading MCP"), ("telegram/", "텔레그램 알림")],
           "source": "GitHub에서 원본 보기", "footer": "《{site}》(위키북스) 실습 자료 · 교육 목적이며 공식 자료가 아닙니다 · 실습에는 모의투자 계좌만 사용합니다 · 원본 {date} 기준",
           "copy": "복사", "copied": "복사됨", "copy_label": "프롬프트 복사", "copy_ok": "프롬프트를 복사했습니다.",
           "copy_fail": "복사하지 못했습니다. 내용을 선택해 직접 복사합니다.", "tip": "안내", "toc": "목차"},
    "en": {"lang_name": "English", "nav": [("skills/", "Claude Skills (Korean)"), ("setup/", "KIS Trading MCP"), ("telegram/", "Telegram alerts")],
           "source": "View the source on GitHub", "footer": "Companion material for {site} (Wikibooks) · For education only; not official material · Use a paper-trading account only · Source as of {date}",
           "copy": "Copy", "copied": "Copied", "copy_label": "Copy prompt", "copy_ok": "Prompt copied.",
           "copy_fail": "Copy failed. Select the text and copy it manually.", "tip": "Tip", "toc": "Contents"},
}

PAGE = """<!DOCTYPE html>
<!-- site/build.py가 만든 파일입니다. 원본 Markdown을 고친 뒤 python site/build.py 를 실행합니다. -->
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header>
  <a class="brand" href="{root}">코딩 없이 시작하는 <b>AI 주식 투자</b></a>
  <nav>{nav}<a href="{repo}">GitHub</a>{switch}</nav>
</header>
<main class="page">
<article>
{content}
<p class="source"><a href="{source}">{source_label}</a></p>
</article>
{toc}
</main>
<footer>{footer} · <a href="{repo}/blob/main/LICENSE">MIT License</a></footer>
{script}
</body>
</html>
"""

# ```text 블록(독자가 AI에 붙여 넣는 상자)에만 복사 버튼을 붙입니다. 실제로 복사됐을 때만 '복사됨'을 표시합니다.
SCRIPT = """<script>
document.querySelectorAll("pre > code.language-text").forEach(code => {
  const pre = code.parentElement, t = document.documentElement.lang == "en" ? %s : %s;
  const b = document.createElement("button"), s = document.createElement("span");
  b.type = "button"; b.className = "copy"; b.textContent = t.copy; b.setAttribute("aria-label", t.copy_label);
  s.className = "copy-status"; s.setAttribute("role", "status"); s.setAttribute("aria-live", "polite");
  let timer;
  b.addEventListener("click", async () => {
    clearTimeout(timer);
    const value = code.textContent.trimEnd();
    let ok = false;
    try { await navigator.clipboard.writeText(value); ok = true; }
    catch { const sel = getSelection(); try { sel.selectAllChildren(code); ok = document.execCommand("copy") === true; } catch { ok = false; } finally { if (ok) sel.removeAllRanges(); } }
    b.textContent = ok ? t.copied : t.copy; s.textContent = ok ? t.copy_ok : t.copy_fail;
    if (ok) timer = setTimeout(() => { b.textContent = t.copy; s.textContent = ""; }, 2000);
  });
  pre.append(b, s);
});
</script>"""

HOME_H1 = '<h1 class="cover"><span class="blue">코딩 없이 시작하는</span><span class="red">AI 주식 투자</span></h1>'
CALLOUT = "callout-6f1c2b-%d"  # 본문에 나올 수 없는 토큰


def sources() -> list:
    """공개할 Markdown: git이 추적하는 파일 중 PUBLISH_DIRS 아래 것만. 추적되지 않은 메모는 사이트에 들어가지 않습니다.
    git 목록을 얻지 못하면 폴더를 뒤지지 않고 빌드를 중단합니다(SystemExit)."""
    try:
        files = subprocess.run(["git", "ls-files", "-z", "--", "*.md"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0")
    except (OSError, subprocess.CalledProcessError) as e:
        raise SystemExit(f"git 추적 파일 목록을 얻지 못해 빌드를 중단합니다({e}). git 저장소 안에서 실행합니다.")
    files = sorted(f for f in files if f and f.startswith(PUBLISH_DIRS) and not (ROOT / f).is_symlink() and (ROOT / f).is_file())
    if "README.md" not in files:
        raise SystemExit("README.md가 추적 파일 목록에 없어 빌드를 중단합니다.")
    return files


def out_path(md: str) -> str:
    """원본 경로 → 출력 경로. README.md→index.html, README.en.md→index.en.html, 나머지는 소문자 이름."""
    p = Path(md)
    name = {"README.md": "index.html", "README.en.md": "index.en.html"}.get(p.name, p.name.lower()[:-3] + ".html")
    return (p.parent / name).as_posix()


def slugify(text: str, sep: str = "-") -> str:
    """GitHub와 비슷한 기본 슬러그. 같은 제목이 겹치면 GitHub처럼 -1, -2를 붙입니다(dedupe_ids)."""
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return re.sub(r"\s+", sep, text)


def dedupe_ids(body: str, *others: str) -> list:
    """python-markdown은 겹치는 제목에 _1을 붙입니다. GitHub와 같은 -1 형식으로 바꿉니다(목차 등 다른 조각의 링크도 함께)."""
    ids = re.findall(r'<h[1-6] id="([^"]+)"', body)
    parts = [body, *others]
    for i in ids:
        m = re.match(r"^(.*)_(\d+)$", i)
        if m and m.group(1) in ids:
            new = f"{m.group(1)}-{m.group(2)}"
            parts = [p.replace(f'id="{i}"', f'id="{new}"').replace(f'href="#{i}"', f'href="#{new}"') for p in parts]
    return parts


def strip_frontmatter(text: str) -> str:
    """SKILL.md 맨 위의 YAML frontmatter는 웹에서만 뺍니다(원본과 ZIP에는 그대로 남습니다)."""
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    return text[m.end():].lstrip("\n") if m else text


def preprocess(text: str) -> str:
    """GitHub 방식과 python-markdown의 차이를 메웁니다: 문단 바로 아래 목록, 맨 URL 링크. 코드 펜스 안은 건드리지 않습니다."""
    item = re.compile(r"^\s*([-*+]|\d+\.)\s+")
    url = re.compile(r"""(?<![(<\["'=])https?://[^\s<>()\]"']+""")
    out, fence = [], None
    for line in text.split("\n"):
        f = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence):
                fence = None
        elif f:
            fence = f.group(1)
        else:
            if item.match(line) and out and out[-1].strip() and not item.match(out[-1]) and not out[-1].startswith((" ", "#", "|", "<", ">")):
                out.append("")
            parts = line.split("`")
            for i in range(0, len(parts), 2):
                parts[i] = url.sub(lambda m: "<%s>%s" % (m.group(0).rstrip(".,;:!?"), m.group(0)[len(m.group(0).rstrip(".,;:!?")):]), parts[i])
            line = "`".join(parts)
        out.append(line)
    return "\n".join(out)


def convert(text: str, want_toc: bool = False):
    md = markdown.Markdown(extensions=["extra", "toc", "sane_lists"],
                           extension_configs={"toc": {"slugify": slugify, "anchorlink": False, "toc_depth": "2-3"}})
    body = md.convert(preprocess(text))
    return (body, md.toc) if want_toc else body


def split_callouts(text: str) -> tuple:
    """GitHub 콜아웃(> [!TIP] …)을 떼어 내고 토큰을 남깁니다. 코드 펜스 안의 가짜 콜아웃은 무시합니다."""
    lines, out, boxes, fence, i = text.split("\n"), [], [], None, 0
    while i < len(lines):
        line = lines[i]
        f = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence):
                fence = None
        elif f:
            fence = f.group(1)
        elif re.match(r"^> \[!(\w+)\]\s*$", line):
            kind = re.match(r"^> \[!(\w+)\]", line).group(1).lower()
            i += 1
            inner = []
            while i < len(lines) and lines[i].startswith(">"):
                inner.append(lines[i][2:] if lines[i].startswith("> ") else lines[i][1:])
                i += 1
            boxes.append((kind, "\n".join(inner)))
            out += ["", CALLOUT % (len(boxes) - 1), ""]
            continue
        out.append(line)
        i += 1
    return "\n".join(out), boxes


def render(text: str, lang: str) -> tuple:
    """본문 HTML과 오른쪽 목차 패널(h2·h3, 항목이 2개 이상일 때만)을 돌려줍니다."""
    text, boxes = split_callouts(text)
    body, toc = convert(text, want_toc=True)
    for n, (kind, inner) in enumerate(boxes):
        label = TEXT[lang].get(kind, kind.capitalize())
        box = f'<aside class="callout {kind}" aria-label="{html.escape(label)}">\n<p class="kind">{html.escape(label)}</p>\n{convert(inner)}\n</aside>'
        body = body.replace(f"<p>{CALLOUT % n}</p>", box)
    body, toc = dedupe_ids(body, toc.replace('<div class="toc">', "").replace("</div>", "").strip())
    toc = f'<aside class="toc" aria-label="{TEXT[lang]["toc"]}"><p>{TEXT[lang]["toc"]}</p>\n{toc}\n</aside>' if toc.count("<li>") >= 2 else ""
    return body, toc


def fix_links(body: str, src: str, dst: str, pages: dict, warn: list) -> str:
    """문서 사이의 링크는 사이트 안 페이지로, 폴더는 GitHub tree, ZIP·CSV 같은 파일은 raw 주소로, 그 밖의 파일은 GitHub blob으로 바꿉니다."""
    def fix(m):
        href = m.group(1)
        if re.match(r"^(https?:|mailto:|#)", href):
            return m.group(0)
        u = urlsplit(href)
        path, tail = unquote(u.path), ("?" + u.query if u.query else "") + ("#" + u.fragment if u.fragment else "")
        target = os.path.normpath(os.path.join(os.path.dirname(src), path)).replace(os.sep, "/") if path else src
        if target.startswith("../") or target.startswith("/"):
            warn.append(f"{src}: 저장소 밖 링크 {href}")
            return m.group(0)
        if target in pages:
            new = os.path.relpath(pages[target], os.path.dirname(dst) or ".").replace(os.sep, "/") + tail
        elif (ROOT / target).is_dir():
            new = f"{REPO}/tree/main/{target.rstrip('/')}" + tail
        else:
            if not (ROOT / target).exists():
                warn.append(f"{src}: 없는 파일 링크 {href}")
            raw = target.endswith((".zip", ".csv", ".example", ".txt")) and not u.fragment  # 줄 앵커(#L3)가 있으면 GitHub 보기 주소
            new = f"https://raw.githubusercontent.com/wikibook/claude-stock/main/{target}" if raw else f"{REPO}/blob/main/{target}" + tail
        return f'href="{new}"'
    return re.sub(r'href="([^"]+)"', fix, body)


class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.hrefs = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])


def check(out_dir: Path, pages: dict) -> list:
    """만든 HTML의 상대 링크·앵커·중복 id를 검사합니다."""
    problems, parsed = [], {}
    for dst in pages.values():
        p = _Links()
        p.feed((out_dir / dst).read_text(encoding="utf-8"))
        parsed[dst] = p
        dup = {i for i in p.ids if p.ids.count(i) > 1}
        if dup:
            problems.append(f"{dst}: 겹치는 id {sorted(dup)}")
    for dst, p in parsed.items():
        for href in p.hrefs:
            if re.match(r"^(https?:|mailto:)", href):
                continue
            u = urlsplit(href)
            path, frag = unquote(u.path), u.fragment
            target = os.path.normpath(os.path.join(os.path.dirname(dst), path)).replace(os.sep, "/") if path else dst
            if path.endswith("/"):
                target = (target.rstrip("/") + "/index.html").lstrip("./")
            if target not in parsed:
                problems.append(f"{dst}: 없는 페이지 링크 {href}")
            elif frag and unquote(frag) not in parsed[target].ids:
                problems.append(f"{dst}: 없는 앵커 {href}")
    return problems


def description(body: str) -> str:
    """콜아웃 밖의 첫 문단을 검색·공유용 설명으로 씁니다."""
    m = re.search(r"<p>(.*?)</p>", re.sub(r"<aside.*?</aside>", "", body, flags=re.S), re.S)
    text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))) if m else TITLE
    return html.escape(re.sub(r"\s+", " ", text).strip()[:150])


def build(out_dir: Path) -> list:
    srcs = sources()
    pages = {s: out_path(s) for s in srcs}
    if len(set(pages.values())) != len(pages):
        return ["출력 경로가 겹칩니다: " + str(sorted(pages.values()))]
    warn = []
    date = source_date(srcs)
    (out_dir / ".nojekyll").write_text("")
    shutil.copy(ROOT / "site" / "style.css", out_dir / "style.css")

    for src, dst in pages.items():
        lang = "en" if ".en." in dst else "ko"
        t = TEXT[lang]
        text = strip_frontmatter((ROOT / src).read_text(encoding="utf-8"))
        m = re.match(r"^#\s+(.+)\n", text)
        title = m.group(1).strip() if m else TITLE
        body, toc = render(text, lang)
        if toc:  # 본문 안의 '목차' 절은 오른쪽 패널로 대신합니다(원본 Markdown은 그대로)
            body = re.sub(r'<h2 id="(목차|contents|table-of-contents)">.*?</h2>\s*<(ol|ul)>.*?</\2>\s*', "", body, count=1, flags=re.S)
            toc = re.sub(r'<li><a href="#(목차|contents|table-of-contents)">[^<]*</a></li>\s*', "", toc, count=1)
            # 좁은 화면용 접는 목차는 본문 제목 바로 아래에
            inline = toc.replace('<aside class="toc"', '<details class="toc-inline"').replace("</aside>", "</details>").replace("<p>", "<summary>", 1).replace("</p>", "</summary>", 1)
            body = re.sub(r"(</h1>\s*)", lambda m: m.group(1) + inline + "\n", body, count=1)
        body = body.replace("<table>", '<div class="table" tabindex="0"><table>').replace("</table>", "</table></div>")
        body = body.replace("<pre>", '<pre tabindex="0">')  # 가로 스크롤 영역을 키보드로도 움직일 수 있게
        body = fix_links(body, src, dst, pages, warn)
        if dst == "index.html":
            body = re.sub(r"<h1[^>]*>.*?</h1>", HOME_H1, body, count=1)
            body = re.sub(r"<p>웹 페이지:.*?</p>\n?", "", body, count=1)  # 사이트 자신을 가리키는 줄은 뺍니다
        root = os.path.relpath(".", os.path.dirname(dst) or ".").replace(os.sep, "/")
        root = "" if root == "." else root + "/"
        items = []
        for h, n in t["nav"]:
            target = h + ("index.en.html" if lang == "en" and (h + "README.en.md") in pages else "")
            current = ' aria-current="page"' if dst.split("/")[0] == h.rstrip("/") else ""
            items.append(f'<a href="{root}{target}"{current}>{html.escape(n)}</a>')
        nav = "".join(items)
        # 같은 폴더의 한국어 ↔ 영어 문서 쌍이 있으면 전환 링크를 둡니다
        p = Path(src)
        other = p.parent / (PAIRS.get(p.name) or next((k for k, v in PAIRS.items() if v == p.name), ""))
        other = other.as_posix() if other.name and other.as_posix() in pages else None
        switch = f'<a class="lang" href="{os.path.basename(pages[other])}" hreflang="{"en" if lang == "ko" else "ko"}">{TEXT["en" if lang == "ko" else "ko"]["lang_name"]}</a>' if other else ""
        page = PAGE.format(lang=lang, title=html.escape(title if dst == "index.html" else f"{title} · {TITLE}"), description=description(body),
                           root=root, repo=REPO, nav=nav, switch=switch, content=body, toc=toc, source=f"{REPO}/blob/main/{src}", source_label=t["source"],
                           footer=html.escape(t["footer"].format(site=TITLE, date=date)), script=SCRIPT % (_js(TEXT["en"]), _js(TEXT["ko"])))
        (out_dir / dst).parent.mkdir(parents=True, exist_ok=True)
        (out_dir / dst).write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(pages)}개 페이지를 만들었습니다.")
    return warn + check(out_dir, pages)


def source_date(srcs: list) -> str:
    """공개 대상 원본을 마지막으로 바꾼 커밋의 날짜. 같은 원본이면 어느 날 다시 만들어도 같은 HTML이 나옵니다."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *srcs], cwd=ROOT, capture_output=True, check=True).stdout.decode().strip()
    except (OSError, subprocess.CalledProcessError):
        out = ""
    return out or datetime.date.today().isoformat()


def _js(t: dict) -> str:
    import json
    return json.dumps({k: t[k] for k in ("copy", "copied", "copy_label", "copy_ok", "copy_fail")}, ensure_ascii=False)


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="docs-", dir=ROOT))  # docs/와 같은 파일시스템이라 이동이 원자적입니다
    backup = ROOT / "docs.bak"
    try:
        problems = build(tmp)
        if problems:
            print("docs/ 를 바꾸지 않았습니다. 문제:")
            for p in problems:
                print(" -", p)
            return 1
        if backup.exists():
            shutil.rmtree(backup)
        if OUT.exists():
            OUT.rename(backup)
        try:
            tmp.rename(OUT)
        except OSError:
            if backup.exists():
                backup.rename(OUT)  # 실패하면 기존 docs/ 복원
            raise
        if backup.exists():
            shutil.rmtree(backup, ignore_errors=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("docs/ 를 교체했습니다. 검사 통과: 링크·앵커·id.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
