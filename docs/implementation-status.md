# SBKM Reference Runtime — Implementation Status

**Document status:** Engineering status snapshot  
**Target specification:** SBKM v0.1 (planned)  
**Runtime inspected:** Existing Python MVP / prototype  
**Last verified:** 2026-12-23

> This document reports the capabilities observed in the current repository and the tests/commands executed for this status snapshot. It is not a claim that the Runtime is fully conformant with the planned SBKM v0.1 specification.

## 1. Executive summary

The repository contains an executable Python prototype covering:

- a typed Element/Relation metamodel;
- model validation;
- a local, single-metamodel Repository loader and validator;
- stable-ID-based Snapshot construction;
- deterministic structural/content Diff;
- conservative one-hop Impact Analysis based on explicit links;
- before/after Evolution Validation with review-required outcomes;
- an end-to-end product-code uniqueness evolution example.

The current prototype is useful engineering evidence for the feasibility of the core design. It is **not** a complete SBKM v0.1 implementation and does not implement the full planned Interoperability specification.

## 2. Verification record

Verification was run from the project root (`sbkm-mvp/`) on 2026-12-23.

### 2.1 Automated tests

Command:

```bash
python -m pytest -q
```

Observed result:

```text
30 passed in 0.78s
```

The suite includes:

- `tests/test_validator.py`;
- `tests/test_repository.py`;
- `tests/test_evolution.py`;
- `tests/test_product_code_scope_case.py`.

The test count and duration describe this verification run only; they may change as the project evolves.

### 2.2 CLI command surface

The current CLI exposes:

```text
validate
validate-all
validate-repo
inspect
graph
diff
impact
evolve-validate
```

The CLI help was inspected during this verification.

### 2.3 Product-code evolution example

The end-to-end example is located at:

`examples/evolution/product-code-scope/`

Business rule before:

```text
(enterprise_id, code)
```

Business rule after:

```text
(enterprise_id, management_scope_id, code)
```

The stable Element ID `rule.product-code-unique` is preserved. Its definition and expression are changed, and an explicit relation to `product.code` is added.

Observed commands and results:

| Command | Result |
|---|---|
| `validate-repo .../before` | PASS; 2 models, 8 Elements, 7 Relations, 1 Context, 1 Module |
| `validate-repo .../after` | PASS; 2 models, 8 Elements, 8 Relations, 1 Context, 1 Module |
| `diff .../before .../after` | 1 added Relation, 1 modified Element, no removals, no kind changes |
| `impact .../before .../after` | Direct impact candidates reported from explicit links in either snapshot |
| `evolve-validate .../before .../after` | Internal validation passed; 5 recheck candidates remain; overall `review_required` |

The final `evolve-validate` command returned exit code `1`, intentionally indicating that review remains required. Its output was:

```text
RESULT: INTERNAL VALIDATION PASSED; REVIEW REQUIRED (impact candidates remain unverified)
```

This is not a fully approved evolution. The five candidates require external or manual re-checking.

## 3. Capability inventory

Status terms:

- **Implemented:** present in the Runtime and covered by tests or exercised commands.
- **Partial:** a restricted subset is implemented.
- **Not Implemented:** absent from the current Runtime.
- **Specification work required:** the planned normative contract is not yet fully authored, even if a prototype behavior exists.

### 3.1 Core Metamodel and model validation

| Capability | Status | Notes |
|---|---|---|
| Element representation | Implemented | Required `id`, `type`, `name`, and `definition`; optional properties/expression according to the current format |
| Type declarations | Implemented | Type IDs and `kind` (`element` / `relation`) |
| Element Type property contracts | Implemented | Supported scalar/container types, requiredness, and allowed values |
| Relation Type declarations | Implemented | Source and target Element Type restrictions |
| Relation identity | Implemented | Relations have their own IDs |
| Relation endpoint integrity | Implemented | Endpoint references must resolve to Elements |
| Relation endpoint typing | Implemented | Endpoints checked against declared source/target types |
| Relation cardinality | Implemented | Per participating Element for a Relation Type |
| Unknown-field rejection | Implemented | Strict current format; extension mechanism not yet defined |
| Type inheritance | Not Implemented | Deliberately outside the v0.1 design baseline |
| General-purpose expression language | Not Implemented | Current support is deliberately narrow |

