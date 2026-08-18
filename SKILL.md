---
name: enterprise-performance-testing
description: Design, execute, and review evidence-driven performance and resilience tests for always-on services, including capacity/load, saturation, soak, concurrency, fault injection, autoscaling, graceful drain, rolling upgrades, rollback, and database/provider dependency failure. Use when evaluating production scale, bottlenecks, 24/7 behavior, SLOs, or whether an optimization is justified.
---

# Enterprise Performance Testing

Use this skill to turn a scale concern into a reproducible experiment with a
clear oracle. It applies to gateways, agent runtimes, APIs, workers, and
PostgreSQL-backed control planes. Keep local-cluster evidence separate from
cloud-production evidence.

## Operating rules

- Start from a workload fingerprint: topology, artifact identity, dependency
  versions, resource limits, request mix, concurrency, duration, fault timing,
  and data shape.
- Define pass/fail invariants before running the test. A latency number without
  success, cancellation, leak, and recovery oracles is not a capacity result.
- Measure p50, p95, p99, and p99.9 where the sample count supports them; also
  measure error rate, queue wait, active work, CPU, RSS, goroutines, file
  descriptors, database pool wait, database connections, upstream latency, and
  recovery time.
- Change one hypothesis at a time. Never optimize from intuition, a single
  benchmark, or a synthetic micro-hotspot without a ranked profile or a
  reproducing failure.
- Bound every generator, queue, waiter, cache, retry, stream, tool loop, and
  cleanup deadline. Confirm the bound under cancellation and dependency loss.
- Use immutable release identities for rollout tests and record source commit,
  image digest, schema epoch, migration job identity, and configuration hash.
- Treat a passing local Kubernetes run as local evidence only. Do not infer
  EKS, ALB, VPC CNI, Aurora, multi-AZ, Karpenter, IAM, or three-nines evidence
  from it.
- Preserve privacy: use deterministic synthetic payloads and do not persist
  private chain-of-thought or production secrets.

## Select the experiment

1. **Capacity/load:** ramp steady traffic through 1x, 2x, and planned peak;
   identify the first SLO or resource limit that fails.
2. **Stress/saturation:** hold traffic above capacity until admission,
   overload, fairness, and recovery behavior are observable. Verify bounded
   rejection rather than merely higher latency.
3. **Soak/endurance:** run for hours or days with realistic stream duration,
   reconnects, rotations, reloads, retries, and periodic scale events. Compare
   slopes for RSS, goroutines, descriptors, pool wait, queue depth, and stale
   state—not only start/end values.
4. **Concurrency/race:** run cancellation, retries, reloads, reconnects,
   pooled-object reuse, and rolling replacement concurrently under the race
   detector and with leak checks.
5. **Fault/chaos:** inject one fault at a time—provider timeout, MCP loss,
   PostgreSQL restart/failover, network partition, pod loss, node drain, or
   notification loss—and assert fail-closed behavior, bounded blast radius,
   recovery, and no duplicate or lost durable work.
6. **Autoscaling:** exercise scale-out and scale-in with long-lived work,
   inspect metric freshness and per-pod coverage, and verify HPA/PDB/topology
   constraints do not fight each other.
7. **Upgrade/rollback:** test N→N+1, N+1→N, and re-upgrade with genuinely
   different immutable artifacts, active unary/stream/agent work, migrations,
   readiness propagation, drain, and endpoint deregistration.
8. **Profile/optimize:** capture CPU, allocation, mutex, block, trace, and
   network/database evidence under the reproducing workload; make the smallest
   change; rerun the same fingerprint and compare tails and resource slopes.

See [workload-matrix.md](references/workload-matrix.md) for scenario shapes,
metrics, and scale points. See [failure-matrix.md](references/failure-matrix.md)
for fault oracles and upgrade checks.

## Workflow

### 1. Inspect the system boundary

Map the request path and every resource owner: ingress, handler, middleware,
provider queue, worker, stream accumulator, MCP tool loop, database pool,
LISTEN/NOTIFY connection, background worker, and exporter. Search for every
`go`, retry, channel, pool, timer, cache, and external call on the path.

Record whether each object has an owner, a cancellation path, a deadline, a
release/reset path, and a metric. Any unknown owner is a test target.

### 2. Build the smallest useful oracle

Use deterministic upstreams first so application behavior is distinguishable
from provider variance. Include realistic latency distributions in a second
pass. An oracle should check:

- exact successful responses and expected MCP/tool call counts;
- bounded overload status and retry guidance;
- no stale authorization/config after revocation or partition;
- stream cancellation reaches the upstream;
- active work drains before pod/process exit;
- no goroutine, descriptor, pool-slot, queue, or memory leak;
- durable jobs have the declared duplicate/loss/replay semantics; and
- recovery reopens only after fresh authority and notification state.

### 3. Run and capture

Prefer checked-in harnesses and machine-readable output. Pin images and
dependencies. Sample at a fixed interval and retain the environment
fingerprint with the result. Use `scripts/validate_result.py` when a harness
emits JSON; it rejects missing failure counts and reports the tail metrics.

### 4. Interpret conservatively

Separate four conclusions: functional correctness, boundedness, measured
capacity, and production readiness. A test can prove one without proving the
others. Report the first bottleneck, the tested ceiling, confidence limits,
and the next experiment. If no failure or profile justifies a change, do not
add a queue, cache, worker fleet, or specialized runtime path.

### 5. Make the change safely

Add a regression test at the smallest layer that reproduces the failure, then
rerun the original workload, race/vet/static checks, and the relevant
deployment contract. Keep production and compatibility defaults explicit;
do not silently turn a local fixture into an HA claim.

## Tool selection

- Go: `go test -race`, `go test -run`, benchmarks, `pprof`, execution traces,
  mutex/block profiles, and leak/goroutine snapshots.
- Kubernetes: `kubectl`, Helm rendering/linting, rollout status, HPA/custom
  metrics, EndpointSlices, PDB, topology spread, pod/node events, and a
  disposable PostgreSQL fixture.
- PostgreSQL: `pg_stat_activity`, `max_connections`, pool wait statistics,
  lock/slow-query evidence, vacuum/compaction behavior, and failover timing.
- AWS/EKS: real ALB target health, VPC CNI behavior, IRSA, multi-AZ placement,
  HPA/Prometheus Adapter, Karpenter or node groups, Aurora failover, and
  immutable migration/rollback artifacts. Use a live AWS account for these;
  local k3s/kind/Colima cannot substitute for them.

## Handoff format

Return a short result containing: scenario and artifact identity, topology,
workload, fault, SLOs, success/failure counts, p50/p95/p99/p99.9, peak
resources, leak/recovery observations, bottleneck, exact evidence scope, and
the next gate. Explicitly list what remains untested.
