# 웹 페이지 (GitHub Pages)

저장소의 Markdown 문서를 `docs/` 아래 HTML로 바꾸는 관리자용 도구입니다. 독자용 문서가 아닙니다.

- `site/build.py`: 변환 스크립트 (`pip install markdown` 필요)
- `site/style.css`: 책 표지의 파랑·빨강과 제목 글꼴만 따른 한 단 구성 스타일
- `docs/`: 만들어진 결과. GitHub Pages가 이 폴더를 공개합니다. 직접 고치지 않습니다.

문서(`*.md`)를 고친 뒤에는 저장소 루트에서 다음을 실행하고 `docs/`를 함께 커밋합니다. 스킬 ZIP처럼, 다시 만들지 않으면 사이트와 원본이 어긋납니다.

```
python site/build.py
```

로컬 확인: `python -m http.server 8765 --directory docs` 실행 후 `http://127.0.0.1:8765/`.

GitHub Pages 설정(한 번만): 저장소 **Settings → Pages → Source: Deploy from a branch → `main`, `/docs`**. 몇 분 뒤 `https://wikibook.github.io/claude-stock/`에서 볼 수 있습니다.

변환 규칙: `README.md`는 `index.html`, 다른 문서는 소문자 이름의 `.html`이 됩니다. 문서 사이의 상대 링크는 사이트 안 페이지로, `.py`·`.csv`·`.zip` 같은 파일 링크는 GitHub 주소로 바뀝니다. 제목 앵커는 GitHub와 같은 방식입니다. ` ```text ` 코드 블록(에이전트에 붙여 넣는 상자)에만 복사 버튼이 붙습니다. GitHub 콜아웃(`> [!TIP]`로 시작하는 인용)은 테두리 상자로 바뀝니다.

`setup/README.md`·`README.en.md`의 복사 상자는 raw 주소로 같은 문서를 가리킵니다. 단계 번호나 문서 위치를 바꾸면 같은 커밋에서 상자 문구도 고치고, 푸시 뒤 raw 주소가 새 내용인지 확인합니다(반영에 몇 분 걸릴 수 있습니다).
