# 스킬 다운로드 및 배포 파일 관리

클로드 웹 및 데스크톱 앱용 스킬 설치 파일입니다. 각 ZIP 파일에는 하나의 스킬이 포함되며 개별적으로 업로드합니다.

| ZIP | 원본 폴더 |
|---|---|
| [invest-prompt-coach.zip](invest-prompt-coach.zip) | [skills/invest-prompt-coach/](https://github.com/wikibook/claude-stock/tree/main/skills/invest-prompt-coach) |
| [stock-indicator-checklist.zip](stock-indicator-checklist.zip) | [skills/stock-indicator-checklist/](https://github.com/wikibook/claude-stock/tree/main/skills/stock-indicator-checklist) |

## 배포용 ZIP 재생성

스킬 원본(`SKILL.md`, `references/`, `scripts/`)을 수정했다면 배포용 ZIP 파일을 다시 생성합니다. 저장소 루트에서 다음 명령을 실행합니다.

```powershell
python skills/downloads/make_zips.py
```

스크립트는 ZIP마다 `SKILL.md`, `references/*.md`, `scripts/*.py`만 담습니다. 숨김 폴더와 파일, 심볼릭 링크, `.env`·`kis.env`·`telegram_config*.txt` 같은 개인 설정 파일, `__pycache__`는 허용 목록에 없으므로 들어가지 않으며 제외한 파일은 화면에 표시합니다. ZIP을 먼저 임시 파일로 만든 뒤 파일 목록이 예상과 정확히 일치하는지, 압축 파일에 손상이 없는지 검사합니다. ZIP 안의 파일도 원본과 바이트 단위로 비교합니다. 검사를 통과했을 때만 기존 ZIP 파일과 바꾸므로 실패하면 기존 ZIP 파일은 그대로 남습니다. 파일 순서와 수정 시각을 고정해 같은 환경에서 같은 원본으로 ZIP을 재생성할 수 있습니다.

계산 스크립트를 수정한 경우 ZIP 파일을 생성하기 전에 회귀 테스트를 실행합니다.

```powershell
python -m unittest skills/tests/test_indicators.py
```

## 변경 이력

| 날짜 | 내용 |
|---|---|
| 2026-12-31 | 정오표 반영. 지표 계산기: 날짜 허용 형식 명시와 시각 검증, 급등락·경과일 경고 문구 수정, 거래일 설명 추가. ZIP 생성 스크립트: 허용 목록 방식, 임시 파일 생성 후 검증 통과 시 교체. 문서: 출력 제목 '지표 종합 해석' 통일, 템플릿 목차 링크와 공통 문장 포함, 지표 설명 수정. |
| 2026-12-29 | 정오표 반영. 지표 계산기: 수정종가 우선 선택 및 열 이름 표시, 날짜·숫자 입력값 검증, RSI 관측 불가 표시, 교차일 이후 변화율 항목명 변경, 급등락 경고 문구 수정. 문서: 외부 도구의 조회 전용 사용 명시, XLSX 파일의 CSV 변환 안내, 지표 설명 수정. |
| 2026-12 (초판) | 두 스킬 최초 배포. |
