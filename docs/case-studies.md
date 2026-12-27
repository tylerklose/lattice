# Case Studies

Case studies are where Lattice should earn its keep. A good case study is not just a schema and generated rows. It should include a public behavior surface, a baseline or upstream reference, a reproducible probe, and a plain-language explanation of what the generated rows exposed.

The framing matters:

- Lattice does not claim ownership of upstream bugs.
- Lattice does not turn a compatibility baseline into a formal standard.
- Lattice supplies a compact, deterministic way to exercise valid feature interactions that are easy to miss by hand.

## A conduit bending calculator

An electrician's calculator takes a bend type, an angle and the obstacle's height (plus a distance and a width for some bends) and says where to mark the conduit. A coding agent had just built one and tested it with Lattice through the hosted MCP server, before anyone used it on a job.

**The model:** five parameters, with three rules.

```yaml
parameters:
  bend: [offset, saddle3, saddle4, kick]
  angle: [10, 22.5, 30, 45, 60]
  height: [small_0.5, typical_6, large_30, fractional_3_7_16, zero, negative_2]
constraints:
  # A 3-point saddle isn't bent at shallow angles.
  - { type: invalid_pair, if: { parameter: bend, value: saddle3 }, then_not: { parameter: angle, value: 10 } }
  - { type: invalid_pair, if: { parameter: bend, value: saddle3 }, then_not: { parameter: angle, value: 22.5 } }
  - { type: invalid_pair, if: { parameter: bend, value: saddle3 }, then_not: { parameter: angle, value: 30 } }
  # Distance only matters for offsets and saddles; width only for 4-point saddles.
  - { type: conditional, parameter: distance, values: [blank, typical_48, short_3, long_240], parent: bend, applies_when: [offset, saddle3, saddle4] }
  - { type: conditional, parameter: width, values: [narrow_4, wide_12, zero], parent: bend, applies_when: [saddle4] }
```

That is 558 valid combinations. Lattice returned **37 scenarios** covering every pair. The agent checked each one against an independent reference (the bending table typed in again by hand, the field rule for 3-point saddles, plain trigonometry for kicks) and for two kinds of bad output: a mark that lands before the end of the conduit, and a displayed value more than 1/32" off.

**What it found:** 34 passed first time. The 3 failures were one flaw. When the bend and its distance didn't fit on the conduit, the calculator quietly showed a negative mark (for example "mark 2 at −24 3/8"") instead of warning. Each piece worked alone; it took a large offset with a typical distance, or a steep saddle with a short one, to expose it. The fix adds a warning, and all 37 pass.

**Then deeper:** strength 3 gave 180 scenarios, and an independent check confirmed all 774 valid triples were covered with no invalid rows. Strength 4 gave 558 scenarios, exactly every valid combination once, so at that point the "covering array" is simply the full space.

**What it changed in Lattice:** the run's feedback is shaping the next releases: accept the schema as an object over MCP, report how many combinations are actually valid (558, not the raw 2,400) and say when a run is exhaustive, carry numbers with labelled values, and test should-be-refused values once instead of pairing them with everything.

## HTTPX Query Parameter Merge

Reference example:

- [examples/httpx-query-param-merge/README.md](../examples/httpx-query-param-merge/README.md)
- [examples/httpx-query-param-merge/model.yaml](../examples/httpx-query-param-merge/model.yaml)
- [examples/httpx-query-param-merge/scenarios.json](../examples/httpx-query-param-merge/scenarios.json)
- [examples/httpx-query-param-merge/run_probe.py](../examples/httpx-query-param-merge/run_probe.py)

Upstream context:

- [encode/httpx#3621](https://github.com/encode/httpx/issues/3621)
- [encode/httpx#3761](https://github.com/encode/httpx/pull/3761)

The behavior surface is small and concrete:

- a URL may already contain query parameters
- a request may also pass `params=`
- HTTPX exposes both direct `Request` construction and `Client.build_request`
- `params=` may be represented as a dict or a list of tuples
- keys may be distinct or overlapping

Each feature is valid by itself. The interesting behavior appears when the features are combined. As of 2026-05-17, affected HTTPX versions dropped existing URL query parameters when a separate `params=` argument was present.

Lattice modeled that surface as six parameters:

```yaml
entrypoint: [request_object, client_build_request]
method: [GET, POST]
path_shape: [root_path, nested_path]
url_query: [absent, single, multi]
params_arg: [absent, single, multi, overlapping_key]
params_shape: [dict, list_tuples] # conditional on params_arg being present
```

That schema has 288 raw parameter combinations before constraints. Lattice generated 12 pairwise scenarios. The optional probe compared those rows against `requests` as a compatibility baseline and produced six mismatches for affected HTTPX versions.

The useful takeaway is not "Lattice found a new bug in HTTPX." The useful takeaway is that a known, production-impacting interaction issue can be described as a small constrained surface, generated deterministically, and reproduced without hand-picking only the one known failing call.

That is the shape to look for in future OSS audits: independently valid features, a public reference point, and a wrong output that appears only when the features meet.
