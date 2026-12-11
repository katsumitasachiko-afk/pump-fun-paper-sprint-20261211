"""Arus Bertahan: observe flow, then pay only for a defined causal entry.

The vendored SDK handles hello, batch, reply and done. Raw events build signals;
account marks determine liquidation and order size. All monetary maths is integer.
"""

import os
import sys
from collections import Counter, deque
from dataclasses import dataclass, field, replace
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot as wire

SOL = 1_000_000_000
BPS = 10_000
SOL_MINT = "11111111111111111111111111111111"
# Least-loss research candidate after the fixed matrix; internal targets failed.
FINAL_PROFILE = "G"


@dataclass(frozen=True)
class Profile:
    age_min: int
    age_max: int
    reserve_min: int
    buyers: int
    recent_buyers: int
    positive_wallets: int
    share: int
    acceleration: int
    net_min: int
    net_reserve: int
    top: int
    rise_min: int
    rise_max: int
    high_gap: int
    wait: int
    newcomers: int
    initial: int
    add: int
    mint_cap: int
    add_gain: int
    add_wait: int
    stop: int
    added_stop: int
    bank_gain: int
    bank_share: int
    trail: int
    hold: int
    buy_slip: int
    exposure: int
    campaigns: int
    width: int = 24
    pullback: bool = False
    entry_low: int = 9900
    entry_high: int = 10300
    stall: int = 48
    runner_hold: int = 600
    cover_width: int = 12
    cover_windows: int = 2
    cover_age: int = 48
    cover_buyers: int = 4
    cover_net: int = 120_000_000
    cover_ratio: int = 75
    cover_stop: int = 700
    cover_profit: int = 1200
    cover_hold: int = 100
    cover_wait: int = 4
    cover_direct: bool = False
    pace_seconds: int = 10800
    pace_slots: int = 27000
    recovery_width: int = 0
    recovery_hold: int = 4
    main_arm_slots: int = 20


PROFILES = {
    "A": Profile(120, 2400, 6*SOL, 8, 4, 6, 6500, 12500, 350_000_000,
                 200, 3000, 300, 1500, 400, 6, 3, 40_000_000, 40_000_000,
                 80_000_000, 1000, 12, 700, 900, 2000, 7000, 800, 240,
                 250, 400_000_000, 48),
    "B": Profile(72, 3600, 4*SOL, 6, 3, 4, 6000, 10000, 200_000_000,
                 150, 4000, 300, 1800, 500, 4, 2, 40_000_000, 80_000_000,
                 120_000_000, 800, 8, 800, 1000, 2400, 6000, 1000, 300,
                 300, 600_000_000, 80),
    "C": Profile(48, 4800, 3*SOL, 4, 2, 3, 5800, 7500, 150_000_000,
                 100, 4500, 200, 2000, 600, 4, 1, 30_000_000, 60_000_000,
                 90_000_000, 800, 8, 800, 1000, 2000, 7000, 1000, 240,
                 400, 600_000_000, 96),
}
# D reverses the continuation entry: wait for a 1--5% pullback and new demand.
PROFILES["D"] = replace(PROFILES["B"], pullback=True, rise_min=200, rise_max=1200,
                        entry_low=9500, entry_high=9900, stop=600)
# E tests whether two 24-slot observations arrive after the profitable burst.
PROFILES["E"] = replace(PROFILES["B"], width=12, age_min=36, wait=2,
                        hold=180, bank_gain=1800)
# F pays a filtered coverage ticket on the first complete 12-slot demand window.
PROFILES["F"] = replace(PROFILES["B"], cover_windows=1, cover_age=24,
                        cover_buyers=3, cover_net=80_000_000, cover_ratio=50,
                        cover_direct=True, pace_seconds=5400, pace_slots=13500)
# G leaves entry untouched and gives the position time to survive a deeper dip.
PROFILES["G"] = replace(PROFILES["B"], stop=1500, added_stop=1500, stall=0,
                        hold=600, runner_hold=900, bank_gain=3000)
# H tests whether G's main can fund the exact filtered breadth mechanism of F.
PROFILES["H"] = replace(PROFILES["G"], **{
    name: getattr(PROFILES["F"], name)
    for name in Profile.__dataclass_fields__
    if name.startswith("cover_") or name.startswith("pace_")
})
# I changes main entry only: a measured dip, two demand windows, then a held reclaim.
PROFILES["I"] = replace(PROFILES["H"], pullback=True, rise_min=200, rise_max=1200,
                        entry_low=9500, entry_high=10300, recovery_width=12,
                        recovery_hold=4, main_arm_slots=96)


def fee(amount, rate):
    return (amount * rate + BPS - 1) // BPS


