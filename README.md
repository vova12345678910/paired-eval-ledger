# Paired Eval Ledger

[![Verify release fixtures](https://github.com/vova12345678910/paired-eval-ledger/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/vova12345678910/paired-eval-ledger/actions/workflows/verify.yml?query=branch%3Amain)

Changing a prompt, a model or a retrieval step can change both the score and the evaluation set. This Action first checks that the same case IDs appear exactly once on each side, then compares their mean scores. Inputs stay on your runner. Provide a UTF-8 JSON object per line with a stable string `id` and a numeric `score` from 0 to 1.

```json
{"id":"support-040","score":0.95}
{"id":"support-041","score":0.80}
```

Try the [interactive three-case comparison](https://developer-release-checks.peakedart9.chatgpt.site/#eval).

Run after generating both files, on a runner with Python 3.9+ and Bash:

```yaml
steps:
  - uses: actions/checkout@v4
  - uses: vova12345678910/paired-eval-ledger@42d2bf58703a2b46d5e5b7f775d938b6ad628e0d
    with:
      baseline: evals/baseline.jsonl
      candidate: evals/candidate.jsonl
      max-score-drop: '0.02'
```

Exit 0 passes, 1 flags a regression or cohort change, and 2 indicates invalid data or configuration. The threshold is an absolute score difference. Use consistent graders and case IDs. This tool consumes previously scored experiments and never calls a model. A pass on a small fixture does not establish production performance.

[View the HTML report produced by the paid example](https://developer-release-checks.peakedart9.chatgpt.site/samples/eval-example.html).

**Included sample guarantee.** With Python 3.9 or later, the Studio fixture reports a 0.25 score loss on billing-01 and billing p95 latency rising from 400 to 710 ms. Both billing gates fail and the CLI writes HTML, JSON and JUnit reports.

[Paired Eval Ledger Studio](https://app.lava.top/products/34a253a7-e8b2-4b4d-b0fa-f1638fa376d7) adds slice-specific thresholds, cost and tail-latency comparisons, per-case deltas, standalone HTML, JSON and JUnit reports. $29 perpetual internal license for one organization. For a worked example, run the two rows above unchanged and then lower the second candidate score to 0.70. Under a 0.02 limit, the first comparison passes and the second flags a 0.05 mean score loss.
