# 웹 페이지 (GitHub Pages)

저장소의 Markdown 문서를 `docs/` 아래 HTML로 바꾸는 관리자용 도구입니다. 독자용 문서가 아닙니다.

- `site/build.py`: 변환 스크립트
- `site/requirements.txt`: 검증한 Markdown 패키지 버전(Python 3.10 이상)
- `site/style.css`: 책 표지의 파랑·빨강과 제목 글꼴만 따른 한 단 구성 스타일
- `docs/`: 만들어진 결과. GitHub Pages가 이 폴더를 공개합니다. 직접 고치지 않습니다.

문서를 수정한 뒤 저장소 루트에서 아래 명령을 실행하고 생성된 `docs/`도 함께 커밋합니다. 원본, 사이트, 스킬 ZIP의 내용이 일치하는지 확인합니다.

```
python -m pip install -r site/requirements.txt
python site/build.py
```

빌드는 임시 폴더에 먼저 만들고 내부 링크·앵커·겹치는 id·출력 경로를 검사한 뒤, 통과했을 때만 `docs/`를 교체합니다. 문제가 있으면 목록을 출력하고 기존 `docs/`를 그대로 둡니다. 자동화에서는 빌드 뒤 `git diff --exit-code -- docs`로 생성물 누락을 확인합니다.

로컬에서 확인하려면 아래 서버를 실행한 뒤 브라우저에서 `http://127.0.0.1:8765/`를 엽니다. 확인이 끝나면 Ctrl+C로 서버를 종료합니다.

```
python -m http.server 8765 --directory docs
```

GitHub Pages 설정(최초 1회): 저장소 **Settings → Pages → Source: Deploy from a branch → `main`, `/docs`**. 배포 작업이 성공하면 `https://wikibook.github.io/claude-stock/`에 접속합니다. 반영되지 않으면 Actions 또는 Pages 배포 상태를 확인합니다.

변환 규칙
- 공개 대상은 git이 추적하는 Markdown 중 `README.md`, `setup/`, `skills/`, `telegram/` 아래 파일입니다. 추적되지 않은 메모나 다른 폴더의 문서는 사이트에 들어가지 않습니다.
- `README.md`는 `index.html`, `README.en.md`는 `index.en.html`, 다른 문서는 소문자 이름의 `.html`이 됩니다. 같은 폴더에 한·영 쌍이 있으면 메뉴에 전환 링크가 붙습니다.
- 문서 사이의 링크는 사이트 안 페이지로, 폴더 링크는 GitHub tree 주소로, ZIP·CSV·예시 설정 파일은 raw 다운로드 주소로, 그 밖의 파일은 GitHub blob 주소로 바뀝니다.
- 제목 앵커는 GitHub와 비슷한 슬러그이며 겹치는 제목은 `-1`, `-2`를 붙입니다. 내부 링크 검사를 거칩니다.
- `SKILL.md` 맨 위의 YAML은 웹에서만 뺍니다(원본과 ZIP에는 남습니다).
- ```` ```text ```` 코드 블록(독자가 AI에 붙여 넣는 상자)에만 복사 버튼이 붙습니다. 실제로 복사됐을 때만 '복사됨'을 표시하고, 실패하면 직접 선택하라는 안내를 보입니다.
- GitHub 콜아웃(`> [!TIP]`로 시작하는 인용)은 종류 표시가 있는 테두리 상자로 바뀝니다.
- 제목(h2·h3)이 둘 이상이면 넓은 화면(1180px 이상)에서 오른쪽에 목차 패널이 붙습니다. 본문에 '목차' 절이 있으면 사이트에서는 패널로 대신합니다(원본 Markdown은 그대로).

`setup/README.md`·`README.en.md`의 복사 상자는 raw 주소로 같은 문서를 가리킵니다. 단계 번호나 문서 위치를 바꾸면 같은 커밋에서 상자 문구도 고치고, 푸시 뒤 raw 주소가 새 내용인지 확인합니다(반영에 몇 분 걸릴 수 있습니다).
