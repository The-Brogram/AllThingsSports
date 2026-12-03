"""AllThingsInvesting news: check a new edition and add it to invnews.json.

The cloud routine "TheBrogram · Investing news" writes one edition (morning or evening) of plain-language summaries of the
biggest market-moving stories, then runs:

    python3 news_check.py --add /tmp/edition.json [--file invnews.json]

Nothing is written unless every check passes; the problems are printed so the writer can fix them and run it again.
`python3 news_check.py --file invnews.json` only checks the file already there.

Edition format (one JSON object):
  {"edition": "morning" | "evening",
   "written": "2026-12-03T08:05:00-05:00",          # when it was written, with the Eastern offset
   "items": [                                        # 5 to 10 stories, most market-moving first
     {"topic": one of TOPICS,
      "headline": "Fed holds rates steady and hints at one cut next year",   # own words, at most 90 characters
      "summary": "...",                              # 25 to 75 words, plain language, own words, facts only
      "why": "...",                                  # one sentence, at most 35 words: why it matters for markets
      "companies": ["NVDA"],                         # optional tickers named in the story
      "official": false,                             # true when the main source is a government or central-bank release
      "sources": [{"outlet": "Reuters", "url": "https://...", "published": "2026-12-03"}]}   # 1 to 3, the reports it is built from
   ]}
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

TOPICS = ["Fed & rates", "Economy", "Markets", "Big companies", "Energy & commodities", "Crypto", "Policy & trade", "World"]
KEEP_EDITIONS = 6          # three weekdays of morning + evening
KEEP_DAYS = 7
# Wall Street words a new investor should not have to look up. Plain swaps are suggested in the error.
JARGON = {
    r"\bhead ?winds?\b": "problems / things holding it back", r"\btail ?winds?\b": "things helping it",
    r"\bhawkish\b": "leaning toward higher rates", r"\bdovish\b": "leaning toward lower rates",
    r"\bbullish\b": "expecting prices to rise", r"\bbearish\b": "expecting prices to fall",
    r"\bbasis points?\b|\bbps\b": "say it in percentage points (0.25 points)", r"\by/?o/?y\b|\byear-over-year\b": "from a year earlier",
    r"\bq/?o/?q\b": "from the quarter before", r"\beps\b": "profit per share", r"\bebitda\b": "operating profit",
    r"\bguidance\b": "forecast", r"\brisk-?on\b|\brisk-?off\b": "say what investors did", r"\bmacro\b": "the economy",
    r"\bsynerg": "say what is saved or gained", r"\btop[- ]line\b": "sales", r"\bbottom[- ]line\b": "profit",
    r"\bpriced in\b": "already expected", r"\bdovish|\bhawks?\b|\bdoves?\b": "say what they want rates to do",
    r"\bmulti-?ple expansion\b": "shares got more expensive", r"\bconsensus\b": "what analysts expected",
    r"\bsequential(ly)?\b": "from the quarter before", r"\bcapex\b": "spending on buildings and equipment",
    r"\bmoat\b": "lead over rivals", r"\bvolatility\b|\bvol\b": "big price swings",
    r"\bpivot\b": "change of direction", r"\bstagflation\b": "rising prices with a stalling economy",
}
# Only original reporting from established outlets, official releases and company press releases. Aggregators and
# reprint sites are refused: link the outlet that did the reporting.
OUTLETS = ["reuters.com", "apnews.com", "cnbc.com", "bloomberg.com", "wsj.com", "ft.com", "marketwatch.com", "barrons.com",
           "finance.yahoo.com", "nytimes.com", "washingtonpost.com", "axios.com", "cnn.com", "bbc.com", "bbc.co.uk",
           "economist.com", "foxbusiness.com", "politico.com", "npr.org", "fortune.com", "theguardian.com", "semafor.com",
           "investors.com", "morningstar.com", "cmegroup.com",
           "federalreserve.gov", "bls.gov", "bea.gov", "treasury.gov", "home.treasury.gov", "sec.gov", "census.gov",
           "whitehouse.gov", "ustr.gov", "eia.gov", "fdic.gov", "congress.gov", "ecb.europa.eu", "bankofengland.co.uk", "boj.or.jp",
           "businesswire.com", "prnewswire.com", "globenewswire.com"]
COMPANY_SITE = re.compile(r"^(investors?|ir|newsroom|news|press)\.[a-z0-9-]+\.[a-z.]+$")
# Analyst and strategist forecasts of where the market or a share price will go are left out (Josh: no fluff).
FORECAST_CHATTER = r"\bprice target\b|\btarget of\b|\byear-end target\b|\bstrategists?\b|\bupgrade[ds]?\b|\bdowngrade[ds]?\b|\boutperform\b|\boverweight\b|\bunderweight\b"


def outlet_ok(url):
    host = re.sub(r"^www\.", "", (re.match(r"https://([^/]+)", url) or [None, ""])[1].lower())
    return any(host == d or host.endswith("." + d) for d in OUTLETS) or bool(COMPANY_SITE.match(host))


ADVICE = [r"\byou should\b", r"\bbuy now\b", r"\bsell now\b", r"\bguarantee", r"\bcan'?t lose\b", r"\bsure thing\b",
          r"\bmust[- ]buy\b", r"\bstocks? to buy\b", r"\bto watch\b.*\bbuy\b", r"\bwe recommend\b", r"\bbargain\b"]


def words(s):
    return re.findall(r"[A-Za-z0-9$%.'’-]+", s)


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 1
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(n, 1)


def grade(text):
    """Flesch-Kincaid grade level, rough. Numbers and tickers count as one syllable."""
    sents = max(1, len(re.findall(r"[.!?](\s|$)", text)))
    ws = [w for w in words(text) if re.search(r"[A-Za-z]", w)]
    if not ws:
        return 0
    syl = sum(1 if w.isupper() else syllables(w) for w in ws)
    return 0.39 * len(ws) / sents + 11.8 * syl / len(ws) - 15.59


def parse_time(s):
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else None


def check_edition(ed, now=None):
    now = now or datetime.now(timezone.utc)
    bad = []
    if not isinstance(ed, dict):
        return ["the edition must be one JSON object"]
    if ed.get("edition") not in ("morning", "evening"):
        bad.append('"edition" must be "morning" or "evening"')
    w = parse_time(ed.get("written"))
    if not w:
        bad.append('"written" must be a full time with its offset, like 2026-12-03T08:05:00-05:00')
    elif abs((now - w).total_seconds()) > 36 * 3600:
        bad.append(f'"written" ({ed.get("written")}) is not within a day and a half of now')
    items = ed.get("items")
    if not isinstance(items, list) or not 5 <= len(items) <= 10:
        return bad + ['"items" must list 5 to 10 stories']
    seen_url, seen_head = set(), set()
    for i, it in enumerate(items, 1):
        tag = f"story {i}"
        if not isinstance(it, dict):
            bad.append(f"{tag}: must be an object")
            continue
        if it.get("topic") not in TOPICS:
            bad.append(f'{tag}: topic must be one of {TOPICS}')
        h, s, y = str(it.get("headline", "")).strip(), str(it.get("summary", "")).strip(), str(it.get("why", "")).strip()
        if not h or len(h) > 90:
            bad.append(f"{tag}: headline must be 1 to 90 characters (has {len(h)})")
        if h.lower() in seen_head:
            bad.append(f"{tag}: same headline as an earlier story")
        seen_head.add(h.lower())
        n = len(words(s))
        if not 25 <= n <= 75:
            bad.append(f"{tag}: summary must be 25 to 75 words (has {n})")
        if not y or len(words(y)) > 35:
            bad.append(f'{tag}: "why" must be one sentence of at most 35 words')
        text = " ".join((h, s, y))
        for pat, swap in JARGON.items():
            m = re.search(pat, text, re.I)
            if m:
                bad.append(f'{tag}: jargon "{m.group(0)}": {swap}')
        for pat in ADVICE:
            m = re.search(pat, text, re.I)
            if m:
                bad.append(f'{tag}: reads as advice or a promise ("{m.group(0)}"): report what happened instead')
        m = re.search(FORECAST_CHATTER, h + " " + s, re.I)
        if m:
            bad.append(f'{tag}: analyst or strategist forecast ("{m.group(0)}"): leave these out; report what happened')
        g = grade(s + " " + y)
        if g > 12:
            bad.append(f"{tag}: too hard to read (grade {g:.1f}; aim for 9 or lower): shorter sentences, plainer words")
        srcs = it.get("sources")
        if not isinstance(srcs, list) or not 1 <= len(srcs) <= 3:
            bad.append(f"{tag}: needs 1 to 3 sources")
            continue
        for src in srcs:
            u = str((src or {}).get("url", ""))
            if not re.match(r"https://[^\s/]+\.[^\s/]+/\S+", u):
                bad.append(f"{tag}: source url must be a full https link to the story ({u or 'missing'})")
            if u and not outlet_ok(u):
                bad.append(f"{tag}: {u.split('/')[2] if u.count('/') > 2 else u} is not on the list of outlets (original reporting, "
                           "official releases or company press releases only): link the outlet that did the reporting")
            if u in seen_url:
                bad.append(f"{tag}: the same link is used by an earlier story")
            seen_url.add(u)
            if not str((src or {}).get("outlet", "")).strip():
                bad.append(f"{tag}: every source needs its outlet's name")
            p = str((src or {}).get("published", ""))[:10]
            try:
                pd = datetime.strptime(p, "%Y-%m-%d").date()
                if w and not timedelta(days=-1) <= (w.date() - pd) <= timedelta(days=4):
                    bad.append(f"{tag}: source dated {p} is not from the last four days")
            except ValueError:
                bad.append(f'{tag}: source "published" must be a date like 2026-12-03')
        cos = it.get("companies", [])
        if not isinstance(cos, list) or any(not re.fullmatch(r"[A-Z][A-Z0-9.-]{0,6}", str(c)) for c in cos):
            bad.append(f"{tag}: companies must be a list of tickers like NVDA")
    seen_co = {}
    for i, it in enumerate(items, 1):
        for c in (it.get("companies") or []) if isinstance(it, dict) else []:
            seen_co.setdefault(c, []).append(i)
    for c, where in seen_co.items():
        if len(where) > 2:
            bad.append(f"{c} is in {len(where)} stories ({', '.join(map(str, where))}): merge them, at most two stories per company")
    return bad


def merge(store, ed, now=None):
    now = now or datetime.now(timezone.utc)
    eds = [e for e in (store or {}).get("editions", []) if parse_time(e.get("written"))]
    eds = [e for e in eds if not (e.get("edition") == ed["edition"] and parse_time(e["written"]).date() == parse_time(ed["written"]).date())]
    eds.append(ed)
    eds.sort(key=lambda e: parse_time(e["written"]), reverse=True)
    eds = [e for e in eds if now - parse_time(e["written"]) <= timedelta(days=KEEP_DAYS)][:KEEP_EDITIONS]
    return {"about": "Plain-language summaries of the biggest market-moving stories, written by AI (Claude) from the reports linked under each one. Facts only, no advice.",
            "topics": TOPICS, "updated": ed["written"], "editions": eds}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--add", help="new edition JSON to check and add")
    ap.add_argument("--file", default="invnews.json")
    a = ap.parse_args()
    store = json.load(open(a.file)) if os.path.exists(a.file) else {}
    if a.add:
        ed = json.load(open(a.add))
        bad = check_edition(ed)
        if bad:
            print("NOT ADDED. Fix these and run again:\n- " + "\n- ".join(bad))
            sys.exit(1)
        out = merge(store, ed)
        tmp = a.file + ".tmp"
        with open(tmp, "w") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        os.replace(tmp, a.file)
        g = [grade(i["summary"] + " " + i["why"]) for i in ed["items"]]
        print(f"added the {ed['edition']} edition: {len(ed['items'])} stories, reading grade {sum(g)/len(g):.1f} on average; "
              f"{len(out['editions'])} editions kept in {a.file}")
        return
    eds = store.get("editions", [])
    if not eds:
        print(f"{a.file}: no editions yet")
        return
    bad = check_edition(eds[0], now=parse_time(eds[0].get("written")))
    print(f"{a.file}: {len(eds)} editions, newest {eds[0].get('written')}: " + ("all checks pass" if not bad else "; ".join(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