### 3.2 Expression and Rule behavior

| Capability | Status | Notes |
|---|---|---|
| Expression declaration | Partial | Rule expression declarations are checked by current validator |
| `unique_by` | Implemented | Restricted, explicitly supported DSL operation |
| `allowed_transitions` | Implemented | Restricted, explicitly supported DSL operation |
| Arbitrary Python execution / `eval` | Not Implemented | Intentionally not used |
| Natural-language semantic validation | Not Implemented | Presence of a definition does not prove its correctness |
| External DSL parsing | Not Implemented | Unknown/unsupported languages cannot be claimed as validated |

### 3.3 Repository

| Capability | Status | Notes |
|---|---|---|
| `repository.yaml` loading | Implemented | Current manifest format |
| One shared Metamodel per Repository | Implemented | Single-metamodel limitation |
| Recursive `model.yaml` discovery | Implemented | Under the configured models root |
| Global Element/Relation ID registry | Implemented | Across model files in one Repository |
| Cross-file Relation endpoint resolution | Implemented | Local Repository scope |
| Context descriptors | Partial | Lightweight descriptors and reference checks |
| Module descriptors | Partial | Lightweight descriptors and reference/dependency checks |
| Context/Module dependency cycle detection | Implemented | Current descriptor-level dependency graph |
| Manifest path containment | Implemented | Manifest paths constrained to Repository root |
| Cross-Repository references | Not Implemented | No dependency resolution or version pinning |
| Namespace-qualified identity | Not Implemented | IDs are Repository-global in the current design |
| Concurrent editing / remote collaboration | Not Implemented | No collaboration service or concurrency protocol |
| Database persistence / hosted service / UI | Not Implemented | File-based local prototype |

### 3.4 Semantic Evolution

| Capability | Status | Notes |
|---|---|---|
| Snapshot construction | Partial | In-memory index of Elements and Relations keyed by stable ID |
| File-path-independent comparison | Implemented | Paths and YAML list order excluded from Snapshot object identity |
| Metamodel included in Snapshot | Not Implemented | Current Snapshot excludes it |
| Context/Module included in Snapshot | Not Implemented | Current Snapshot excludes descriptors as first-class Snapshot objects |
| External artifact state in Snapshot | Not Implemented | External artifacts are not parsed/indexed |
| Deterministic added/removed/modified detection | Implemented | Stable-ID-based comparison |
| Kind-changed detection | Implemented | Object kind change is reported |
| Structural/content field categories | Partial | Current field sets are implementation-defined and intentionally limited |
| Natural-language semantic Diff | Not Implemented | No semantic language understanding |
| AI-assisted semantic Diff | Not Implemented | Not required for core conformance |
| Direct Impact Analysis | Implemented | One-hop candidates from explicit Relations and Context/Module references |
| Transitive Impact Analysis | Not Implemented | No recursive propagation |
| Inferred dependency analysis | Not Implemented | Explicit links only |
| Before/after repository validation | Implemented | Runs existing repository checks on both states |
| Regression/resolved/pre-existing/not-comparable classification | Implemented | Check-level comparison; checks are repository-wide |
| Object-specific validation attribution | Not Implemented | Current checks are not attributed to individual Elements |
| Review-required assessment | Implemented | Outstanding candidates produce `review_required` |
| Accepted/Rejected/Incomplete governance workflow | Partial / Not Implemented | State vocabulary is an architectural decision; full review/approval workflow is absent |
| Git commit/branch/merge management | Not Implemented | Delegated to Git; Runtime compares two local Repository directories |

