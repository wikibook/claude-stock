# -*- coding: utf-8 -*-
"""skills/ 폴더의 스킬 원본으로 배포용 ZIP을 다시 만들고 검증한다.

실행 (저장소 루트에서):
    python skills/downloads/make_zips.py

- invest-prompt-coach/, stock-indicator-checklist/ 두 폴더를 각각 ZIP으로 묶는다.
- 허용 목록 방식이다. SKILL.md, references/*.md, scripts/*.py 만 넣는다.
  숨김 폴더·파일(.claude, .git 등), 심볼릭 링크, .env, kis.env, telegram_config*.txt 같은
  개인 설정 파일, __pycache__ 등은 허용 목록에 없으므로 들어가지 않는다. 제외한 파일은 화면에 알린다.
- 임시 파일에 먼저 만든 뒤, ZIP의 파일 목록이 예상 목록과 정확히 같은지, 내부 파일이 원본과
  바이트 단위로 같은지, 압축 무결성(testzip)이 맞는지 확인하고 통과했을 때만 기존 ZIP과 바꾼다.
  검사에 실패하면 기존 ZIP은 그대로 둔다.
- 파일 순서와 수정 시각을 고정해 같은 환경에서 같은 원본이면 같은 ZIP이 나온다.
"""
import fnmatch
import io
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(HERE)
TARGETS = ("invest-prompt-coach", "stock-indicator-checklist")
# 폴더(빈 문자열은 최상위) -> 허용하는 파일 이름 패턴. 여기 없는 파일과 폴더는 넣지 않는다.
ALLOW = {"": ("SKILL.md",), "references": ("*.md",), "scripts": ("*.py",)}
# 허용 패턴에 맞더라도 반드시 제외하는 이름(개인 설정 파일). 점으로 시작하는 이름은 별도로 모두 제외한다.
SENSITIVE = ("*.env", "kis.env", "telegram_config*.txt", "*secret*", "*token*", "*.key", "*.pem")
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def fail(msg):
    sys.exit("오류: " + msg)


def allowed(sub, name):
    if name.startswith(".") or any(fnmatch.fnmatch(name.lower(), p) for p in SENSITIVE):
        return False
    return any(fnmatch.fnmatch(name, p) for p in ALLOW.get(sub, ()))


def files_of(root):
    """허용 목록에 맞는 파일의 (ZIP 안 상대 경로, 절대 경로) 목록과 제외한 상대 경로 목록."""
    keep, skipped = [], []
    for sub in sorted(ALLOW):
        folder = os.path.join(root, sub) if sub else root
        if not os.path.isdir(folder) or os.path.islink(folder):
            continue
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            rel = (sub + "/" if sub else "") + name
            if os.path.isdir(path) and not os.path.islink(path):
                if not (sub == "" and name in ALLOW):
                    skipped.append(rel + "/")  # 허용 목록에 없는 폴더(숨김 폴더, __pycache__ 등)
                continue
            if os.path.islink(path) or not os.path.isfile(path) or not allowed(sub, name):
                skipped.append(rel)
                continue
            keep.append((rel, path))
    return keep, skipped


def build(name, files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, path in files:
            info = zipfile.ZipInfo(name + "/" + rel, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3  # R15: 운영체제가 달라도 같은 바이트가 나오도록 고정
            with open(path, "rb") as f:
                z.writestr(info, f.read())
    return buf.getvalue()


def verify(zip_path, name, files):
    expected = [name + "/" + rel for rel, _ in files]
    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        if bad:
            fail("%s 손상 (%s)" % (zip_path, bad))
        names = z.namelist()
        if names != expected:
            fail("%s 의 파일 목록이 예상과 다릅니다.\n  예상: %s\n  실제: %s" % (zip_path, expected, names))
        for arc, (rel, path) in zip(names, files):
            if ".." in arc.split("/") or arc.startswith("/"):
                fail("%s 에 허용되지 않는 경로가 있습니다: %s" % (zip_path, arc))
            with open(path, "rb") as f:
                if z.read(arc) != f.read():
                    fail("%s 안의 %s 가 원본과 다릅니다." % (zip_path, rel))
    return len(names)


def make(name):
    src = os.path.join(SKILLS, name)
    if not os.path.isdir(src) or not os.path.isfile(os.path.join(src, "SKILL.md")):
        fail("%s 에 SKILL.md가 없습니다." % src)
    files, skipped = files_of(src)
    if files[0][0] != "SKILL.md":
        fail("%s 의 첫 파일이 SKILL.md가 아닙니다." % src)
    out = os.path.join(HERE, name + ".zip")
    fd, tmp = tempfile.mkstemp(prefix=name + ".", suffix=".zip.tmp", dir=HERE)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(build(name, files))
        count = verify(tmp, name, files)  # 실패하면 sys.exit -> finally에서 임시 파일만 지운다
        os.replace(tmp, out)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print("%s: %d개 파일, %d바이트, 원본과 일치" % (os.path.relpath(out, SKILLS), count, os.path.getsize(out)))
    for rel in skipped:
        print("  제외: %s/%s" % (name, rel))


def main():
    for name in TARGETS:
        make(name)


if __name__ == "__main__":
    main()
