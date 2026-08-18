# Failure and Upgrade Matrix

Inject one failure at a time, then run a small combined-fault campaign only
after each single-fault oracle is stable.

| Fault | Expected oracle |
|---|---|
| Provider timeout/5xx | bounded retry/fallback; no retry storm; correct billing |
| MCP transport loss | explicit agent requests fail closed or recover within budget; no stale catalog |
| MCP tool hangs | per-tool deadline, bounded admission, cancellation, no parked waiter leak |
| PostgreSQL restart/failover | readiness and authority freshness fail closed; recovery requires a fresh snapshot |
| LISTEN/NOTIFY loss | polling/lease path catches up; revocation does not remain stale |
| Pod deletion | active work drains or is explicitly canceled; replacement becomes Ready before capacity is removed |
| Node drain/AZ loss | PDB/topology preserve the serving floor; endpoints converge |
| HPA metric stale/duplicated | scaling fails safe; no duplicate global samples or missing Ready-pod series |
| Slow downstream consumer | backpressure is bounded; upstream stream is canceled on client abandonment |
| Migration failure | serving does not start against an incompatible schema; rollback target is explicit |

For upgrades, test all of:

1. N→N+1 with old and new pods overlapping and active unary, stream, and agent work.
2. N+1→N after the new schema/application has been exercised.
3. N→N+1 again after rollback, including migration job identity and readiness.
4. Provider/MCP reconnect during rollout and a pod that loses its lease mid-drain.
5. EndpointSlice and load-balancer target propagation, not only Deployment status.

Record whether the policy is **retry**, **fail closed**, **replay**, **at-most
once**, or **best effort**. “The pod restarted” is not an oracle.
