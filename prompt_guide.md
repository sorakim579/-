# 캔들차트 생성 AI 프롬프트 가이드 (Stock Candle Chart Prompt Guide)

이 파일은 타 AI 모델(ChatGPT, Claude, Gemini 등)에게 입력하여 **단일 HTML 기반의 주식 캔들차트 프로그램**을 생성하고자 할 때 복사하여 사용할 수 있는 **최적화된 프롬프트 템플릿**입니다.

---

## 📋 복사용 프롬프트 템플릿 (Prompt Template to Copy)

아래 박스 안의 내용을 그대로 복사하여 다른 AI에게 전달하세요.

```text
[역할 정의]
너는 프론트엔드 금융 데이터 시각화 웹 개발 전문가이자 프리미엄 UI/UX 디자이너이다.

[목표]
사용자가 입력한 주식 종목코드를 기반으로 실시간/역사적 데이터를 가져와 아름다운 캔들차트를 그려주는 반응형 단일 HTML 웹 애플리케이션을 제작해줘.

[용어 정의 및 비즈니스 로직 적용]
1. 종목코드 (Stock Code): 사용자가 입력하는 주식 고유 번호. (예: 한국은 6자리 숫자 '005930', 미국은 알파벳 'AAPL'). 한국 종목의 경우 코스피는 '.KS', 코스닥은 '.KQ' 접미사를 붙여 Yahoo Finance에서 데이터를 요청한다.
2. 캔들차트 (Candlestick Chart): 주가 흐름을 시각화하는 메인 차트.
3. 일봉 (Daily Candle): 하루 동안의 가격 흐름(시가, 고가, 저가, 종가)을 나타내는 차트의 한 칸.
4. 개장일 (Trading Day): 주식 시장이 열려 거래 데이터가 있는 날짜.
5. 종가 (Closing Price): 해당 일자의 최종 거래 가격.

[필수 규칙 및 기술 스택]
1. 단일 파일 구조: HTML + CSS + JS가 모두 포함된 단일 .html 파일로 작성할 것. 별도의 빌드 과정 없이 더블클릭만으로 브라우저에서 실행 가능해야 함.
2. CORS 문제 해결: 프론트엔드 브라우저 환경에서 Yahoo Finance API 직접 호출 시 CORS 에러가 발생한다. 이를 우회하기 위해 아래와 같은 공개 프록시 서버를 반드시 경유하여 데이터를 fetch할 것:
   - 기본 프록시: https://api.codetabs.com/v1/proxy?quest=
   - 예비 프록시: https://api.allorigins.win/raw?url=
   - 요청 방식 예시: fetch(CORS_PROXY + encodeURIComponent(YAHOO_FINANCE_API_URL))
3. 차트 라이브러리: 성능이 뛰어나고 반응형 줌/드래그가 내장된 TradingView사의 Lightweight Charts CDN(https://unpkg.com/lightweight-charts/dist/lightweight-charts.standalone.production.js)을 활용할 것.
4. 보조 지표: 일봉 캔들차트 위에 5일 및 20일 이동평균선(SMA)을 선 그래프로 겹쳐서 표시하고, 차트 하단에는 거래량(Volume) 막대그래프를 오버레이할 것.
5. 프리미엄 디자인:
   - TradingView 스타일의 어둡고 현대적인 테마(Dark Mode) 적용.
   - 글자체는 Google Fonts의 'Inter' 또는 'Outfit' 활용.
   - 마우스 호버(십자선 이동) 시 시가, 고가, 저가, 종가, 거래량 수치가 상단에 동적으로 노출되는 커스텀 툴팁 구현.
   - 한국식 색상 체계(상승: 빨강, 하락: 파랑)와 글로벌 색상 체계(상승: 초록, 하락: 빨강)를 원클릭으로 전환할 수 있는 토글 스위치 포함.
6. 예외 처리: 존재하지 않는 종목코드 입력 시 경고 메시지(Toast) 출력 및 로딩 인디케이터(Spinner) 작동 구현.

단일 html 파일의 완전한 코드를 생략 없이 구현해줘.
```

---

## 💡 프롬프트 고도화 및 팁

1. **Yahoo Finance API 호출 규격**:
   - URL 예시: `https://query1.finance.yahoo.com/v8/finance/chart/{종목코드}?interval=1d&range=1y`
   - 이 API는 JSON 형식으로 `chart.result[0].timestamp` 배열과 `chart.result[0].indicators.quote[0]`의 `open`, `high`, `low`, `close`, `volume` 배열을 응답합니다.

2. **프록시 선택 이유**:
   - `codetabs.com`은 가벼운 개발용 GET 프록시로 유용하지만, 브라우저가 아닌 로컬 개발 서버나 curl 테스트 시 간혹 `Too Many Requests`를 반환할 수 있으므로, 브라우저 환경에서 실행하는 웹앱에 적합합니다.
   - 이 템플릿은 프록시 호출이 실패할 때를 대비하여 다중 프록시를 순회(Fallback)하는 모듈을 JS 단에 작성하도록 요구하고 있습니다.
