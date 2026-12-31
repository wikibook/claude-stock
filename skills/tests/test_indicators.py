# -*- coding: utf-8 -*-
"""stock-indicator-checklist/scripts/indicators.py 회귀 테스트.

실행:  python -m unittest skills/tests/test_indicators.py
(저장소 루트에서 실행. 표준 라이브러리만 사용한다.)

스킬 ZIP에는 포함하지 않는다. 정오표 S09~S14 항목의 재발을 막기 위한 검사다.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "stock-indicator-checklist", "scripts", "indicators.py")
SAMPLE = os.path.join(HERE, "..", "samples", "sample_prices.csv")


def run(*args):
    proc = subprocess.run([sys.executable, "-I", SCRIPT] + list(args),
                          capture_output=True, text=True, encoding="utf-8")
    return proc.returncode, proc.stdout, proc.stderr


def run_json(*args):
    code, out, err = run(*args, "--json")
    assert code == 0, err
    return json.loads(out)


def csv_file(rows, header="일자,종가"):
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(header + "\n")
        for r in rows:
            f.write(",".join(str(c) for c in r) + "\n")
    return path


def prices(n, start=10000, step=37):
    """n거래일 가상 종가. 주말을 건너뛰어 날짜를 만든다."""
    import datetime
    d = datetime.date(2026, 1, 5)
    out = []
    p = start
    while len(out) < n:
        if d.weekday() < 5:
            p += step if len(out) % 3 else -step // 2
            out.append((d.isoformat(), p))
        d += datetime.timedelta(days=1)
    return out


class SampleCsv(unittest.TestCase):
    """EXAMPLES.md 표의 확인용 값과 일치해야 한다."""

    def test_sample_values(self):
        res = run_json("tech", SAMPLE)
        self.assertEqual(res["자료"]["거래일"], 133)
        self.assertEqual(res["자료"]["끝"], "2026-09-11")
        self.assertEqual(res["자료"]["종가"], 65900)
        self.assertEqual(res["자료"]["수정주가"], "미확인(원본 종가 열)")
        self.assertEqual(res["이동평균"], {"5일": 66860.0, "20일": 64990.0, "60일": 66320.0})
        self.assertAlmostEqual(res["RSI14"]["값"], 51.38, places=2)
        self.assertAlmostEqual(res["MACD"]["MACD"], 219.2, places=1)
        self.assertAlmostEqual(res["MACD"]["시그널"], -71.3, places=1)
        self.assertAlmostEqual(res["MACD"]["히스토그램"], 290.49, places=2)
        dates = [c["날짜"] for c in res["교차"]["5/20일"]]
        self.assertEqual(dates, ["2026-06-26", "2026-07-14", "2026-08-05", "2026-08-06", "2026-09-03"])
        # S13: 전략 수익률로 오해하지 않도록 이름을 바꿨다
        self.assertIn("교차일 종가 대비 마지막 종가 변화율(%)", res["교차"]["5/20일"][0])
        self.assertNotIn("그 뒤 등락(%)", res["교차"]["5/20일"][0])

    def test_whole_file_crosses(self):
        res = run_json("tech", SAMPLE, "--recent", "133")
        self.assertEqual(len(res["교차"]["5/20일"]), 9)


class DateParsing(unittest.TestCase):
    """S10: 존재하지 않는 날짜와 끝에 글자가 붙은 날짜를 거부한다."""

    def test_invalid_dates_dropped(self):
        rows = prices(30)
        rows[3] = ("2026-02-31", rows[3][1])
        rows[4] = ("2026-13-01", rows[4][1])
        rows[5] = (rows[5][0] + "blah", rows[5][1])
        res = run_json("tech", csv_file(rows))
        self.assertEqual(res["자료"]["거래일"], 27)
        self.assertTrue(any("3행" in n for n in res["주의"]))

    def test_accepts_common_formats(self):
        rows = [("20260105", 100), ("2026.01.06", 101), ("2026/01/07", 102),
                ("2026-01-08 00:00:00", 103), ("2026-01-09T09:00", 104)]
        res = run_json("tech", csv_file(rows))
        self.assertEqual(res["자료"]["거래일"], 5)
        self.assertEqual(res["자료"]["시작"], "2026-01-05")

    def test_rejects_bad_time_and_mixed_separators(self):
        """정오표 078: 잘못된 시각, 섞이거나 빠진 구분자, 2월 30일은 거부한다."""
        rows = prices(20)
        bad = ["2026-12-31 99:99", "2026-01-05 24:00", "2026-1231", "2026-12/31",
               "2026.12-31", "2026-02-30", "2023-02-29"]
        for i, s in enumerate(bad):
            rows[i] = (s, rows[i][1])
        res = run_json("tech", csv_file(rows))
        self.assertEqual(res["자료"]["거래일"], 20 - len(bad))
        self.assertTrue(any("%d행" % len(bad) in n for n in res["주의"]))

    def test_leap_day_and_valid_time_accepted(self):
        rows = [("2024-02-28", 100), ("2024-02-29", 101), ("2024.03.04 15:30", 102),
                ("2024/03/05T15:30:00", 103), ("20240306", 104)]
        res = run_json("tech", csv_file(rows))
        self.assertEqual(res["자료"]["거래일"], 5)
        self.assertEqual(res["자료"]["시작"], "2024-02-28")
        self.assertEqual(res["자료"]["끝"], "2024-03-06")
        self.assertFalse(any("제외했습니다" in n for n in res["주의"]))


class RatioInputs(unittest.TestCase):
    """S11: 음수 주가와 NaN을 거부하고 JSON에 NaN을 쓰지 않는다."""

    def test_negative_price_rejected(self):
        code, out, err = run("ratio", "--price", "-100", "--eps", "10", "--bps", "20")
        self.assertNotEqual(code, 0)
        self.assertIn("주가", err)

    def test_nan_rejected(self):
        for bad in ("nan", "inf", "-inf"):
            code, out, err = run("ratio", "--price", bad, "--eps", "10", "--bps", "20", "--json")
            self.assertNotEqual(code, 0, bad)
            self.assertNotIn("NaN", out)

    def test_negative_eps_is_allowed(self):
        res = run_json("ratio", "--price", "5000", "--eps", "-300", "--bps", "9000")
        self.assertNotIn("PER", res)
        self.assertAlmostEqual(res["PBR"]["계산값"], 0.56, places=2)
        self.assertTrue(any("적자" in n for n in res["주의"]))

    def test_roe_reports_pp_difference(self):
        res = run_json("ratio", "--price", "84000", "--eps", "3000", "--bps", "60000", "--roe", "5")
        self.assertIn("차이(%p)", res["ROE(%)"])
        self.assertAlmostEqual(res["PER"]["계산값"], 28.0, places=1)


class ShortData(unittest.TestCase):
    """S12: 자료가 짧으면 0이 아니라 계산 불가로 표시한다."""

    def test_rsi_counts_none_when_too_short(self):
        res = run_json("tech", csv_file(prices(14)))
        self.assertIsNone(res["RSI14"]["값"])
        self.assertIsNone(res["RSI14"]["최근 70 이상 일수"])
        self.assertIsNone(res["RSI14"]["최근 30 이하 일수"])
        self.assertEqual(res["RSI14"]["RSI 관측 가능 일수(최근 구간)"], 0)
        self.assertTrue(any("계산 불가" in n for n in res["주의"]))

    def test_various_lengths_do_not_crash(self):
        for n in (2, 15, 20, 34, 60, 200):
            res = run_json("tech", csv_file(prices(n)))
            self.assertEqual(res["자료"]["거래일"], n)

    def test_constant_prices(self):
        rows = [(d, 1000) for d, _ in prices(40)]
        res = run_json("tech", csv_file(rows))
        self.assertIsNone(res["RSI14"]["값"])
        self.assertIsNone(res["볼린저"]["위치(%B)"])

    def test_duplicate_dates(self):
        rows = prices(30)
        rows.append(rows[-1])
        res = run_json("tech", csv_file(rows))
        self.assertEqual(res["자료"]["거래일"], 30)
        self.assertTrue(any("중복된 날짜" in n for n in res["주의"]))


class CloseColumn(unittest.TestCase):
    """S09: 수정종가를 우선하고, 현재가는 자동 선택하지 않는다."""

    def test_adjusted_close_preferred(self):
        rows = [(d, p * 2, p) for d, p in prices(30)]
        res = run_json("tech", csv_file(rows, header="일자,종가,수정종가"))
        self.assertEqual(res["자료"]["종가 열"], "수정종가")
        self.assertEqual(res["자료"]["수정주가"], "수정종가 열 사용")
        self.assertTrue(any("수정종가" in n for n in res["주의"]))

    def test_explicit_raw_close(self):
        rows = [(d, p * 2, p) for d, p in prices(30)]
        res = run_json("tech", csv_file(rows, header="일자,종가,수정종가"), "--close-col", "종가")
        self.assertEqual(res["자료"]["종가 열"], "종가")
        self.assertEqual(res["자료"]["수정주가"], "미확인(원본 종가 열)")

    def test_intraday_column_not_auto_selected(self):
        code, out, err = run("tech", csv_file(prices(30), header="일자,현재가"))
        self.assertNotEqual(code, 0)
        self.assertIn("--close-col", err)
        res = run_json("tech", csv_file(prices(30), header="일자,현재가"), "--close-col", "현재가")
        self.assertEqual(res["자료"]["거래일"], 30)


class JumpWarning(unittest.TestCase):
    """S14: 경고 조건과 문구의 숫자가 같다."""

    def test_jump_message_matches_threshold(self):
        rows = prices(30)
        rows[10] = (rows[10][0], rows[9][1] * 1.31)
        res = run_json("tech", csv_file(rows))
        msg = [n for n in res["주의"] if "넘게 변한 구간" in n]
        self.assertEqual(len(msg), 1)
        self.assertIn("30%", msg[0])
        self.assertIn(rows[10][0], msg[0])
        self.assertNotIn("하루에", msg[0])
        self.assertNotIn("비어 있을 수", msg[0])  # 제외한 행이 없으면 누락 안내를 붙이지 않는다
        rows[10] = (rows[10][0], rows[9][1] * 1.29)
        res = run_json("tech", csv_file(rows))
        self.assertFalse(any("넘게 변한 구간" in n for n in res["주의"]))

    def test_jump_message_mentions_dropped_rows(self):
        """정오표 079: 제외된 행이 있으면 급등락 문구에 거래일 누락 가능성을 함께 적는다."""
        rows = prices(30)
        rows[9] = ("2026-02-31", rows[9][1])
        rows[10] = (rows[10][0], rows[8][1] * 1.31)
        res = run_json("tech", csv_file(rows))
        self.assertEqual(res["자료"]["거래일"], 29)
        msg = [n for n in res["주의"] if "넘게 변한 구간" in n]
        self.assertEqual(len(msg), 1)
        self.assertIn("비어 있을 수", msg[0])

    def test_trading_days_note_present(self):
        """정오표 080: '거래일'이 유효 종가 행 수임을 결과에 적는다."""
        res = run_json("tech", csv_file(prices(30)))
        self.assertIn("유효한 종가 행 수", res["거래일 설명"])


if __name__ == "__main__":
    unittest.main()
