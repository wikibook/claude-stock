# patches/

과거 버전용 패치입니다. **현재 설치 안내에서는 적용하지 않습니다.**

`pr85.diff`는 한국투자증권 공식 저장소([koreainvestment/open-trading-api](https://github.com/koreainvestment/open-trading-api))의 KIS Trading MCP에서 주문·정정·취소가 `order_cash() got an unexpected keyword argument 'CANO'`로 실패하던 결함과, 같은 날 실전·모의 호출의 접속 토큰 저장 파일이 겹치던 문제를 임시로 고치던 파일입니다. 두 문제는 2026-10-27 공식 저장소에서 수정되었으므로(커밋 f89a8cc, 3a9be59) 그 이후 코드에는 이 패치를 적용하지 않습니다. 적용하면 오히려 충돌이 납니다.

2026-10-27 전에 받은 코드를 쓰고 있다면 패치를 적용하는 대신 [setup/README.md](../setup/README.md)의 1단계대로 저장소를 새로 받아 이미지를 다시 빌드하세요.

이 폴더는 기존 링크와 이력 참고를 위해 남겨 둔 것입니다.
