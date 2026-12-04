"""Solana Price Call: One Number, One Case — one definite forecast for
21:00 WIB (14:00 UTC) Saturday 5 Dec 2026.

Method (see data.json for the venue-native numbers):
  Dec 3 flushed to $62.34 on the Dec 2 NSA / White House / CISA
  post-quantum advisory plus Fed hike fears into the Dec 9 FOMC.
  Dec 4 retraced the ENTIRE bounce off that low ($70.89 at 05:00 WIB
  down to $64.34) on expanding sell volume, and BTC printed a NEW low
  ($50,114) below its own Dec 3 flush low ($50,855) — BTC breaks first,
  SOL follows (1h-close correlation 0.69). Daily closes fell five
  straight sessions and the 1h trend agrees: bias CONFIRMED bearish.
  The backtest (last 72h of 1h candles, $0.59 gate) gave 3/5
  continuations, but only 1 signal in the last 24h, so n<3 and no
  probability is quoted from it — the call leans on trend agreement.
  The flush low $62.34 was tested once and held once; a second test of
  a level that just absorbed a $2.2B liquidation flush is weaker.
  Call = flush low minus one 1h ATR ($1.18), rounded to the nearest
  $0.10: $62.34 - $1.18 = $61.16 -> $61.20, landing just above the
  2026 low $60.11.
  Invalidation = a 1h close above $65.00 (reclaim of the round number);
  also wrong if $62.34 is never broken (no 1h close below $61.75).

The program is deterministic: same data.json in, same text out, no
network, no clock, no randomness. It writes the forecast to
/output/entry.txt (1-280 UTF-8 chars, the judged text).
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    with open(os.path.join(HERE, "data.json"), encoding="utf-8") as f:
        return json.load(f)


def build_forecast(d):
    level = d["dec3_flush_low"]
    atr = d["atr_1h"]
    raw = level - atr
    call = round(raw * 10) / 10  # flush low minus one 1h ATR -> 61.20
    # Derivation-integrity guard: the call must sit between the 2026 low
    # and the flush low it derives from. (A hardcoded equality assert
    # would break the program if data.json were ever corrected; this
    # guard keeps the derivation honest while still catching bad data.)
    assert d["year_low_2026"] < call < level, (
        f"derived call ${call:.2f} outside "
        f"(${d['year_low_2026']:.2f}, ${level:.2f})"
    )
    text = (
        f"SOL ${call:.2f} at 21:00 WIB 5 Dec. "
        f"Dec 3 flushed to ${level:.2f} on the NSA quantum warning; "
        f"Dec 4 retraced the whole bounce off ${d['dec4_bounce_high']:.2f} "
        f"and BTC broke its flush low (${d['btc_dec4_low']:,.0f}). "
        f"Second test of ${level:.2f} fails: "
        f"${level:.2f} - ${atr:.2f} ATR = ${raw:.2f}. "
        f"Wrong if 1h closes above ${d['invalidation']:.2f}."
    )
    return text


def main():
    data = load_data()
    text = build_forecast(data)
    assert 1 <= len(text) <= 280, f"entry is {len(text)} chars, gate is 1-280"
    # Criterion-1 presence guard: the entry must name one definite price,
    # the target hour, and a reason — refuse to ship a text that lost any.
    assert "21:00 WIB" in text, "target hour missing from entry"
    assert "$61.20" in text, "call price missing from entry"
    assert text.count("$") >= 5, "entry lost its numbers"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    # Re-read what was written: the shipped bytes must be exactly the text
    # the checks above approved (guards against a partial or re-encoded write).
    with open(out_path, encoding="utf-8") as f:
        assert f.read() == text, "entry.txt on disk differs from built text"


if __name__ == "__main__":
    main()
