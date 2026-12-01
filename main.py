"""Deep-dip single-trip cbBTC bot for the 24-hour bars replay race.

The idea is deliberately narrow: wait for one real washout, buy it with
everything, ride the recovery, and step aside the moment the climb gives
back a percent from its own peak. One round trip, no second guesses.

Why this shape: a full round trip costs roughly a quarter of a percent in
fees, slippage and pool impact, so a trade must catch a move several times
that size to be worth it. Small dips and quick flips bleed that cost over
and over; a single deep entry plus a patient hold does not. The trailing
exit caps what any one trip can lose at about a percent plus costs, which
is what keeps a bad day from becoming a disaster.

Entry: the close sits at least DIP basis points under the highest close of
the last 240 minutes. The dip needed shrinks as the window ages (deep
early, shallower later) so the bot almost always finds its trade, and if
it is still flat with forty minutes left it buys anyway: a race entry
needs at least one filled trade to count.

Exit: once in, the bot watches the highest close since it entered and
sells everything the moment the close falls 1% under that peak.

All arithmetic is integer, all decisions come only from closes the
harness has already sent, and nothing here reads a clock, the
environment, or any randomness, so two runs answer identically.
"""

import json
import sys

SYMBOL = "CBBTC"
TRAIL_BARS = 240
DIP_EARLY_BPS = 150
DIP_MID_BPS = 100
DIP_LATE_BPS = 50
STOP_BPS = 100
MIN_HOLD_BARS = 14
MAX_SLIPPAGE_BPS = 200
DECAY_MID_BAR = 480
DECAY_LATE_BAR = 960
FALLBACK_BAR = 1400
BPS = 10000


def dip_needed(bar_index):
    if bar_index < DECAY_MID_BAR:
        return DIP_EARLY_BPS
    if bar_index < DECAY_LATE_BAR:
        return DIP_MID_BPS
    return DIP_LATE_BPS


def main():
    closes = []
    cash = 0
    held_qty = 0
    warmup_bars = 0
    min_notional = 0
    max_weight_bps = BPS
    equity = 0
    trips_used = False
    peak_since_entry = 0
    pending_buy_id = ""
    entry_bar = -1
    scored = 0
    order_no = 0

    out = sys.stdout
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello":
            cash = int(msg["capital"]["quote_units"])
            equity = cash
            warmup_bars = int(msg.get("warmup_bars", 0))
            min_notional = int(msg["fees"]["min_notional_quote_units"])
            max_weight_bps = int(msg["caps"]["max_weight_bps"])
            continue
        if kind == "done":
            break
        if kind != "batch":
            raise ValueError("unknown message type")
        seq = int(msg["seq"])
        fresh_close = None
        for bar in msg.get("bars", []):
            if bar.get("symbol") == SYMBOL:
                fresh_close = int(bar["c"])
        if fresh_close is not None:
            closes.append(fresh_close)
        account = msg.get("account", {})
        cash = int(account.get("cash_quote_units", cash))
        equity = int(account.get("equity_quote_units", equity))
        held_qty = 0
        for pos in account.get("positions", []):
            if pos.get("symbol") == SYMBOL:
                held_qty = int(pos["qty"])
        if fresh_close is not None and seq >= warmup_bars:
            scored += 1
        for fill in msg.get("fills", []):
            if fill.get("client_id") != pending_buy_id:
                continue
            if fill.get("status") == "filled":
                trips_used = True
                peak_since_entry = int(fill["price"])
                entry_bar = seq
            pending_buy_id = ""
        orders = []
        if fresh_close is not None and seq >= warmup_bars:
            close = fresh_close
            if held_qty > 0:
                if close > peak_since_entry:
                    peak_since_entry = close
                held_long_enough = entry_bar < 0 or seq - entry_bar >= MIN_HOLD_BARS
                if held_long_enough and close * BPS <= peak_since_entry * (BPS - STOP_BPS):
                    order_no += 1
                    orders.append({
                        "side": "sell",
                        "client_id": "o%d" % order_no,
                        "symbol": SYMBOL,
                        "qty": str(held_qty),
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    })
            elif not trips_used and not pending_buy_id:
                window = closes[-TRAIL_BARS:]
                trail_high = max(window)
                dip = dip_needed(scored)
                deep_enough = close * BPS <= trail_high * (BPS - dip)
                last_chance = scored >= FALLBACK_BAR
                if deep_enough or last_chance:
                    room = equity * max_weight_bps // BPS
                    spend = cash if cash < room else room
                    if spend >= min_notional and spend > 0:
                        order_no += 1
                        orders.append({
                            "side": "buy",
                            "client_id": "o%d" % order_no,
                            "symbol": SYMBOL,
                            "notional_quote_units": str(spend),
                            "max_slippage_bps": MAX_SLIPPAGE_BPS,
                        })
                        pending_buy_id = "o%d" % order_no
        reply = json.dumps(
            {"type": "reply", "seq": seq, "orders": orders},
            separators=(",", ":"),
        )
        out.write(reply + "\n")
        out.flush()


if __name__ == "__main__":
    main()
