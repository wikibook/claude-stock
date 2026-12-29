# -*- coding: utf-8 -*-
"""skills/ 폴더의 스킬 원본으로 배포용 ZIP을 다시 만들고 검증한다.

실행 (저장소 루트에서):
    python skills/downloads/make_zips.py

- invest-prompt-coach/, stock-indicator-checklist/ 두 폴더를 각각 ZIP으로 묶는다.
- __pycache__, .pyc, .DS_Store, Thumbs.db, 개인 설정 파일은 제외한다.
- 만든 뒤 ZIP을 다시 열어 원본과 바이트 단위로 비교하고, 압축 무결성(testzip)을 확인한다.
- 파일 순서와 시간 정보를 고정해 같은 원본이면 같은 ZIP이 나온다.
"""
import filecmp
import io
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(HERE)
TARGETS = ("invest-prompt-coach", "stock-indicator-checklist")
EXCLUDE_DIRS = {"__pycache__", ".git"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db"}
EXCLUDE_SUFFIXES = (".pyc", ".pyo", ".swp", ".tmp")
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def files_of(root):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for name in sorted(filenames):
            if name in EXCLUDE_FILES or name.endswith(EXCLUDE_SUFFIXES):
                continue
            out.append(os.path.join(dirpath, name))
    return out


def build(name):
    src = os.path.join(SKILLS, name)
    if not os.path.isdir(os.path.join(src)) or not os.path.exists(os.path.join(src, "SKILL.md")):
        sys.exit("오류: %s 에 SKILL.md가 없습니다." % src)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files_of(src):
            arc = name + "/" + os.path.relpath(path, src).replace(os.sep, "/")
            info = zipfile.ZipInfo(arc, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(path, "rb") as f:
                z.writestr(info, f.read())
    out = os.path.join(HERE, name + ".zip")
    with open(out, "wb") as f:
        f.write(buf.getvalue())
    return out, src


def verify(zip_path, src, name):
    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        if bad:
            sys.exit("오류: %s 손상 (%s)" % (zip_path, bad))
        names = z.namelist()
        if not names or not all(n.startswith(name + "/") for n in names):
            sys.exit("오류: %s 의 최상위 폴더가 %s 가 아닙니다." % (zip_path, name))
        with tempfile.TemporaryDirectory() as tmp:
            z.extractall(tmp)
            extracted = os.path.join(tmp, name)
            expected = [os.path.relpath(p, src) for p in files_of(src)]
            for rel in expected:
                a, b = os.path.join(src, rel), os.path.join(extracted, rel)
                if not os.path.exists(b) or not filecmp.cmp(a, b, shallow=False):
                    sys.exit("오류: %s 안의 %s 가 원본과 다릅니다." % (zip_path, rel))
            extra = [p for p in files_of(extracted) if os.path.relpath(p, extracted) not in expected]
            if extra:
                sys.exit("오류: %s 에 원본에 없는 파일이 있습니다: %s" % (zip_path, extra))
    return len(names)


def main():
    for name in TARGETS:
        zip_path, src = build(name)
        count = verify(zip_path, src, name)
        print("%s: %d개 파일, %d바이트, 원본과 일치" % (os.path.relpath(zip_path, SKILLS), count, os.path.getsize(zip_path)))


if __name__ == "__main__":
    main()
