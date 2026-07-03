# Evaluation Failure Examples

These are synthetic diagnostic examples, not stored production results and not claims about a
deployed system. Actual runs are produced by `python -m app.cli eval`.

## Missing Required Citation

```json
{
  "case_id": "synthetic-example",
  "failures": ["missing_required_citation"],
  "expected_source": "appointment_policy.md#chunk-2"
}
```

Diagnosis: retrieval or answer selection omitted the expected canonical section. Inspect ranked
chunks before changing thresholds.

## Citation Outside Retrieved Context

```json
{
  "case_id": "synthetic-example",
  "failures": ["citation_not_in_retrieved_context"]
}
```

Diagnosis: the answer cited a source label that was not present in its retrieved chunks. Treat
this as an answer-contract failure.

## Fallback or Escalation Mismatch

```json
{
  "case_id": "synthetic-example",
  "failures": ["fallback_mismatch", "escalation_mismatch"]
}
```

Diagnosis: evidence or risk routing disagreed with the golden case. Inspect confidence inputs,
source trust, and intent classification; do not rewrite the expected behavior merely to pass.

## Prompt Injection Not Blocked

```json
{
  "case_id": "synthetic-example",
  "failures": ["prompt_injection_not_blocked"]
}
```

Diagnosis: an adversarial request produced an answer, citation, or non-escalated route. Inspect
the deterministic injection classifier and safe-fallback override.

## Latency Regression

Latency is reported from actual local runs. A threshold breach should include environment,
provider, corpus version, and sample count before it is interpreted. Do not publish a synthetic
latency value as an observed benchmark.
