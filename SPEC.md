# PlotThickens v1 Spec (Generic-First)

## Principles
- Generic defaults (no domain-specific assumptions)
- Explainable inference (scores + report)
- User overrides via config
- Local-first operation

## v1 engine milestones
1. Time column inference
2. Column typing
3. Structural grouping inference
4. Matplotlib plotting (grouped/single)
5. Reports (`summary.md`, `inference.json`)

## CLI flow
1. Ingest file(s)
2. Infer schema/time/groups
3. Apply optional overrides
4. Generate plots + reports

## Deferred
- Real-time streaming
- Heavy ML/semantic grouping
- Multi-user deployment
