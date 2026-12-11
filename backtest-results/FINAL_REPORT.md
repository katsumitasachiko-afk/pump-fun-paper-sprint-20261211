# Resume result — internal targets failed

No FINAL profile was selected. G is retained as the least-loss research candidate; entry is not ready to submit.

All PnL values below are net lamports after the official engine's fees and forced closes.

| Profile | Full PnL | Full counted | Slice counted 1/2/3/4 | Slice PnL 1/2/3/4 |
|---|---:|---:|---|---|
| D | -15,873,169 | 9 | 2/4/2/1 | -1,583,233 / -1,770,778 / -11,346,461 / -943,827 |
| E | -54,080,399 | 31 | 13/7/9/10 | -8,123,266 / -3,820,679 / -28,357,529 / -9,808,826 |
| F | -41,621,641 | 32 | 24/24/24/27 | -16,423,817 / -16,011,842 / -17,071,685 / -26,236,532 |
| G | -10,248,848 | 29 | 12/6/9/10 | -3,372,129 / -3,990,552 / -3,734,135 / -7,070,117 |

F met the breadth target with filtered coverage and its original loss budget; all sixteen slices were negative. G full main earned 96,922 while coverage lost 10,345,770. No profile reached positive full PnL, much less 100,000,000.

D tested the opposite direction explicitly: buy a 1–5% pullback after an armed rise and fresh recovery demand. It reduced trading to nine mints and still lost 15,873,169. E shortened main windows and lost 54,080,399. G's wider stop and longer hold improved full PnL, but did not fix six-hour opportunity count.

The baseline diagnosis found 24/29 losing mints, all six main trips losing, and 14 stop exits costing 24,083,020. Its three worst losses explain 37.05% of gross losses; removing them still leaves a loss. On the four reset slices there were zero pacing, loss-budget or occupied-coverage-slot blocks on qualifying coverage observations.

## Determinism and execution

Two full direct entrypoint runs are byte-identical: True; both equal the instrumented G log: True.

Canonical action SHA-256: `b190fbdaf0761a869d726e7740499205c64cb940b3578300c1e3442aa7babf83`.

Stage-best repeats after D/E/F also matched bytes; G repeat was retried after a report-only evaluator syntax error before execution. Full logs and failure evidence remain in the work artifacts.

State checks: 15 original + 8 resume checks passed. All twenty matrix wire runs passed, accounting matched, and all drawdowns were below 1%. Official SDK byte-identical; kit 38/38 verified.

## Fee and failure sensitivity for G

| Fail condition | PnL lamports | Counted | Fee 2× same-log PnL |
|---|---:|---:|---:|
| revised2-selected-key11 | -9,946,342 | 29 | -30,984,527 |
| revised2-selected-key22 | -10,421,114 | 28 | -30,352,024 |
| revised2-selected-key33 | -13,087,481 | 29 | -32,072,117 |
| revised2-selected-key44 | -9,568,726 | 29 | -30,508,643 |
| revised2-selected-no-failure | -9,568,726 | 29 | -30,508,643 |

Five-condition mean -10,518,478; worst -13,087,481 lamports. Public baseline fee 2×: -31,494,751.

The cost sensitivity uses the official scorer to replay the same actions and resize sells by their original position share; it is not an adaptive strategy rerun at double fees.

Bootstrap 90% interval: -29706144 to 11049738 lamports. Accounting without the best one/two/three mints: -19868206 / -22966997 / -25125878. This is an accounting subtraction, not an excluded-mint replay.

## Evidence limits and handoff

Native Python 3.12.3 / Node 24.22.1 with this competition's unmodified verified ReplayEngine and scorer. Docker is absent, so pinned Python 3.13 grading and grade-local --stress 20 were not run. No official grade is claimed. Seed uses the published bundle SHA fallback because the server seedKey is undisclosed. The four familiar slices are diagnostics, not independent held-out markets.

No GitHub publication, commit, bundle or submission was performed. Repository URL and commit SHA: not applicable. The user made publication conditional on both targets, and neither the full positive-PnL target nor the supporting profitable-slice target passed.

Next hypothesis, untested: Longer pullback recovery proof plus G holding rules; test ability of main to fund filtered F breadth on every reset window, without assuming their combination is profitable.

Source SHA-256: `fb8fd8f6c45a42f60c876c406604bc850c46af4c4ff5776fdc811344efd9fdbb`. All A/B/C results and all twenty D/E/F/G matrix results are preserved. Parameter definitions remain in main.py; BUILD_LOG.md records the diagnosis, process collision, fixed experiments and decision.
