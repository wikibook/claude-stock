#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""주식 지표 계산기 (표준 라이브러리만 사용, Python 3.8+)

  python indicators.py ratio --price 40000 --eps 2000 --bps 20000 --roe 10
  python indicators.py tech 시세.csv [--recent 60] [--json]

계산 방식
- SMA: 단순평균 / EMA: 첫 값은 n일 SMA, 이후 a=2/(n+1)
- RSI: 와일더 평활 / 볼린저: 모집단 표준편차(n으로 나눔)
- 종가 열은 수정종가(adj close)를 먼저 찾고, 없으면 종가(close)를 쓴다.
  '현재가' 열은 장중 값일 수 있어 자동으로 쓰지 않는다(--close-col로 지정).
- 입력은 CSV만 읽는다. 엑셀(XLSX)은 날짜·종가 열을 확인해 CSV로 저장한 뒤 넣는다.
- 날짜는 YYYYMMDD, YYYY-MM-DD, YYYY.MM.DD, YYYY/MM/DD(뒤에 HH:MM(:SS) 가능)만 받고,
  실제로 존재하는 날짜·시각인지 확인한다. 그 밖의 행은 제외하고 '주의'에 행 수를 적는다.
"""
import argparse, csv, datetime, json, math, re, sys

DATE = ("날짜", "일자", "date", "거래일", "영업일자", "stck_bsop_date")
# 앞에 있는 이름을 먼저 고른다: 수정주가가 있으면 수정주가를 우선한다.
ADJ_CLOSE = ("수정종가", "adj close", "adjclose", "adj_close", "adjusted close")
RAW_CLOSE = ("종가", "close", "stck_clpr")
CLOSE = ADJ_CLOSE + RAW_CLOSE
INTRADAY = ("현재가", "stck_prpr")  # 자동 선택 제외
JUMP = 0.30  # 인접한 두 행 사이 종가 변화율 경고 기준(30%). 아래 안내 문구의 숫자와 같아야 한다.


def die(msg):
    sys.exit("오류: " + msg)


def num(s):
    s = re.sub(r"[,\s원₩$]", "", str(s or ""))
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


# 허용 형식: YYYYMMDD, YYYY-MM-DD, YYYY.MM.DD, YYYY/MM/DD (구분자는 같은 것을 두 번),
# 뒤에 ' ' 또는 'T'와 HH:MM(:SS)을 붙일 수 있다. 구분자가 섞이거나 빠진 값은 거부한다.
_DAY = re.compile(
    r"^\s*(\d{4})(?:(\d{2})(\d{2})|([-./])(\d{1,2})\4(\d{1,2}))"
    r"(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?\s*$")


def day(s):
    """문자열 전체가 허용 형식의 날짜(선택적으로 시각 포함)이고, 실제로 존재하는 날짜·시각이어야 한다."""
    m = _DAY.match(str(s or ""))
    if not m:
        return None
    y, m8, d8, _, m1, d1, hh, mi, ss = m.groups()
    try:
        return datetime.datetime(int(y), int(m8 or m1), int(d8 or d1),
                                 int(hh or 0), int(mi or 0), int(ss or 0)).date().isoformat()
    except ValueError:
        return None


def load(path, dcol, ccol):
    for enc in ("utf-8-sig", "cp949"):
        try:
            with open(path, encoding=enc, newline="") as f:
                text = f.read()
            break
        except UnicodeDecodeError:
            continue
        except OSError as e:
            die("파일을 열 수 없습니다: %s" % e)
    else:
        die("파일 인코딩을 해석할 수 없습니다. UTF-8 CSV로 저장한 뒤 다시 시도하세요.")
    head = text.split("\n", 1)[0]
    rows = list(csv.DictReader(text.splitlines(), delimiter="\t" if "\t" in head else ","))
    if not rows:
        die("자료가 없습니다.")
    cols = {(c or "").strip().lower(): c for c in rows[0]}
    have = ", ".join(filter(None, cols.values()))

    def pick(given, names, label):
        if given:
            if given.strip().lower() not in cols:
                die("'%s' 열이 없습니다. 있는 열: %s" % (given, have))
            return cols[given.strip().lower()]
        for n in names:
            if n in cols:
                return cols[n]
        hint = ""
        if any(n in cols for n in INTRADAY):
            hint = (" '현재가' 열은 장중 값일 수 있어 자동으로 쓰지 않습니다."
                    " 일봉 종가가 맞다면 --close-col 현재가 처럼 열을 지정하세요.")
        die("%s 열을 찾지 못했습니다. 있는 열: %s.%s" % (label, have, hint))

    dc, cc = pick(dcol, DATE, "날짜"), pick(ccol, CLOSE, "종가")
    notes = []
    adjusted = cc.strip().lower() in ADJ_CLOSE
    if not ccol and adjusted and any(n in cols for n in RAW_CLOSE):
        notes.append("종가와 수정종가 열이 있어 수정종가(%s)를 사용했습니다. 조정 전 종가로 계산하려면 --close-col 종가 옵션을 지정하세요." % cc)
    if not adjusted:
        notes.append("'%s' 열이 분할·증자를 반영한 수정주가인지는 이 파일만으로 알 수 없습니다. 자료 제공처의 기준을 확인하세요." % cc)
    out, bad, dup = {}, 0, 0
    for r in rows:
        d, c = day(r.get(dc)), num(r.get(cc))
        if not d or c is None or c <= 0:
            bad += 1
            continue
        dup += d in out
        out[d] = c
    if bad:
        notes.append("유효하지 않은 날짜 또는 종가가 포함된 %d행을 제외했습니다(존재하지 않는 날짜, 빈 값, 0 이하 가격 포함). 일부 거래일이 누락되었을 수 있습니다." % bad)
    if dup:
        notes.append("중복된 날짜 %d행은 마지막 값을 사용했습니다." % dup)
    ds = sorted(out)
    meta = {"날짜 열": dc, "종가 열": cc, "수정주가": "수정종가 열 사용" if adjusted else "미확인(원본 종가 열)"}
    return ds, [out[d] for d in ds], notes, meta, bad


def sma(x, n):
    return [None if i < n - 1 else sum(x[i - n + 1:i + 1]) / n for i in range(len(x))]


def ema(x, n):
    out = [None] * len(x)
    s = next((i for i, v in enumerate(x) if v is not None), len(x))
    if len(x) - s < n:
        return out
    k = s + n - 1
    out[k] = sum(x[s:k + 1]) / n
    a = 2 / (n + 1)
    for i in range(k + 1, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def rsi(x, n):
    out = [None] * len(x)
    if len(x) <= n:
        return out
    d = [b - a for a, b in zip(x, x[1:])]
    up = sum(max(v, 0) for v in d[:n]) / n
    dn = sum(max(-v, 0) for v in d[:n]) / n
    for i in range(n, len(x)):
        if i > n:
            up = (up * (n - 1) + max(d[i - 1], 0)) / n
            dn = (dn * (n - 1) + max(-d[i - 1], 0)) / n
        # 움직임이 전혀 없으면 세기를 말할 수 없으므로 비워 둔다
        out[i] = None if up + dn == 0 else 100 * up / (up + dn)
    return out


def crosses(ds, a, b):
    """a가 b를 뚫은 날. 같은 값인 날은 건너뛰고 부호가 바뀐 날만 센다."""
    out, prev = [], 0
    for d, p, q in zip(ds, a, b):
        if p is None or q is None or p == q:
            continue
        s = 1 if p > q else -1
        if prev and s != prev:
            out.append((d, s))
        prev = s
    return out


def tech(a):
    ds, x, notes, meta, dropped = load(a.file, a.date_col, a.close_col)
    n = len(x)
    if n < 2:
        die("계산에 사용할 수 있는 유효 종가가 %d개뿐입니다." % n)
    periods = a.ma
    ma = {p: sma(x, p) for p in periods}
    r = rsi(x, 14)
    e12, e26 = ema(x, 12), ema(x, 26)
    m = [None if p is None or q is None else p - q for p, q in zip(e12, e26)]
    sig = ema(m, 9)
    h = [None if p is None or q is None else p - q for p, q in zip(m, sig)]
    mid = sma(x, 20)
    sd = [None if c is None else math.sqrt(sum((v - c) ** 2 for v in x[i - 19:i + 1]) / 20) for i, c in enumerate(mid)]
    width = [None if c is None else 400 * s / c for c, s in zip(mid, sd)]
    recent = a.recent or max(60, periods[-1])
    start = ds[max(0, n - recent)]
    pairs = {"%d/%d일" % (p, q): crosses(ds, ma[p], ma[q]) for p, q in zip(periods, periods[1:])}

    def trend(v):
        return round((v[-1] / v[-6] - 1) * 100, 2) if len(v) > 5 and v[-6] is not None else None

    last = lambda v: None if v[-1] is None else round(v[-1], 2)
    up = low = pb = None
    if mid[-1] is not None:
        up, low = mid[-1] + 2 * sd[-1], mid[-1] - 2 * sd[-1]
        pb = None if sd[-1] == 0 else round((x[-1] - low) / (up - low) * 100, 1)
    recent_w = [w for w in width[-recent:] if w is not None]
    rsi_recent = [v for v in r[-recent:] if v is not None]
    data = {"시작": ds[0], "끝": ds[-1], "거래일": n, "종가": x[-1]}
    data.update(meta)
    res = {
        "자료": data,
        "이동평균": {"%d일" % p: last(ma[p]) for p in periods},
        "이동평균 방향(5거래일 전 대비 %)": {"%d일" % p: trend(ma[p]) for p in periods},
        "교차": {k: [
            {"날짜": d, "종류": "골든크로스" if s > 0 else "데드크로스", "그날 종가": x[ds.index(d)],
             "교차일 종가 대비 마지막 종가 변화율(%)": round((x[-1] / x[ds.index(d)] - 1) * 100, 1)}
            for d, s in c if d >= start] for k, c in pairs.items()},
        "RSI14": {"값": last(r), "최근 5일": [None if v is None else round(v, 1) for v in r[-5:]],
                  "RSI 관측 가능 일수(최근 구간)": len(rsi_recent),
                  "최근 70 이상 일수": sum(v >= 70 for v in rsi_recent) if rsi_recent else None,
                  "최근 30 이하 일수": sum(v <= 30 for v in rsi_recent) if rsi_recent else None},
        "MACD": {"MACD": last(m), "시그널": last(sig), "히스토그램": last(h),
                 "히스토그램 최근 5일": [None if v is None else round(v, 2) for v in h[-5:]],
                 "부호 변화": [{"날짜": d, "방향": "음→양" if s > 0 else "양→음"}
                            for d, s in crosses(ds, h, [None if v is None else 0 for v in h]) if d >= start]},
        "볼린저": {"상단": None if up is None else round(up, 2), "중심": last(mid),
                "하단": None if low is None else round(low, 2), "위치(%B)": pb, "밴드폭(%)": last(width),
                "최근 밴드폭 범위(%)": [round(min(recent_w), 2), round(max(recent_w), 2)] if recent_w else None},
    }
    need = [("%d일 이동평균" % p, p) for p in periods] + [("RSI", 15), ("MACD 시그널", 34), ("볼린저", 20)]
    short = ["%s(%d일 필요)" % (k, v) for k, v in need if n < v]
    if short:
        notes.append("자료 부족으로 계산 불가: " + ", ".join(short))
    if not rsi_recent and n >= 15:
        notes.append("최근 구간에 유효한 RSI 값이 없어 과매수·과매도 일수를 계산할 수 없습니다.")
    for (p, q), (k, c) in zip(zip(periods, periods[1:]), pairs.items()):
        old = [d for d, _ in c if d < start]
        if old:
            notes.append("%s선 교차가 표시 범위 이전에 %d회 더 발생했습니다(마지막 교차일: %s). 전체 교차를 보려면 --recent %d 옵션을 지정하세요." % (k, len(old), old[-1], n))
        if q <= n and start < ds[q - 1]:
            notes.append("%d일선은 %s부터 계산되므로 이전 %s선 교차는 확인할 수 없습니다." % (q, ds[q - 1], k))
    if n < 100:
        notes.append("거래일이 100일보다 적어 RSI·MACD가 증권사 화면과 다를 수 있습니다.")
    jumps = [ds[i] for i in range(1, n) if abs(x[i] / x[i - 1] - 1) > JUMP]
    if jumps:
        msg = ("연속된 입력 자료의 종가가 %d%% 넘게 변한 구간이 있습니다(구간 끝 날짜: %s). 분할·증자 같은 기업행동이 반영되지 않은 원주가일 수도 있고 실제 급등락일 수도 있으니 수정주가인지 확인하세요."
               % (round(JUMP * 100), ", ".join(jumps[:5])))
        if dropped:
            msg += " 위에서 제외한 행이 있어 인접한 두 행 사이에 거래일이 비어 있을 수 있으므로 하루 변화가 아닐 수 있습니다."
        notes.append(msg)
    if ds[-1] < (datetime.date.today() - datetime.timedelta(days=7)).isoformat():
        notes.append("자료의 마지막 거래일(%s)로부터 7일 넘게 지났습니다. 계산 결과는 해당 거래일 기준입니다." % ds[-1])
    res["최근 구간"] = "%s부터 %d거래일" % (start, min(n, recent))
    res["거래일 설명"] = "'자료'의 거래일은 유효한 종가 행 수입니다. 가상 자료이거나 거래일이 누락된 파일이면 실제 거래일 수와 다를 수 있습니다."
    res["교차일 변화율 설명"] = "교차일 종가에서 마지막 종가까지의 단순 변화율이며, 수수료·체결·매매 규칙을 포함한 전략 수익률이 아닙니다."
    res["주의"] = notes
    return res


def ratio(a):
    res, notes = {}, []
    if a.price is not None and a.price <= 0:
        die("주가는 0보다 커야 합니다(받은 값: %s)." % a.price)

    def cmp(name, calc, given, tol, why, pp=False):
        res[name] = {"계산값": round(calc, 2), "받은 값": given}
        if given is not None:
            gap = abs(calc - given) / max(abs(given), 1e-9) * 100
            res[name]["차이(%)"] = round(gap, 1)
            flag = gap > tol
            if pp:
                diff = abs(calc - given)
                res[name]["차이(%p)"] = round(diff, 2)
                flag = gap > tol and diff > 1  # 0 근처에서는 상대 오차가 불안정하므로 %p 차이도 함께 본다
            if flag:
                notes.append("%s의 계산값과 입력값이 %.1f%% 차이 납니다(표시 기준 %d%%, 오류 판정 기준 아님). %s" % (name, gap, tol, why))

    per, pbr = a.per, a.pbr
    if a.eps is not None and a.eps <= 0:
        notes.append("EPS가 0 이하이므로 일반적인 PER 비교가 어렵습니다.")
        if a.eps < 0 and a.price:
            notes.append("주가를 EPS로 나눈 값은 %.1f입니다. 낮은 PER이 아니라 적자(EPS 음수)를 의미합니다." % (a.price / a.eps))
        if a.bps and a.bps > 0:
            res["ROE 근사값(%)"] = round(a.eps / a.bps * 100, 1)
        per = None
    elif a.price and a.eps:
        cmp("PER", a.price / a.eps, a.per, 2, "주가 기준일이나 EPS 기간이 다른지 확인하세요.")
        per = a.price / a.eps
    if per is not None and per <= 0:
        notes.append("PER이 0 이하이면 일반적인 PER 비교가 어렵습니다. EPS와 이익 기준을 확인하세요.")
        per = None
    if a.bps is not None and a.bps <= 0:
        notes.append("BPS가 0 이하이면 일반적인 PBR 비교가 어렵습니다. 자본잠식 여부는 재무제표의 자본총계·자본금과 지배주주 지분 기준을 확인해 판단하세요.")
        pbr = None
    elif a.price and a.bps:
        cmp("PBR", a.price / a.bps, a.pbr, 2, "주가 기준일이나 BPS 시점이 다른지 확인하세요.")
        pbr = a.price / a.bps
    if per and pbr and pbr > 0:
        if a.per and a.per > 0 and abs(per - a.per) / a.per > 0.02:
            res["받은 PER이 맞다면 ROE(%)"] = round(pbr / a.per * 100, 2)
        cmp("ROE(%)", pbr / per * 100, a.roe, 20, "이익 기간이 섞였거나 자본이 크게 변했는지 확인하세요(기말 자본 기준 근사값).", pp=True)
    if not res and not notes:
        die("검산하려면 주가와 EPS, 주가와 BPS, 또는 PER과 PBR이 필요합니다.")
    res["주의"] = notes
    return res


def show(o, pad=""):
    for k, v in o.items():
        if isinstance(v, dict):
            print("%s%s" % (pad, k))
            show(v, pad + "  ")
        elif isinstance(v, list) and v and isinstance(v[0], (dict, str)):
            print("%s%s" % (pad, k))
            for i in v:
                print("%s  - %s" % (pad, ", ".join("%s %s" % j for j in i.items()) if isinstance(i, dict) else i))
        else:
            print("%s%s: %s" % (pad, k, "계산 불가" if v is None and k != "받은 값" else "없음" if v in (None, []) else
                               ["-" if i is None else i for i in v] if isinstance(v, list) else v))


def ma_list(s):
    try:
        v = [int(i) for i in s.split(",")]
    except ValueError:
        v = []
    if len(v) < 2 or min(v) < 1 or v != sorted(set(v)):
        raise argparse.ArgumentTypeError("5,20,60처럼 작은 수부터 두 개 이상 적어 주세요.")
    return v


def finite(s):
    """argparse용: nan, inf 같은 값을 거부한다."""
    try:
        v = float(str(s).replace(",", ""))
    except ValueError:
        raise argparse.ArgumentTypeError("숫자가 아닙니다: %s" % s)
    if not math.isfinite(v):
        raise argparse.ArgumentTypeError("유한한 숫자만 받습니다: %s" % s)
    return v


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="주식 지표 계산기")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tech", help="일봉 CSV로 기술 지표 계산")
    t.add_argument("file")
    t.add_argument("--date-col")
    t.add_argument("--close-col", help="종가 열 이름. 기본적으로 수정종가 계열을 우선 선택하고, 없으면 종가 계열을 사용")
    t.add_argument("--ma", type=ma_list, default=[5, 20, 60], help="기본값 5,20,60. 인접한 두 기간의 이동평균선 교차 탐색")
    t.add_argument("--recent", type=int, help="교차와 지표 상태를 확인할 거래일 수. 기본값은 60과 최장 이동평균 기간 중 큰 값")
    r = sub.add_parser("ratio", help="PER·PBR·ROE 검산")
    for k in ("price", "eps", "bps", "per", "pbr", "roe"):
        r.add_argument("--" + k, type=finite)
    for q in (t, r):
        q.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.cmd == "tech" and a.recent is not None and a.recent < 1:
        die("--recent는 1 이상이어야 합니다.")
    res = tech(a) if a.cmd == "tech" else ratio(a)
    print(json.dumps(res, ensure_ascii=False, indent=2, allow_nan=False)) if a.json else show(res)


if __name__ == "__main__":
    main()
