# downloads/

클로드 웹·데스크톱 앱에 올리는 배포용 ZIP입니다. 파일 하나가 스킬 하나이며, 각각 따로 올립니다.

| ZIP | 원본 폴더 |
|---|---|
| `invest-prompt-coach.zip` | [`../invest-prompt-coach/`](../invest-prompt-coach/) |
| `stock-indicator-checklist.zip` | [`../stock-indicator-checklist/`](../stock-indicator-checklist/) |

## 다시 만들기

스킬 원본(`SKILL.md`, `references/`, `scripts/`)을 고쳤다면 ZIP도 다시 만들어야 합니다. 저장소 루트에서 실행합니다.

```powershell
python skills/downloads/make_zips.py
```

스크립트는 두 ZIP을 새로 만들고, 다시 열어 원본과 파일 단위로 비교하며, 압축 무결성을 확인합니다. `__pycache__`, `.pyc`, `.DS_Store`, 임시 파일은 넣지 않습니다. 파일 순서와 시간 정보를 고정하므로 같은 원본이면 같은 ZIP이 나옵니다.

계산 스크립트를 고쳤다면 ZIP을 만들기 전에 회귀 테스트도 돌립니다.

```powershell
python -m unittest skills/tests/test_indicators.py
```

## 변경 이력

| 날짜 | 내용 |
|---|---|
| 2026-12-29 | 정오표 반영. 지표 계산기: 수정종가 우선·열 이름 표시, 유효 날짜 검사, 비정상 숫자 입력 거부, RSI 관측 불가 표시, 교차 변화율 이름 변경, 급등락 경고 문구 일치. 문서: 외부 도구 조회만 사용, XLSX는 CSV 변환, 지표 설명 교정. |
| 2026-12 (초판) | 두 스킬 최초 배포. |