def reserves(obj):
    return (int(obj["virtual_quote_reserves"]), int(obj["virtual_token_reserves"]),
            int(obj.get("real_quote_reserves", 0)), int(obj["real_token_reserves"]))


def price_between(now, anchor, low, high):
    return (now[0] * anchor[1] * BPS >= anchor[0] * now[1] * low
            and now[0] * anchor[1] * BPS <= anchor[0] * now[1] * high)


def liquidation(tokens, curve, rates, tx):
    vq, vt, rq, _ = curve
    if tokens <= 0 or vt <= 0 or vq <= 0 or rq <= 0:
        return 0
    gross = min(rq, tokens * vq // (vt + tokens))
    return max(0, gross - fee(gross, rates[0]) - fee(gross, rates[1]) - tx)


def hypothetical(spend, curve, rates, tx):
    """Fee-inclusive buy followed by liquidation on the impacted curve."""
    vq, vt, rq, rt = curve
    if min(vq, vt, rt) <= 0:
        return 0, 0
    net = spend * BPS // (BPS + sum(rates))
    fp, fc = fee(net, rates[0]), fee(net, rates[1])
    q = net - max(0, net + fp + fc - spend)
    tokens = max(0, (q - 1) * vt // (vq + q - 1)) if q > 1 else 0
    if tokens > rt:
        tokens = rt
        if vt <= tokens:
            return 0, 0
        q = tokens * vq // (vt - tokens) + 1
        fp, fc = fee(q, rates[0]), fee(q, rates[1])
    paid = q + fp + fc
    value = liquidation(tokens, (vq+q, vt-tokens, rq+q, rt-tokens), rates, tx)
    return paid, value


@dataclass
class Market:
    born: int
    creator: str
    raw: tuple
    complete: bool = False
    trades: deque = field(default_factory=deque)
    prices: deque = field(default_factory=deque)
    latest_two: deque = field(default_factory=lambda: deque(maxlen=2))
    last_slot: int = -1
    creator_sell: int = -1_000_000_000
    large_sell: int = -1_000_000_000
    protocol: int = 0
    creator_fee: int = 0

    def prune(self, slot):
        while self.trades and self.trades[0][0] <= slot - 64:
            self.trades.popleft()
        while len(self.prices) > 1 and self.prices[1][0] <= slot - 64:
            self.prices.popleft()
        while len(self.trades) > 4096:
            self.trades.popleft()
        while len(self.prices) > 4097:
            self.prices.popleft()

    def anchor(self, slot):
        for at, q, t in reversed(self.prices):
            if at <= slot:
                return q, t
        return None

    def high(self, start, end):
        points = [(q, t) for at, q, t in self.prices if start < at <= end and t > 0]
        anchor = self.anchor(start)
        if anchor is not None:
            points.append(anchor)
        return max(points, key=lambda p: Fraction(p[0], p[1])) if points else None

    def window(self, start, end):
        return [t for t in self.trades if start < t[0] <= end]


@dataclass
class Arm:
    kind: str
    slot: int
    price: tuple
    buyers: frozenset
    trough: tuple = ()
    trough_slot: int = -1
    pulled_back: bool = False
    reclaim_slot: int = -1
    price_violation: str = ""


@dataclass
class Campaign:
    kind: str
    baseline: frozenset
    cost: int = 0
    receipts: int = 0
    bought: int = 0
    first_fill: int = -1
    added: bool = False
    banked: bool = False
    closed: bool = False
    pending: str = ""
    intent: str = ""
    next_order: int = 0
    buy_attempts: int = 0
    add_attempts: int = 0
    sell_failures: int = 0
    sell_slip: int = 1500
    peak_value: int = 0
    peak_tokens: int = 1
    last_high: int = 0


class Strategy:
    def __init__(self, profile=FINAL_PROFILE):
        self.profile_name = profile
        self.p = PROFILES[profile]
        self.market, self.arms, self.cooldown = {}, {}, {}
        self.book, self.sent = {}, {}
        self.stats = Counter()
        self.qualified = set()
        self.started = False
        self.clock_time = False
        self.start_time = self.now_time = self.start_slot = 0
        self.peak_equity = 0
        self.halted = False
        self.new_campaigns = 0
        self.peak_exposure = self.peak_committed = 0
        self.turn_spend = self.turn_fees = 0

    def rates(self, state, market):
        f = state.hello["fees"]
        return (max(market.protocol, f["protocol_bps_fallback"]),
                max(market.creator_fee, f["creator_bps_fallback"]))

    def ingest(self, state, batch):
        times = [e["block_time"] for e in batch["events"] if e.get("block_time") is not None]
        if not self.started and batch["events"]:
            self.started = True
            self.start_slot = state.slot
            self.clock_time = bool(times)
            self.start_time = min(times) if times else 0
            self.now_time = self.start_time
        if self.clock_time and times:
            self.now_time = max(self.now_time, max(times))
        touched = set()
        for e in batch["events"]:
            mint, kind, slot = e["mint"], e["event"], e["slot"]
            if kind == "CreateEvent":
                if (mint not in self.market and e["quote_mint"] == SOL_MINT
                        and not e["is_mayhem_mode"] and not e["is_cashback_enabled"]):
                    m = Market(slot, e["creator"], reserves(e))
                    m.prices.append((slot, m.raw[0], m.raw[1]))
                    self.market[mint] = m
            m = self.market.get(mint)
            if m is None:
                continue
            if kind == "TradeEvent":
                m.raw = reserves(e)
                amount = int(e["quote_amount"])
                t = (slot, e["user"], e["is_buy"], amount)
                m.trades.append(t)
                m.latest_two.append(t)
                m.prices.append((slot, m.raw[0], m.raw[1]))
                m.last_slot = slot
                m.protocol = int(e["fee_basis_points"])
                m.creator_fee = int(e["creator_fee_basis_points"])
                if not e["is_buy"]:
                    if e["user"] == m.creator:
                        m.creator_sell = slot
                    if amount * BPS >= 800 * (m.raw[2] + amount):
                        m.large_sell = slot
                arm = self.arms.get(mint)
                if self.p.recovery_width and arm and arm.kind == "main":
                    self.observe_recovery(arm, m.raw, slot)
                m.prune(slot)
                touched.add(mint)
            elif kind == "CompleteEvent":
                m.complete = True
                self.arms.pop(mint, None)
        for mark in batch["marks"]:
            curve = state.curves[mark["mint"]]
            q, t, rq, rt = reserves(mark)
            curve.virtual_quote_reserves, curve.virtual_token_reserves = q, t
            curve.real_quote_reserves, curve.real_token_reserves = rq, rt
            curve.reserves_slot = mark["slot"]
        return touched

    def reconcile(self, state, batch):
        for f in batch["fills"]:
            mint = f["mint"]
            c = self.book.get(mint)
            if c is None:
                continue
            reason = self.sent.pop(f["client_id"], "harness")
            if c.pending == f["client_id"]:
                c.pending = ""
            tx, quote = int(f["tx_fee_lamports"]), int(f["quote_lamports"])
            self.stats["fill_" + f["status"]] += 1
            if f["side"] == "buy":
                c.cost += tx
                if f["status"] == "filled":
                    c.cost += quote
                    c.bought += quote
                    if c.first_fill < 0:
                        c.first_fill = f["slot"]
                    if reason == "add":
                        c.added = True
                        self.stats["add_filled"] += 1
                    c.peak_value, c.peak_tokens = 0, 1
                    c.last_high = f["slot"]
                    self.stats[c.kind + "_buy_filled"] += 1
                else:
                    c.next_order = state.slot + 24
                    self.cooldown[mint] = c.next_order
            else:
                c.receipts -= tx
                if f["status"] == "filled":
                    c.receipts += quote
                    c.sell_failures = 0
                    if reason == "bank":
                        c.banked = True
                        c.peak_value, c.peak_tokens = 0, 1
                        self.stats["bank_filled"] += 1
                    self.stats["exit_filled_" + reason] += 1
                    c.next_order = state.slot + 4
                else:
                    c.sell_failures += 1
                    c.next_order = state.slot + (16 if c.sell_failures >= 4 else 4)
                    if f["reason"] == "max_slippage":
                        c.sell_slip = min(5000, max(c.sell_slip, 3000) + 1000)
            if f["status"] == "rejected":
                self.stats["reject_" + str(f["reason"])] += 1
        for mint in sorted(self.book):
            c = self.book[mint]
            if c.bought and mint not in state.positions and not c.pending and not c.closed:
                c.closed = True
                self.arms.pop(mint, None)
                if c.bought >= 10_000_000:
                    self.qualified.add(mint)
                self.stats[c.kind + "_closed"] += 1

    def decision_curve(self, state, mint):
        c = state.curves[mint]
        return (c.virtual_quote_reserves, c.virtual_token_reserves,
                c.real_quote_reserves, c.real_token_reserves)

    def value(self, state, mint):
        pos = state.positions.get(mint)
        if pos is None:
            return 0
        return liquidation(pos.token_amount, self.decision_curve(state, mint),
                           self.rates(state, self.market[mint]), state.tx_fee_lamports())

    def due(self, slot):
        if self.clock_time:
            elapsed, horizon = self.now_time - self.start_time, self.p.pace_seconds
        else:
            elapsed, horizon = slot - self.start_slot, self.p.pace_slots
        return min(24, 4 + 20 * max(0, elapsed) // horizon)

    def veto(self, m, slot):
        return slot - m.creator_sell <= 60 or slot - m.large_sell <= 20

    def quality(self, m, slot, kind):
        self.quality_reason = "pass"

        def reject(reason):
            self.quality_reason = reason
            return None

        p, cover = self.p, kind == "coverage"
        lo, hi, reserve_min = ((p.cover_age, 3600, 2*SOL) if cover
                              else (p.age_min, p.age_max, p.reserve_min))
        if m.complete:
            return reject("complete")
        if not lo <= slot - m.born <= hi:
            return reject("age")
        if slot - m.last_slot > 4:
            return reject("freshness")
        if min(m.raw) <= 0 or not reserve_min <= m.raw[2] <= 60*SOL:
            return reject("liquidity")
        if slot - m.creator_sell <= 60:
            return reject("creator_veto")
        if slot - m.large_sell <= 20:
            return reject("large_sell_veto")
        if not m.latest_two or not m.latest_two[-1][2]:
            return reject("last_trade_sell")
        width = p.cover_width if cover else p.width
        windows = p.cover_windows if cover else 2
        a0, a1 = m.anchor(slot - windows*width), m.anchor(slot - width)
        if a0 is None or a1 is None:
            return reject("anchor")
        recent = m.window(slot - windows*width, slot)
        old = [t for t in recent if t[0] <= slot - width]
        new = [t for t in recent if t[0] > slot - width]
        parts = (old, new) if windows == 2 else (new,)
        buys = [sum(t[3] for t in w if t[2]) for w in parts]
        sells = [sum(t[3] for t in w if not t[2]) for w in parts]
        flow = [b-s for b, s in zip(buys, sells)]
        if min(flow) <= 0:
            return reject("window_net_nonpositive")
        if not cover and flow[1]*BPS < flow[0]*p.acceleration:
            return reject("acceleration")
        if cover:
            if sum(buys)*BPS < 6000*(sum(buys)+sum(sells)):
                return reject("buy_share")
        elif any(b*BPS < p.share*(b+s) for b, s in zip(buys, sells)):
            return reject("buy_share")
        net_min, net_ratio = (p.cover_net, p.cover_ratio) if cover else (p.net_min, p.net_reserve)
        total = sum(flow)
        if total < max(net_min, m.raw[2]*net_ratio//BPS):
            return reject("net_size")
        by_buyer, wallet_net = Counter(), Counter()
        all_buyers, new_buyers, slots = set(), set(), set()
        for at, user, buy, amount in recent:
            wallet_net[user] += amount if buy else -amount
            if buy:
                by_buyer[user] += amount
                if user != m.creator:
                    all_buyers.add(user)
                    if at > slot-width:
                        new_buyers.add(user)
                        slots.add(at)
        if len(all_buyers) < (p.cover_buyers if cover else p.buyers):
            return reject("buyer_count")
        if not cover and len(new_buyers) < p.recent_buyers:
            return reject("recent_buyer_count")
        if not cover and sum(wallet_net[u] > 0 for u in sorted(wallet_net) if u != m.creator) < p.positive_wallets:
            return reject("positive_wallets")
        buy_slots = {t[0] for t in recent if t[2] and t[1] != m.creator} if cover else slots
        if len(buy_slots) < 3:
            return reject("buy_slots")
        top = max(by_buyer.values(), default=0)
        if top*BPS > (4500 if cover else p.top)*sum(buys):
            return reject("concentration")
        anchor = a0 if cover else a1
        rlo, rhi = (0, 1800) if cover else (p.rise_min, p.rise_max)
        if not price_between(m.raw, anchor, BPS+rlo, BPS+rhi):
            return reject("rise_band")
        if not cover:
            high = m.high(slot-2*width, slot)
            if high is None or not price_between(m.raw, high, BPS-p.high_gap, BPS):
                return reject("high_distance")
        return {"new_buyers": frozenset(new_buyers), "all_buyers": frozenset(all_buyers),
                "flow": total, "rq": m.raw[2], "top": Fraction(top, sum(buys))}

    def confirmed(self, m, arm, slot):
        if len(m.latest_two) != 2:
            return 0
        a, b = m.latest_two
        if not (a[2] and b[2] and a[1] != b[1] and a[0] != b[0]):
            return 0
        since_start = arm.trough_slot if self.p.recovery_width and arm.kind == "main" else arm.slot
        since = m.window(since_start, slot)
        newcomers = {t[1] for t in since if t[2] and t[1] != m.creator and t[1] not in arm.buyers}
        pullback = self.p.pullback and (arm.kind == "main" or not self.p.cover_direct)
        proof_start = arm.trough_slot if pullback else arm.slot
        recovery = m.window(proof_start, slot)
        if sum(t[3] if t[2] else -t[3] for t in recovery) <= 0:
            return 0
        return len(newcomers)

    def observe_recovery(self, arm, curve, slot):
        """Observe every raw trade, including prices that reverse within one batch."""
        if min(curve) <= 0:
            arm.price_violation = "reserve"
            return
        if not price_between(curve, arm.price, self.p.entry_low, self.p.entry_high):
            arm.price_violation = "low" if not price_between(
                curve, arm.price, self.p.entry_low, 10**12) else "high"
        if not arm.trough or curve[0]*arm.trough[1] < arm.trough[0]*curve[1]:
            arm.trough, arm.trough_slot = curve[:2], slot
            arm.reclaim_slot = -1
            self.stats["main_recovery_new_trough"] += 1
        if not arm.pulled_back and price_between(curve, arm.price, self.p.entry_low, 9900):
            arm.pulled_back = True
            self.stats["main_pullback_seen"] += 1
        reclaimed = arm.pulled_back and price_between(curve, arm.price, 10100, self.p.entry_high)
        if reclaimed and arm.reclaim_slot < 0:
            arm.reclaim_slot = slot
            self.stats["main_reclaim_started"] += 1
        elif not reclaimed and arm.reclaim_slot >= 0:
            arm.reclaim_slot = -1
            self.stats["main_reclaim_reset"] += 1

    def sustained_recovery(self, m, arm, slot):
        width = self.p.recovery_width
        if not arm.pulled_back:
            self.stats["main_waiting_measured_pullback"] += 1
            return None
        if arm.price_violation:
            return None
        if slot-arm.trough_slot < 2*width:
            self.stats["main_waiting_two_recovery_windows"] += 1
            return None
        parts = (m.window(slot-2*width, slot-width), m.window(slot-width, slot))
        nets = [sum(t[3] if t[2] else -t[3] for t in part) for part in parts]
        if min(nets) <= 0:
            self.stats["main_waiting_recovery_window_flow"] += 1
            return None
        if (arm.reclaim_slot < 0 or slot-arm.reclaim_slot < self.p.recovery_hold
                or not price_between(m.raw, arm.price, 10100, self.p.entry_high)):
            self.stats["main_waiting_held_reclaim"] += 1
            return None
        recent = m.window(slot-2*width, slot)
        buyers, wallet_net = Counter(), Counter()
        for _, user, buy, quote in recent:
            wallet_net[user] += quote if buy else -quote
            if buy:
                buyers[user] += quote
        bought = sum(buyers.values())
        if (not bought or max(buyers.values())*BPS > self.p.top*bought
                or sum(wallet_net[u] > 0 for u in sorted(wallet_net) if u != m.creator) < 3):
            self.stats["main_waiting_recovery_dispersion"] += 1
            return None
        if sum(nets) < max(50_000_000, m.raw[2]*25//BPS):
            self.stats["main_waiting_recovery_net_size"] += 1
            return None
        self.stats["main_sustained_recovery_ready"] += 1
        return {"all_buyers": frozenset(u for u in buyers if u != m.creator),
                "new_buyers": frozenset(), "flow": sum(nets), "rq": m.raw[2],
                "top": Fraction(max(buyers.values()), bought)}

    def pullback_feature(self, m, arm, slot):
        """Rebound evidence replaces continuation's incompatible positive-since-arm test."""
        if (m.complete or self.veto(m, slot) or slot-m.last_slot > 4
                or not (2*SOL if arm.kind == "coverage" else self.p.reserve_min) <= m.raw[2] <= 60*SOL
                or min(m.raw) <= 0):
            return None
        if self.p.recovery_width and arm.kind == "main":
            return self.sustained_recovery(m, arm, slot)
        if not arm.trough or m.raw[0]*arm.trough[1] < arm.trough[0]*m.raw[1]:
            arm.trough, arm.trough_slot = m.raw[:2], slot
        if arm.trough_slot <= arm.slot or slot <= arm.trough_slot:
            return None
        recent = m.window(slot-24, slot)
        buyers, nets = Counter(), Counter()
        for _, user, buy, quote in recent:
            nets[user] += quote if buy else -quote
            if buy:
                buyers[user] += quote
        total_buy = sum(buyers.values())
        if (not total_buy or max(buyers.values())*BPS > (4500 if arm.kind == "coverage" else self.p.top)*total_buy
                or sum(nets[u] > 0 for u in sorted(nets) if u != m.creator) < 3):
            return None
        recovery = m.window(arm.trough_slot, slot)
        net = sum(t[3] if t[2] else -t[3] for t in recovery)
        if net < max(50_000_000, m.raw[2]*25//BPS):
            return None
        return {"all_buyers": frozenset(u for u in buyers if u != m.creator),
                "new_buyers": frozenset(), "flow": net, "rq": m.raw[2],
                "top": Fraction(max(buyers.values()), total_buy)}

    def committed(self, state):
        mints = set(state.positions)
        mints.update(p.order["mint"] for p in state.pending.values() if p.order["side"] == "buy")
        return sorted(mints)

    def exposure(self, state):
        return (sum(state.positions[m].cost_lamports for m in sorted(state.positions))
                + sum(int(p.order["quote_lamports"]) for p in state.pending.values() if p.order["side"] == "buy"))

    def coverage_behind(self, state):
        reserved = sum(1 for mint in self.committed(state) if mint not in self.qualified
                       and (self.book[mint].bought >= 10_000_000 or
                            (self.book[mint].pending and self.book[mint].bought == 0)))
        return len(self.qualified) + reserved < self.due(state.slot)

    def coverage_budget(self, state):
        pnl = 0
        for mint in sorted(self.book):
            c = self.book[mint]
            if c.kind == "coverage":
                v = c.receipts + self.value(state, mint) - c.cost
                pnl += v if c.closed or c.bought == 0 else min(0, v)
        return pnl > -30_000_000

    def buy(self, state, mint, kind, feature, add=False):
        p, m = self.p, self.market[mint]
        c = self.book.get(mint)
        if c and (c.pending or c.closed or state.slot < c.next_order):
            return None
        if c and ((add and c.add_attempts >= 2) or (not add and c.buy_attempts >= 2)):
            return None
        target = p.add if add else (12_000_000 if kind == "coverage" else p.initial)
        minimum = 12_000_000 if kind == "coverage" else 20_000_000
        curve, tx = self.decision_curve(state, mint), state.tx_fee_lamports()
        used = c.bought if c else 0
        cap = p.mint_cap if kind == "main" else 12_000_000
        spend = min(target, curve[2]*min(90, state.hello["caps"]["max_order_bps_of_real_reserve"])//BPS,
                    cap-used, p.exposure-self.exposure(state)-self.turn_spend,
                    state.free_cash_lamports()-self.turn_spend-self.turn_fees-9_200_000_000-20*tx-2*tx)
        if spend < minimum:
            self.stats["size_skip"] += 1
            return None
        paid, value = hypothetical(spend, curve, self.rates(state, m), tx)
        friction = 500 if kind == "coverage" else 400
        if paid < minimum or (paid+tx-value)*BPS > paid*friction:
            self.stats["friction_skip"] += 1
            return None
        if c is None:
            c = Campaign(kind, feature["all_buyers"])
            self.book[mint] = c
            self.new_campaigns += 1
        elif not add:
            c.baseline, c.kind = feature["all_buyers"], kind
        cid = state.client_id()
        c.pending = cid
        if add:
            c.add_attempts += 1
        else:
            c.buy_attempts += 1
        self.sent[cid] = "add" if add else kind + "_entry"
        self.stats["order_" + self.sent[cid]] += 1
        self.turn_spend += spend
        self.turn_fees += tx
        self.arms.pop(mint, None)
        return {"side": "buy", "client_id": cid, "mint": mint,
                "quote_lamports": spend, "max_slippage_bps": p.buy_slip}

    def sell(self, state, mint, reason, bank=False):
        c, pos = self.book[mint], state.positions[mint]
        if c.pending or state.slot < c.next_order:
            return None
        curve, tx = self.decision_curve(state, mint), state.tx_fee_lamports()
        tokens = pos.token_amount*self.p.bank_share//BPS if bank else pos.token_amount
        if bank and liquidation(tokens, curve, self.rates(state, self.market[mint]), tx) < 5*tx:
            bank, reason, tokens = False, "bank_dust", pos.token_amount
        vq, vt, rq, _ = curve
        limit = rq*9500//BPS
        if vt <= 0 or vq <= 0 or limit <= 0:
            return None
        if tokens*vq//(vt+tokens) > limit:
            denominator = vq-limit-1
            tokens = min(tokens, ((limit+1)*vt-1)//denominator) if denominator > 0 else tokens
        if tokens <= 0:
            return None
        if not bank:
            c.intent = c.intent or reason
        emergency = reason in ("account", "veto", "stop") or bool(c.sell_failures)
        slip = max(c.sell_slip, 3000 if emergency else 1500)
        cid = state.client_id()
        c.pending = cid
        self.sent[cid] = "bank" if bank else c.intent
        self.stats["order_" + self.sent[cid]] += 1
        self.turn_fees += tx
        return {"side": "sell", "client_id": cid, "mint": mint,
                "token_amount": tokens, "max_slippage_bps": min(5000, slip)}

    def exits(self, state, mint):
        c, m, pos = self.book[mint], self.market[mint], state.positions[mint]
        if m.complete:
            return None
        value = self.value(state, mint)
        gain = c.receipts + value - c.cost
        age = state.slot - c.first_fill
        f12 = sum(t[3] if t[2] else -t[3] for t in m.window(state.slot-12, state.slot))
        if value*c.peak_tokens > c.peak_value*pos.token_amount:
            c.peak_value, c.peak_tokens = value, pos.token_amount
            c.last_high = state.slot
        stop = self.p.cover_stop if c.kind == "coverage" else (self.p.added_stop if c.added else self.p.stop)
        reason = c.intent
        if self.halted:
            reason = "account"
        elif self.veto(m, state.slot):
            reason = "veto"
        elif gain*BPS <= -stop*c.cost:
            reason = "stop"
        elif state.slot-m.last_slot >= 32:
            reason = "stale"
        elif c.kind == "coverage":
            if gain*BPS >= self.p.cover_profit*c.cost:
                reason = "coverage_profit"
            elif age >= self.p.cover_hold:
                reason = "coverage_time"
        elif self.p.stall and not c.added and not c.banked and age >= self.p.stall and gain <= 0:
            reason = "stall"
        elif c.added and state.slot-c.last_high >= 40 and f12 <= 0:
            reason = "fade"
        elif c.banked and value*c.peak_tokens*BPS <= c.peak_value*pos.token_amount*(BPS-self.p.trail):
            reason = "trail"
        elif age >= (self.p.runner_hold if c.banked and f12 > 0 else self.p.hold):
            reason = "time"
        if reason:
            c.intent = reason
            return self.sell(state, mint, reason)
        if c.kind == "main" and not c.banked and gain*BPS >= self.p.bank_gain*c.cost:
            return self.sell(state, mint, "bank", bank=True)
        return None

    def add_ready(self, state, mint):
        c, m = self.book[mint], self.market[mint]
        if (c.kind != "main" or c.added or c.banked or c.intent or c.pending
                or state.slot-c.first_fill < self.p.add_wait):
            return None
        self.stats["add_evaluated"] += 1
        if (c.receipts+self.value(state, mint)-c.cost)*BPS < c.cost*self.p.add_gain:
            self.stats["add_block_gain"] += 1
            return None
        feature = self.quality(m, state.slot, "main")
        if feature is None:
            self.stats["add_block_quality_" + self.quality_reason] += 1
            return None
        flow = m.window(max(c.first_fill, state.slot-12), state.slot)
        nets = Counter()
        for _, user, buy, quote in flow:
            nets[user] += quote if buy else -quote
        proof = sum(nets[u] > 0 for u in sorted(nets) if u != m.creator and u not in c.baseline)
        if proof < 3 or sum(nets.values()) < max(100_000_000, m.raw[2]*50//BPS):
            self.stats["add_block_proof"] += 1
            return None
        high = m.high(state.slot-28, state.slot-4)
        if high is None or not price_between(m.raw, high, 9900, 10500):
            self.stats["add_block_high"] += 1
            return None
        return feature

    def on_batch(self, state, batch):
        self.turn_spend = self.turn_fees = 0
        touched = self.ingest(state, batch)
        self.reconcile(state, batch)
        equity = state.cash + sum(self.value(state, mint) for mint in sorted(state.positions))
        self.peak_equity = max(self.peak_equity, int(state.hello["capital"]["lamports"]), equity)
        dd = self.peak_equity - equity
        self.halted |= dd*BPS >= self.peak_equity*800 or equity <= 9_750_000_000
        paused = self.halted or dd*BPS >= self.peak_equity*500
        self.peak_exposure = max(self.peak_exposure, self.exposure(state))
        committed = self.committed(state)
        self.peak_committed = max(self.peak_committed, len(committed))
        orders = []
        order_cap = min(16, state.hello["caps"]["max_orders_per_batch"])
        for mint in sorted(state.positions):
            if len(orders) < order_cap:
                order = self.exits(state, mint)
                if order:
                    orders.append(order)
        for mint in sorted(list(self.arms)):
            arm = self.arms[mint]
            lifetime = self.p.main_arm_slots if arm.kind == "main" else 20
            if state.slot-arm.slot > lifetime:
                self.stats[self.arms[mint].kind + "_expiry"] += 1
                self.arms.pop(mint)
                self.cooldown[mint] = state.slot + 24
        if paused or len(orders) >= order_cap:
            return orders
        candidates = []
        for mint in sorted(touched):
            m, c = self.market[mint], self.book.get(mint)
            if c and (c.bought or c.closed or c.pending or c.buy_attempts >= 2):
                continue
            if state.slot < self.cooldown.get(mint, 0):
                continue
            main = self.quality(m, state.slot, "main")
            cover = self.quality(m, state.slot, "coverage") if main is None else None
            arm = self.arms.get(mint)
            if arm and arm.kind == "coverage" and main is not None:
                self.stats["coverage_promoted"] += 1
                self.arms.pop(mint)
                arm = None
            if arm:
                feature = self.quality(m, state.slot, arm.kind)
                failure = self.quality_reason
                pullback = self.p.pullback and (arm.kind == "main" or not self.p.cover_direct)
                if pullback:
                    feature = self.pullback_feature(m, arm, state.slot)
                    hard = m.complete or self.veto(m, state.slot) or min(m.raw) <= 0
                    outside = not price_between(m.raw, arm.price, self.p.entry_low, 10300)
                    if self.p.recovery_width:
                        hard |= not self.p.reserve_min <= m.raw[2] <= 60*SOL
                        outside |= bool(arm.price_violation)
                    invalid = hard or outside
                else:
                    invalid = feature is None or not price_between(m.raw, arm.price, 9900, 10300)
                if invalid:
                    self.stats[arm.kind + "_invalid"] += 1
                    self.stats[arm.kind + "_invalid_quality_" + failure] += 1
                    low = self.p.entry_low if pullback else 9900
                    if not price_between(m.raw, arm.price, low, 10**12):
                        self.stats[arm.kind + "_invalid_price_low"] += 1
                    elif not price_between(m.raw, arm.price, 0, 10300):
                        self.stats[arm.kind + "_invalid_price_high"] += 1
                    self.arms.pop(mint)
                    self.cooldown[mint] = state.slot+24
                    continue
                if pullback and (feature is None or not price_between(
                        m.raw, arm.price, self.p.entry_low, self.p.entry_high)):
                    self.stats[arm.kind + "_waiting_pullback_recovery"] += 1
                    continue
                wait = self.p.cover_wait if arm.kind == "coverage" else self.p.wait
                new_count = self.confirmed(m, arm, state.slot)
                need = 1 if arm.kind == "coverage" else self.p.newcomers
                if state.slot-arm.slot >= wait and new_count >= need:
                    self.stats[arm.kind + "_confirmed"] += 1
                    candidates.append((mint, arm, feature, new_count))
                else:
                    if state.slot-arm.slot < wait:
                        self.stats[arm.kind + "_waiting_slots"] += 1
                    if new_count < need:
                        self.stats[arm.kind + "_waiting_buyers_or_last_two"] += 1
            elif main is not None or cover is not None:
                kind, f = ("main", main) if main is not None else ("coverage", cover)
                if kind == "coverage" and not self.coverage_behind(state):
                    self.stats["coverage_arm_pacing_blocked"] += 1
                    continue
                self.arms[mint] = Arm(kind, state.slot, m.raw[:2], f["new_buyers"])
                self.stats[kind + "_arm"] += 1
                if kind == "coverage" and self.p.cover_direct:
                    # The full causal window already contains three buy slots,
                    # dispersed buyers and positive flow; this hypothesis omits
                    # the second arm wait while preserving every risk filter.
                    self.stats["coverage_confirmed"] += 1
                    candidates.append((mint, self.arms[mint], f, len(f["new_buyers"])))
        behind = self.coverage_behind(state)
        candidates.sort(key=lambda x: (0 if behind and x[1].kind == "coverage" else 1,
                                      -x[3], -Fraction(x[2]["flow"], x[2]["rq"]),
                                      x[2]["top"], x[1].slot, x[0]))
        main_count = sum(self.book[m].kind == "main" for m in committed)
        cover_count = len(committed)-main_count
        cap = min(4, state.hello["caps"]["max_open_positions"])
        for mint, arm, feature, _ in candidates:
            if len(committed) >= cap or self.new_campaigns >= self.p.campaigns:
                self.stats["entry_capacity_blocked"] += 1
                break
            if arm.kind == "coverage":
                if not behind:
                    self.stats["coverage_entry_pacing_blocked"] += 1
                    continue
                if cover_count:
                    self.stats["coverage_entry_slot_blocked"] += 1
                    continue
                if not self.coverage_budget(state):
                    self.stats["coverage_entry_budget_blocked"] += 1
                    continue
            main_limit = min(3, cap-1) if behind else (3 if len(self.qualified) < 24 else 4)
            if arm.kind == "main" and main_count >= main_limit:
                continue
            order = self.buy(state, mint, arm.kind, feature)
            if order:
                orders.append(order)
                return orders
        for mint in sorted(state.positions):
            if len(orders) >= order_cap:
                break
            feature = self.add_ready(state, mint)
            if feature is not None:
                order = self.buy(state, mint, "main", feature, add=True)
                if order:
                    orders.append(order)
        return orders


def main():
    bot = Strategy()
    wire.run(bot.on_batch)


if __name__ == "__main__":
    main()
