# Strategy — "Arus Bertahan", profile G (final)

Competition: `u-azazex-pump-fun-paper-sprint-free-entry-six-5e97103c`
("Pump.fun Paper Sprint: Free Entry, Six Hours, Top 10 Paid").
Entrypoint: `main.py` (Python 3.13, standard library only, no network, no
wall clock, no randomness — fully deterministic, byte-identical action logs
across repeated runs). The bot speaks the official `pumpfun-replay/v2`
lockstep wire (`hello → (batch → reply)* → done`) through stdin/stdout.

## Idea

Enter only after dispersed buyers sustain net inflow across **two
consecutive 24-slot windows**, then confirm with fresh buyers before any
capital moves. A candidate that only bursts for one slot, or whose flow is
dominated by one wallet, is filtered out before paying a round trip. After a
real position proves profitable and new buyers keep arriving, one limited
add is allowed; part of the profit is banked, the rest trails. All rules
are causal (relative windows, flow/reserve ratios, integer cost model) —
no mint/signature/date allowlists, no hindsight.

## Final profile: G

G keeps profile B's entry untouched and gives the position time to survive
a deeper dip (wide stop, no stall exit, longer hold, later bank).

**Arm (main).** Coin age 72–3,600 slots, last trade ≤ 4 slots, real quote
reserve 4–60 SOL, not complete. Both 24-slot windows must have positive
net flow with F1 ≥ F0, buy share ≥ 60% each, combined net ≥ max(0.20 SOL,
1.5% of real quote reserve). At least 6 non-creator buyers over 48 slots
(≥ 3 in the new window, ≥ 4 net-positive wallets), buys on ≥ 3 distinct
slots, top buyer share ≤ 40%. No creator-sell (60 slots) or large-sell
(≥ 8% of real quote reserve in 20 slots) veto. Rise over 24 slots
+3%…+18%, price at most 5% below the 48-slot high. Last trade must be a buy.

**Confirmation.** After arming, wait ≥ 4 slots (max 20): the coin must
trade, the two latest trades must be buys by different wallets on
different slots, at least 2 new non-creator buyers must appear after the
arm with positive net flow since the arm, and price must sit at 99–103%
of the arm price. Otherwise the arm lapses (24-slot re-arm cooldown).

**Sizing.** Initial buy target 0.04 SOL (minimum 0.02 SOL), capped at 90%
of the 100 bps real-reserve order cap and by aggregate exposure. One add
only: clip ≤ 0.08 SOL, campaign total ≤ 0.12 SOL, allowed ≥ 8 slots after
the first fill at net economic gain ≥ +8% with ≥ 3 new-buyer proof and
price at 99–105% of the trailing 24-slot reference high. Estimated flat
friction must be ≤ 4% of spend (coverage ≤ 5%); max buy slippage 300 bps.

**Exits (G).** Full exit at −15% net gain (before and after add); no stall
exit; stale exit after 32 slots without a trade; fade exit after 40 slots
without a new high and non-positive 12-slot flow; bank 60% of tokens once
at +30% (skipped if proceeds do not cover 5× tx fee — full exit instead);
after banking, trail liquidation value per token −10% from the phase peak.
Time exit at 600 slots; a banked runner may extend to 900 slots while
12-slot flow stays positive. Normal sell slippage 1,500 bps; emergency
stop/risk sells 3,000 bps with +1,000 bps retries up to 5,000 bps. Failed
sells retry with a fresh id after ≥ 4 slots (16-slot backoff after four
consecutive failures); exit intent is never dropped.

**Coverage (breadth).** 0.012 SOL tickets, no add/bank/re-entry, max 1 held
or pending. Two consecutive 12-slot windows net positive, combined net ≥
max(0.12 SOL, 0.75% of real quote reserve), ≥ 4 non-creator buyers, ≥ 3 buy
slots, top share ≤ 45%, buy share ≥ 60%, rise 0–18%. Same 4–20 slot
confirmation (≥ 1 new buyer, price 99–103% of arm). Full exit at +12% /
−7% / 100 slots, or stale/veto/account-risk first. Pacing from input block
time (or slots as fallback) targets min(24, 4 + floor(20 × elapsed /
10,800 s)) completed qualifying mints. Coverage opens only while
completed + reserved qualifying mints are below the pacing due; it pauses
if realized + min(0, unrealized) coverage PnL ≤ −0.030 SOL.

**Portfolio guards.** Max 3 main + 1 coverage (≤ 4 committed, incl.
pending). Remaining cost + pending buys ≤ 0.60 SOL; cash after all
commitments ≥ 9.20 SOL + 20 tx fees. Pause entries/adds at 5% liquidation
drawdown; at ≥ 8% drawdown or equity ≤ 9.75 SOL, permanently halt buys and
request flatten. Max 80 new campaigns. No re-entry on a mint after one
successful buy (main or coverage).

## Profiles tested (all in `main.py`, one code base)

A selective, B balanced (research recommendation), C broader, D pullback
entry, E short windows, F loose coverage, G wide stop + long hold
(**final**), H = G main + F coverage, I = long pullback recovery + G
holding + F coverage. Parameters are fixed before seeing outcomes; no
per-mint or per-slice tuning.

## Evaluation (official kit engine + scorer, native Python 3.12.3 / Node 24)

Full dev 24 h + four reset 6 h slices (fresh capital/state/universe, only
CreateEvents inside each slice). Full results: `backtest-results/`.

| Profile | Full PnL (lamports) | Full counted | Slice counted 1/2/3/4 | Slice PnL |
|---|---:|---:|---|---|
| A | -20,922,048 | 24 | — | all negative |
| B | -27,882,508 | 29 | 12/6/9/10 | all negative |
| C | -49,457,743 | 39 | — | all negative |
| D | -15,873,169 | 9 | 2/4/2/1 | all negative |
| E | -54,080,399 | 31 | 13/7/9/10 | all negative |
| F | -41,621,641 | 32 | 24/24/24/27 | all negative |
| **G** | **-10,248,848** | **29** | **12/6/9/10** | **all negative** |
| H | -54,935,145 | 32 | 24/24/24/27 | all negative |
| I | -58,253,883 | 27 | 24/24/25/24 | all negative |

**Honest status: the internal targets were NOT met.** Target was full-dev
PnL ≥ +0.10 SOL and ≥ 20 counted mints on every 6 h slice. G is the
least-loss candidate: its main path earned +96,922 lamports (one add, one
bank filled — the first positive main of any profile), while its coverage
path lost −10,345,770. F/H/I prove breadth is achievable through filtered
coverage (24+ mints per slice), but coverage expectancy on this dev tape is
negative (~−0.68M lamports per counted mint), so no tested combination
turns the total positive. G's bootstrap 90% interval is −29.7M to +11.0M
lamports; fail-key sensitivity mean −10.5M, worst −13.1M; fee 2× same-log
−31.5M. Drawdown everywhere < 1%.

G was submitted as the best available entry: free entry, deterministic
(byte-identical canonical action log, SHA
`b190fbdaf0761a869d726e7740499205c64cb940b3578300c1e3442aa7babf83`),
compliant on full dev (29 counted mints), and replaceable under
Force_Last if a better variant is found before the close. The final
6 h window is unseen data; dev results are a diagnostic, not a forecast.

## Limits of evidence

Docker is unavailable in the build VM, so pinned Python 3.13 grading and
`grade-local --stress 20` were not run; no official grade is claimed. The
seed uses the published bundle-SHA fallback (server seedKey undisclosed).
The four familiar dev slices are diagnostics, not independent held-out
markets. Fee 2× is official same-action-log scoring, not an adaptive
rerun at doubled fees.
