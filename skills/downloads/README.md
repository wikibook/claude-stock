# downloads/

클로드 웹 및 데스크톱 앱용 스킬 설치 파일입니다. 각 ZIP 파일에는 하나의 스킬이 포함되며 개별적으로 업로드합니다.

| ZIP | 원본 폴더 |
|---|---|
| `invest-prompt-coach.zip` | [`../invest-prompt-coach/`](../invest-prompt-coach/) |
| `stock-indicator-checklist.zip` | [`../stock-indicator-checklist/`](../stock-indicator-checklist/) |

## 배포용 ZIP 재생성

스킬 원본(`SKILL.md`, `references/`, `scripts/`)을 수정했다면 배포용 ZIP 파일을 다시 생성합니다. 저장소 루트에서 다음 명령을 실행합니다.

```powershell
python skills/downloads/make_zips.py
```

스크립트는 두 ZIP 파일을 생성한 뒤 내부 파일과 원본의 일치 여부 및 압축 무결성을 검사합니다. `__pycache__`, `.pyc`, `.DS_Store`, 임시 파일은 제외합니다. 파일 순서와 시간 정보를 고정하므로 동일한 원본에 대해 일관된 ZIP 파일을 생성합니다.

계산 스크립트를 수정한 경우 ZIP 파일을 생성하기 전에 회귀 테스트를 실행합니다.

```powershell
python -m unittest skills/tests/test_indicators.py
```

## 변경 이력

| 날짜 | 내용 |
|---|---|
| 2026-12-29 | 정오표 반영. 지표 계산기: 수정종가 우선 선택 및 열 이름 표시, 날짜·숫자 입력값 검증, RSI 관측 불가 표시, 교차일 이후 변화율 항목명 변경, 급등락 경고 문구 수정. 문서: 외부 도구의 조회 전용 사용 명시, XLSX 파일의 CSV 변환 안내, 지표 설명 수정. |
| 2026-12 (초판) | 두 스킬 최초 배포. |