### 3.5 Engineering Interoperability

| Capability | Status | Notes |
|---|---|---|
| External artifact reference model | Not Implemented as a complete normative feature | Current example includes a Gherkin file as a linked human-readable artifact, but no general locator contract is implemented |
| External element locator | Not Implemented | No standardized cross-tool element addressing model |
| Semantic Mapping | Not Implemented | No general mapping data structure or Runtime behavior |
| Traceability model | Not Implemented | No complete provenance/traceability mechanism |
| Mapping lifecycle/status | Not Implemented | Proposed states remain to be specified |
| Gherkin parsing/execution | Not Implemented | Example file is not parsed or executed by Runtime |
| BPMN / DMN parsing | Not Implemented | Native artifacts remain external |
| DDD / Software Design Model mapping | Not Implemented | No Mapping Profile or automated analysis |
| Cross-model consistency validation | Not Implemented | No external model comparison or proof |
| Automatic synchronization/transformation | Not Implemented | Explicitly outside initial scope |

## 4. Current file-format and version facts

The current prototype README describes the metamodel format as **V0.3**. Metamodel files use:

```yaml
schema_version: "0.3"
```

Repository manifests repeat this value under `sbkm.schema_version`, and the loader checks that the Repository and Metamodel schema versions match.

The metamodel document also has its own `metamodel.version` field. Repository manifests have a `repository.version` field.

These are existing prototype format facts. They must not be relabeled as the planned SBKM Specification Version. The future Specification Version, Metamodel Version, Serialization/Schema Version, Repository release version, element revision/history, and Runtime version need separate definitions and compatibility rules.

No complete SBKM v0.1 Serialization Specification or normative schema package has yet been authored.

## 5. Known limitations and interpretation rules

1. Passing model or Repository validation proves only that the implemented checks passed. It does not prove that natural-language definitions are correct, complete, or unambiguous.
2. Passing Rule examples proves only the supplied examples against the supported operations; it is not a proof that the Rule is complete.
3. Snapshot currently captures only Element and Relation data. It does not represent the complete conceptual Repository state proposed by the architecture baseline.
4. Diff is deterministic field comparison, not business-language semantic interpretation.
5. Impact Analysis is one-hop and candidate-oriented. It does not prove that a candidate is affected or that a change is mandatory.
6. Evolution Validation checks Repository-wide results. It does not prove which individual Element caused a failed check.
7. External BDD, database, API, BPMN, DMN, design, and CI artifacts are not parsed or executed by this Runtime.
8. `review_required` is a meaningful non-success outcome. It must not be collapsed into `passed` merely because internal checks pass.
9. The current Runtime is a prototype and must not be advertised as fully conformant with the planned SBKM v0.1 Specification.

## 6. Recommended next engineering steps

The order below is a proposal, not a claim that the work has started:

1. Author and review the SBKM v0.1 normative specifications.
2. Reconcile the existing V0.3 prototype serialization format with the new Serialization Specification; define migration or compatibility behavior before changing files.
3. Add machine-readable schemas aligned with the normative serialization contract.
4. Create a conformance test suite independent of Python implementation internals.
5. Align the Runtime with the frozen normative requirements and mark unsupported requirements explicitly.
6. Add general external artifact reference and mapping structures only after their normative contracts are reviewed.
7. Add packaging, CI, contribution, licensing, and release governance for public publication.

## 7. Reproduction

From the project root:

```bash
python -m pytest -q
python -m sbkm --help
python -m sbkm validate-repo examples/evolution/product-code-scope/before
python -m sbkm validate-repo examples/evolution/product-code-scope/after
python -m sbkm diff examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
python -m sbkm impact examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
python -m sbkm evolve-validate examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
```

The final command is expected to return a non-zero exit code while review candidates remain unverified. This is intentional behavior, not a test failure.
