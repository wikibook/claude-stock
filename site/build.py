#!/usr/bin/env python3
"""저장소의 Markdown 문서를 docs/ 아래 HTML로 바꿉니다(GitHub Pages: main 브랜치 /docs).

실행: 저장소 루트에서  python site/build.py      (필요: pip install markdown)
원본 Markdown은 수정하지 않습니다. README.md → index.html, 그 밖의 문서는 소문자 이름의 .html이 됩니다.
"""
import html
import os
import re
import shutil
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
REPO = "https://github.com/wikibook/claude-stock"
TITLE = "코딩 없이 시작하는 AI 주식 투자"
SKIP_DIRS = {".git", "docs", "site", ".claude"}

PAGE = """<!DOCTYPE html>
<!-- site/build.py가 만든 파일입니다. 원본 Markdown을 고친 뒤 python site/build.py 를 실행합니다. -->
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header>
  <a class="brand" href="{root}">코딩 없이 시작하는 <b>AI 주식 투자</b></a>
  <nav><a href="{root}skills/">클로드 스킬</a><a href="{root}setup/">KIS Trading MCP</a><a href="{root}telegram/">텔레그램 알림</a><a href="{repo}">GitHub</a></nav>
</header>
<main>
{content}
<p class="source"><a href="{source}">GitHub에서 원본 보기</a></p>
</main>
<footer>《{site}》(위키북스) 실습 자료 · 교육 목적이며 공식 자료가 아닙니다 · 실습에는 모의투자 계좌만 사용합니다 · <a href="{repo}/blob/main/LICENSE">MIT License</a></footer>
{script}
</body>
</html>
"""

SCRIPT = """<script>
document.querySelectorAll("pre > code.language-text").forEach(code => {
  const pre = code.parentElement, en = document.documentElement.lang == "en", b = document.createElement("button");
  b.type = "button"; b.className = "copy"; b.textContent = en ? "Copy" : "복사";
  b.onclick = () => (navigator.clipboard ? navigator.clipboard.writeText(code.textContent.trimEnd()) : Promise.reject())
    .catch(() => { getSelection().selectAllChildren(code); document.execCommand("copy"); })
    .then(() => { b.textContent = en ? "Copied" : "복사됨"; setTimeout(() => b.textContent = en ? "Copy" : "복사", 1500); });
  pre.append(b);
});
</script>"""  # ```text 블록(에이전트에 붙여 넣는 상자)에만 복사 버튼을 붙입니다

HOME_H1 = '<h1 class="cover"><span class="blue">코딩 없이 시작하는</span><span class="red">AI 주식 투자</span></h1>'


def out_path(md: str) -> str:
    """원본 경로 → 출력 경로. README.md→index.html, README.en.md→index.en.html, 나머지는 소문자."""
    p = Path(md)
    name = p.name.lower().replace("readme", "index")
    return (p.parent / name).with_suffix(".html").as_posix()


def slugify(text: str, sep: str = "-") -> str:
    """GitHub와 같은 제목 앵커."""
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return re.sub(r"\s+", sep, text)


def preprocess(text: str) -> str:
    """GitHub 방식과 python-markdown의 차이를 메웁니다: 문단 바로 아래 목록, 맨 URL 링크."""
    item = re.compile(r"^\s*([-*+]|\d+\.)\s+")
    url = re.compile(r"""(?<![(<\["'=])https?://[^\s<>()\]"']+""")
    out, fence = [], False
    for line in text.split("\n"):
        if line.strip().startswith("```"):
            fence = not fence
        elif not fence:
            if item.match(line) and out and out[-1].strip() and not item.match(out[-1]) and not out[-1].startswith((" ", "#", "|", "<")):
                out.append("")
            parts = line.split("`")
            for i in range(0, len(parts), 2):
                parts[i] = url.sub(lambda m: "<%s>%s" % (m.group(0).rstrip(".,;:!?"), m.group(0)[len(m.group(0).rstrip(".,;:!?")):]), parts[i])
            line = "`".join(parts)
        out.append(line)
    return "\n".join(out)


def convert(text: str) -> str:
    md = markdown.Markdown(extensions=["extra", "toc", "sane_lists"],
                           extension_configs={"toc": {"slugify": slugify, "anchorlink": False}})
    return md.convert(preprocess(text))


ALERT = re.compile(r"^> \[!(\w+)\]\n((?:>.*\n?)+)", re.M)


def render(text: str) -> str:
    """GitHub 콜아웃(> [!TIP] ...)은 따로 변환해 <aside class="callout">로 감쌉니다(python-markdown은 모릅니다)."""
    boxes = []

    def pull(m):
        inner = "\n".join(l[2:] if l.startswith("> ") else l[1:] for l in m.group(2).rstrip("\n").split("\n"))
        boxes.append(f'<aside class="callout {m.group(1).lower()}">\n{convert(inner)}\n</aside>')
        return f"\n\nCALLOUT{len(boxes) - 1}\n\n"

    body = convert(ALERT.sub(pull, text))
    for i, box in enumerate(boxes):
        body = body.replace(f"<p>CALLOUT{i}</p>", box)
    return body


def fix_links(body: str, src: str, dst: str, pages: dict, warn: list) -> str:
    def fix(m):
        href = m.group(1)
        if re.match(r"^(https?:|mailto:|#)", href):
            return m.group(0)
        path, _, frag = href.partition("#")
        target = os.path.normpath(os.path.join(os.path.dirname(src), path)).replace(os.sep, "/") if path else src
        if target in pages:
            new = os.path.relpath(pages[target], os.path.dirname(dst) or ".").replace(os.sep, "/") + ("#" + frag if frag else "")
        else:
            if not (ROOT / target).exists():
                warn.append(f"{src}: 없는 파일 링크 {href}")
            new = f"{REPO}/{'raw' if target.endswith('.zip') else 'blob'}/main/{target}"
        return f'href="{new}"'
    return re.sub(r'href="([^"]+)"', fix, body)


def main() -> int:
    sources = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.md")
                     if not (set(p.relative_to(ROOT).parts) & SKIP_DIRS))
    pages = {s: out_path(s) for s in sources}
    warn = []
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").write_text("")
    shutil.copy(ROOT / "site" / "style.css", OUT / "style.css")

    for src, dst in pages.items():
        text = (ROOT / src).read_text(encoding="utf-8")
        m = re.match(r"^#\s+(.+)\n", text)
        title = m.group(1).strip() if m else TITLE
        body = render(text)
        body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
        body = fix_links(body, src, dst, pages, warn)
        if dst == "index.html":
            body = re.sub(r"<h1[^>]*>.*?</h1>", HOME_H1, body, count=1)
            body = re.sub(r"<p>웹 페이지:.*?</p>\n?", "", body, count=1)  # 사이트 자신을 가리키는 줄은 뺍니다
        root = os.path.relpath(".", os.path.dirname(dst) or ".").replace(os.sep, "/")
        root = "" if root == "." else root + "/"
        page = PAGE.format(lang="en" if ".en." in dst else "ko", title=html.escape(title if dst == "index.html" else f"{title} · {TITLE}"),
                           root=root, repo=REPO, content=body, source=f"{REPO}/blob/main/{src}", site=TITLE, script=SCRIPT)
        (OUT / dst).parent.mkdir(parents=True, exist_ok=True)
        (OUT / dst).write_text(page, encoding="utf-8", newline="\n")

    print(f"docs/ 에 {len(pages)}개 페이지를 만들었습니다.")
    for w in warn:
        print("경고:", w)
    return 1 if warn else 0


if __name__ == "__main__":
    sys.exit(main())
