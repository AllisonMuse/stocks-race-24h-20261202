"""Stocks race bot: equal-weight dollar-cost averaging (DCA) across NVDAX, QQQX, SPYX, TSLAX.

Strategy (why this shape): the dev window is almost flat (every symbol +0.15% to
+1.33% over 24h) and a full-size round trip costs ~40 bps in fees, slippage and
impact, so every frequent-trading baseline loses money on it (momentum -$36.40,
ema-cross -$64.77, rsi-bollinger -$31.87, adx-momentum -$54.51) while plain
buy-and-hold makes +$1.96. Fees are proportional to size, not to trade count,
so splitting the same $1,000 of buying into 24 small buys costs no more than
buy-and-hold's 4 buys -- and the race's guardrail needs at least 20 filled
orders on the race window, which a single buy-and-hold would miss (4 trades).

So: buy $41.50 of each of the four symbols in 6 rounds, one round every 72
bars (24 buys, $996 deployed, $4 cash buffer). No sells, no chasing: the
positions ride to the end and the harness flattens them. Deterministic integer
math only; no clock, no randomness, no network.

Protocol: agent-fun/bars-replay/v1, newline-delimited JSON on stdin/stdout.
"""

import json
import sys

PROTOCOL = "agent-fun/bars-replay/v1"

# $41.50 per buy, in micro-USDC (quote units, 6 decimals).
BUY_USDC = 41500000
# 6 rounds, one every 72 bars.
ROUNDS = 6
ROUND_EVERY = 72
# Max slippage allowed from the latest close, in bps.
MAX_SLIPPAGE_BPS = 100


def main():
    symbols = []          # symbol names, in hello order
    closes = {}           # symbol -> list of int closes
    warmup_bars = 0
    cash = 0
    seq = -1
    next_client = 1
    first_tradable = None  # seq of the first batch we may trade on

    out = sys.stdout
    for raw in sys.stdin.buffer:
        line = raw.strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello":
            if msg.get("protocol") != PROTOCOL:
                raise SystemExit("unexpected protocol")
            symbols = [s["symbol"] for s in msg["symbols"]]
            for s in symbols:
                closes[s] = []
            warmup_bars = int(msg.get("warmup_bars") or 0)
            cash = int(msg["capital"]["quote_units"])
            first_tradable = warmup_bars
            continue
        if kind == "done":
            return 0
        if kind != "batch":
            raise SystemExit("unknown message type: %r" % (kind,))
        seq = int(msg["seq"])
        account = msg.get("account") or {}
        cash = int(account.get("cash_quote_units", cash))
        for bar in msg.get("bars") or []:
            sym = bar.get("symbol")
            if sym in closes:
                closes[sym].append(int(bar["c"]))

        orders = []
        if first_tradable is not None and seq >= first_tradable:
            round_idx = (seq - first_tradable) // ROUND_EVERY
            on_round_bar = (seq - first_tradable) % ROUND_EVERY == 0
            if on_round_bar and round_idx < ROUNDS:
                for sym in symbols:
                    if not closes[sym]:
                        continue
                    # Clamp the buy to the cash actually left: every fill
                    # pays fees, so the last round may otherwise be skipped
                    # even though a smaller buy would still fit.
                    size = BUY_USDC if cash >= BUY_USDC else cash
                    if size <= 0:
                        continue
                    orders.append({
                        "side": "buy",
                        "client_id": "o%d" % next_client,
                        "symbol": sym,
                        "notional_quote_units": str(size),
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    })
                    next_client += 1
                    cash -= size
        reply = {"type": "reply", "seq": seq, "orders": orders}
        out.write(json.dumps(reply, separators=(",", ":")) + "\n")
        out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
