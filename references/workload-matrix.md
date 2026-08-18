# Workload Matrix

Use the smallest matrix that can distinguish the hypothesis. Scale points are
examples; replace them with the declared service target.

| Scenario | Shape | Required observations |
|---|---|---|
| Baseline | 1, 3, and 10 pods; low, nominal, peak traffic | latency tails, errors, CPU/RSS, DB pools |
| Human/API load | 400 concurrent clients or the planned peak; mixed unary calls | admission, queue wait, provider latency, fairness |
| Agent load | 100/200/300 active agents; fan-out and tool latency distributions | MCP waiters, worker units, tool calls, depth, cancellation |
| Streaming | short and long streams; slow consumer and downstream abort | first token, inter-token tail, active HTTP, upstream cancellation |
| Saturation | exceed provider, MCP, DB, or pod capacity deliberately | bounded 429/503, no unbounded goroutines or retries |
| Soak | hours/days with rotations, reconnects, reloads, and periodic scale | resource slopes, stale state, pool churn, compaction |
| Scale transition | 3→10→3 or the production HPA range with active work | metric freshness, endpoint convergence, PDB, drain |
| Release | N→N+1→N with distinct schema-compatible artifacts | migration identity, readiness, active-work loss, rollback |

For every row, record a deterministic seed, request mix, payload size, upstream
latency distribution, concurrency model, timeout, retry policy, and sampling
interval. Repeat enough times to distinguish a tail change from run noise.

Do not report a throughput ceiling unless the test reached a stable plateau or
an identified resource limit. If the deterministic upstream is faster than
the real provider, report application contention separately from provider
capacity.
