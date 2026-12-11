# Ronde 2 — targets not met

Best round-two research profile: H. Least loss across G/H/I: G. No FINAL profile was selected. Entry is not ready to submit; GitHub finalization was not run.

All PnL is net lamports after official fees and Force_Last closes. Full dev is 24 hours; each six-hour slice resets capital/state/universe and includes only its own CreateEvents.

| Profile | Full PnL | Counted full | Counted slices 1/2/3/4 | Slice PnL 1/2/3/4 |
|---|---:|---:|---|---|
| H | -54,935,145 | 32 | 24/24/24/27 | -16,423,817 / -16,011,842 / -17,071,685 / -23,198,346 |
| I | -58,253,883 | 27 | 24/24/25/24 | -16,594,587 / -16,086,940 / -51,742,524 / -11,697,460 |

Both profiles passed breadth including the 24-mint buffer on every slice. Both full-dev PnLs were negative and each had 0/4 profitable slices. H is less negative than I, but both underperform old G: -10,248,848 lamports, 29 counted full, slices 12/6/9/10. G remains a research candidate and fails the same internal targets.

Target: full PnL at least +100,000,000 and all four slice counts at least 20; buffer 24 preferred. Supporting criteria: at least three profitable slices, drawdown at most 10% preferred and 50% required.

## Main and coverage attribution

| Profile/path | PnL | Counted | Curve fees | Network fees |
|---|---:|---:|---:|---:|
| H/main | -38,511,328 | 8 | 11,539,663 | 1,995,000 |
| H/coverage | -16,423,817 | 24 | 7,059,726 | 5,250,000 |
| I/main | -41,659,296 | 3 | 6,484,404 | 840,000 |
| I/coverage | -16,594,587 | 24 | 7,057,565 | 5,250,000 |

H main won 1/8 campaigns and filled 2 adds/1 bank; I main won 1/3 and filled 2 adds/0 banks. H main includes G's six main mints plus two others; the shared six returned -16,093,221 in H versus +96,922 in G, and the additional two lost 22,418,107. One shared mint's first fill slot changed. Combining rules changes order history and fills, so the isolated main PnL is not additive. H coverage still lost exactly 16,423,817 as F coverage did. I's main lost 41,659,296 despite the longer proof; its veto-close campaign alone lost 33,925,097.

H copies all main parameters from G and all coverage/pacing parameters from F. I keeps F coverage and G holding/sizing, with a price dip to 95–99% of the arm price, followed by two positive 12-slot windows after the latest trough and recovery to 101–103% of arm held for four slots. Main arm expiry is 96 slots; ordinary transient sells may wait, hard veto/reserve/price violations cancel. Raw intrabatch prices reset reclaim evidence. Both hypotheses were declared before results and not tuned afterward.

## Determinism and sensitivity

Two full H replays through the instrumented profile-selecting bridge are byte-identical: True; both equal the matrix's canonical action bytes: True. A separate full hashseed1 replay also matched bytes. The default G entrypoint was replayed directly and remained byte-identical to round1 G; G remains the default because its loss is smaller.

Canonical H action SHA-256: `f1c19d2e8ee5b543f6eb4fd066d610bfb1a8835f0f96dea5b14e2bc09403f934`.

| Failure condition | PnL | Counted | Fee2x same-log PnL |
|---|---:|---:|---:|
| revised3-H-key11 | -54,566,379 | 32 | -79,611,773 |
| revised3-H-key22 | -53,211,319 | 31 | -77,302,222 |
| revised3-H-key33 | -57,142,544 | 32 | -80,040,749 |
| revised3-H-key44 | -54,268,156 | 32 | -79,105,728 |
| revised3-H-no-failure | -54,268,156 | 32 | -79,105,728 |

Five-condition mean (integer floor): -54,691,311; worst: -57,142,544. Public baseline fee2x: -79,971,432.

The official scorer's fee 2x replay preserves buys and rescales sells by original position share. It does not rerun the strategy adaptively at doubled fees. Public failure keys are supplied to the engine only.

Bootstrap 90% interval: -91006451 to -24558584. Accounting without best 1/2/3 mints: -57913565 / -60565833 / -62125520; this is accounting subtraction, not an excluded-mint replay.

## Validation and handoff

All ten matrix wire checks passed and cash flow reconciled. Maximum matrix drawdown: 0.6587381%. State checks: 15 original + 8 round1 + 16 round2 passed. Kit 38/38 and extracted source 244/244 hashes matched; SDK remained byte-identical. All 83 historical evidence files and all protected files retained their recorded SHA256.

Source SHA-256 at matrix freeze: `0cfe9ad5ac178bde3b2fbff3c29ae006fd8eddc9ef046b6c3ebb4ef2b2e01940`. Current source SHA-256: `0cfe9ad5ac178bde3b2fbff3c29ae006fd8eddc9ef046b6c3ebb4ef2b2e01940`. main.py was edited in separate assistant messages using the available apply_patch editing tool; Write/Edit-named tools are not exposed by this harness. Transcript gate acceptance has not been checked because bundling/submission is reserved to the coordinator.

- Native Python3.12.3 / Node24.22.1; pinned Python3.13 container untested
- Docker unavailable; grade-local --stress 20 not run; no official grade claimed
- Seed uses published bundleSha256 fallback; server seedKey is undisclosed
- Same four familiar dev slices are diagnostics, not independent held-out markets
- Fee2x is official same-action-log scoring with sell-share resizing, not an adaptive rerun

Next hypothesis, untested: Disable main adds in H while keeping initial size, all entry/holding/exit rules and F coverage fixed. H's two closing fade campaigns lost 20,046,969 lamports despite G holding rules; test whether avoiding pyramiding reduces reversal losses enough to fund breadth. This has not been replayed and does not establish positive expectancy.

All detailed per-mint PnL, arm/expiry/entry/exit/recovery counters, add/bank fills, rejects, failures and parameter provenance are in revised3-H-*.json / revised3-I-*.json and revised3-summary.json. Canonical action logs and console/telemetry files remain durable in work/evaluation-artifacts. Ronde1 FINAL_REPORT.md/json and revised2-summary.json are preserved.

Repository URL: not published. Commit SHA: none. No bundle or submission was performed. The coordinator decides any further experiments or submission.
