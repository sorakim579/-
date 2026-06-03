import os
import sys
import requests
import pandas as pd
from datetime import datetime

# ==========================================
# 1. yfinance 라이브러리를 활용한 주식 데이터 수집
# ==========================================
def fetch_via_yfinance(ticker, start_date, end_date):
    """
    yfinance 라이브러리를 사용하여 주식 데이터를 가져옵니다.
    최근 Yahoo Finance의 API 정책 변경으로 인해 라이브러리가 오래된 경우 에러가 발생할 수 있습니다.
    해결책: pip install --upgrade yfinance 실행
    """
    print(f"\n[1] yfinance를 이용한 {ticker} 데이터 수집 시도...")
    try:
        import yfinance as yf
        
        # yfinance 내부적으로 블로킹을 우회하기 위해 최신 버전을 유지하는 것이 필수적입니다.
        stock = yf.Ticker(ticker)
        df = stock.history(start=start_date, end=end_date)
        
        if df.empty:
            print(f"[WARN] yfinance: {ticker} 데이터가 비어있습니다. (종목코드 또는 기간 확인 필요)")
            return None
        
        print("[OK] yfinance 수집 성공!")
        print(df.tail(5))
        return df
    except ImportError:
        print("[WARN] yfinance 라이브러리가 설치되어 있지 않습니다. 설치법: pip install yfinance")
        return None
    except Exception as e:
        print(f"[ERROR] yfinance 수집 중 오류 발생: {e}")
        print("[TIP] 해결 방법: 터미널에 'pip install --upgrade yfinance'를 입력하여 최신 버전으로 업데이트하세요.")
        return None

# ==========================================
# 2. FinanceDataReader 라이브러리를 활용한 수집 (한국 주식 강력 추천)
# ==========================================
def fetch_via_finance_datareader(ticker, start_date, end_date):
    """
    FinanceDataReader는 한국 주식(KOSPI, KOSDAQ) 및 미국 주식 데이터를 매우 안정적으로 가져오는 라이브러리입니다.
    설치: pip install finance-datareader
    """
    print(f"\n[2] FinanceDataReader를 이용한 {ticker} 데이터 수집 시도...")
    try:
        import FinanceDataReader as fdr
        
        # 한국 주식의 경우 종목코드 6자리(예: '005930'), 미국 주식은 티커(예: 'AAPL') 입력
        df = fdr.DataReader(ticker, start_date, end_date)
        
        if df.empty:
            print(f"[WARN] FinanceDataReader: {ticker} 데이터가 비어있습니다.")
            return None
            
        print("[OK] FinanceDataReader 수집 성공!")
        print(df.tail(5))
        return df
    except ImportError:
        print("[WARN] FinanceDataReader 라이브러리가 설치되어 있지 않습니다. 설치법: pip install finance-datareader")
        return None
    except Exception as e:
        print(f"[ERROR] FinanceDataReader 수집 중 오류 발생: {e}")
        print("[TIP] 해결 방법: 터미널에 'pip install --upgrade finance-datareader'를 입력하여 업데이트하세요.")
        return None

# ==========================================
# 3. Naver Finance API 직접 호출 (별도 라이브러리 없이 가장 안정적인 한국 주식 방법)
# ==========================================
def fetch_via_naver_api(ticker, count=100):
    """
    네이버 금융에서 제공하는 XML/JSON API를 직접 호출하여 한국 주식 데이터를 가져옵니다.
    별도의 무거운 라이브러리 설치 없이 requests만으로 작동하며, 차단 위험이 매우 적고 안정적입니다.
    """
    print(f"\n[3] Naver Finance API 직접 호출을 통한 한국 주식({ticker}) 데이터 수집 시도...")
    
    # 한국 주식 코드는 보통 6자리 숫자이므로, 알파벳인 미국 주식은 네이버 API로 호출 불가
    if not ticker.isdigit():
        print("[WARN] 네이버 API는 한국 주식(6자리 숫자 종목코드)만 지원합니다. 미국 주식은 yfinance를 사용하세요.")
        return None
        
    url = f"https://fchart.stock.naver.com/sise.nhn?symbol={ticker}&timeframe=day&count={count}&requestType=0"
    
    # 봇 차단을 우회하기 위한 브라우저 User-Agent 설정 (중요!)
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        import xml.etree.ElementTree as ET
        
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            print(f"[ERROR] 네이버 API 호출 실패 (HTTP Status: {response.status_code})")
            return None
            
        # XML 파싱
        tree = ET.ElementTree(ET.fromstring(response.text))
        root = tree.getroot()
        
        chartdata = root.find('chartdata')
        if chartdata is None:
            print("[WARN] 데이터를 찾을 수 없습니다.")
            return None
            
        rows = []
        for item in chartdata.findall('item'):
            data_str = item.get('data')
            # 데이터 포맷: "날짜|시가|고가|저가|종가|거래량"
            fields = data_str.split('|')
            rows.append({
                'Date': datetime.strptime(fields[0], '%Y%m%d'),
                'Open': int(fields[1]),
                'High': int(fields[2]),
                'Low': int(fields[3]),
                'Close': int(fields[4]),
                'Volume': int(fields[5])
            })
            
        df = pd.DataFrame(rows)
        df.set_index('Date', inplace=True)
        
        print("[OK] 네이버 Finance API 수집 성공!")
        print(df.tail(5))
        return df
    except Exception as e:
        print(f"[ERROR] 네이버 API 직접 호출 중 오류 발생: {e}")
        return None

if __name__ == "__main__":
    print("=" * 60)
    print("  파이썬 주식 데이터 수집 문제 해결 & 테스트 스크립트")
    print("=" * 60)
    
    # 테스트할 종목코드 설정
    kr_ticker_yf = "005930.KS"
    kr_ticker_raw = "005930"
    us_ticker = "AAPL"
    
    start_date = "2025-01-01"
    end_date = datetime.today().strftime('%Y-%m-%d')
    
    # 1단계: yfinance 테스트
    fetch_via_yfinance(kr_ticker_yf, start_date, end_date)
    fetch_via_yfinance(us_ticker, start_date, end_date)
    
    # 2단계: FinanceDataReader 테스트
    fetch_via_finance_datareader(kr_ticker_raw, start_date, end_date)
    fetch_via_finance_datareader(us_ticker, start_date, end_date)
    
    # 3단계: 라이브러리 종속성 없는 네이버 API 직접 호출 테스트
    fetch_via_naver_api(kr_ticker_raw, count=100)
    
    print("\n" + "=" * 60)
    print("[TIP] 종합 조치 요령:")
    print("1. 'yfinance' 사용 중 오류: 최신 보안 패치 적용을 위해 아래 명령어를 터미널에 입력하세요.")
    print("   -> pip install --upgrade yfinance pandas")
    print("2. 'FinanceDataReader' 사용 중 오류: 최신 정보 반영을 위해 아래 명령어를 실행하세요.")
    print("   -> pip install --upgrade finance-datareader")
    print("3. HTTP 403 Forbidden / 차단 오류: requests나 urllib 사용 시 반드시 headers에 'User-Agent'를 추가하세요.")
    print("=" * 60)
