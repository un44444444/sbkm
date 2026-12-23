# SBKM Python Runtime Prototype

A small executable prototype for the SBKM core: **Element, Type, Relation**.

> **Specification work in progress:** the SBKM v0.1 Overview draft is available at [`spec/overview/overview.md`](../spec/overview/overview.md). The reviewed architecture baseline and current implementation status are documented in [`docs/architecture-baseline.md`](architecture-baseline.md) and [`docs/implementation-status.md`](implementation-status.md). The current Runtime is a prototype and is not yet fully conformant with the planned SBKM v0.1 Specification.

## Scenarios

1. `examples/01-glossary` — business glossary
2. `examples/02-information-model` — business information model
3. `examples/03-business-rules` — business rules and executable examples

## Requirements and run

- Python 3.10+
- PyYAML 6.x

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python -m sbkm validate-all examples
python -m unittest discover -s tests -v
```

## Metamodel format V0.3

A metamodel file has three top-level fields:

- `schema_version`: SBKM file-format contract version. V0.3 runtime accepts `"0.3"`.
- `metamodel`: identity and release metadata for this particular metamodel (`id`, `name`, `version`; optional `description`).
- `types`: the declared Element Types and Relation Types.

`metamodel.version` is the version of the domain metamodel being authored; it is not the SBKM schema version.

```yaml
schema_version: "0.3"
metamodel:
  id: product-domain
  name: Product Domain
  version: "0.3"

types:
  - id: Concept
    kind: element

  - id: Attribute
    kind: element
    properties:
      data_type:
        type: string
        required: true
      required:
        type: boolean
        required: true

  - id: has-attribute
    kind: relation
    source_types: [Concept]
    target_types: [Attribute]
    cardinality:
      source: {min: 0, max: "*"}
      target: {min: 1, max: 1}
```

### Type contract

Every Type has a unique `id` and `kind` (`element` or `relation`). Optional `description` documents its meaning.

An Element Type may declare `properties`. Each property specification supports:

- `type`: one of `string`, `boolean`, `integer`, `number`, `object`, `array`.
- `required`: whether each instance must provide this property; defaults to `false`.
- `allowed_values`: optional non-empty list of values, each matching the declared property type.

Properties not declared by the Element Type are rejected. This strict default catches misspellings and accidental schema drift. Requiredness is declared once, inside the property specification; there is no parallel `required_properties` list.

A Relation Type declares non-empty `source_types` and `target_types`. Both must refer to declared Element Types, never Relation Types. It may declare `cardinality` for each endpoint; omitted bounds default to `min: 0`, `max: "*"`.

### Core instance contracts

An Element has:

- Required: `id`, `type`, `name`, `definition`.
- Optional: `properties`, `expression`.

A Relation has:

- Required: `id`, `type`, `source`, `target`.

IDs are unique across Elements and Relations within one model. `name` is a mutable business label; `id` is the stable identity used for references.

### Cardinality semantics

Cardinality is declared on a Relation Type and counted per participating Element:

- `cardinality.source`: outgoing instances of this Relation Type for each eligible source Element.
- `cardinality.target`: incoming instances of this Relation Type for each eligible target Element.

For example, `target: {min: 1, max: 1}` on `has-attribute` means every Attribute must be connected to exactly one Concept through this relation type. `"*"` means unbounded.

### Strictness and extension policy

V0.3 rejects unknown fields in the metamodel, Type declarations, property specifications, Elements, and Relations. This is intentional: silent acceptance of misspelled fields would make validation unreliable. New capabilities must be introduced through a deliberate schema-version change. A future extension mechanism may be added after concrete extension use cases are established; V0.3 does not reserve an unvalidated catch-all field.

## Runtime validation

The runtime checks:

1. Metamodel format version and metadata
2. Type declaration structure, unique IDs, and legal endpoint type references
3. Model collection and Element/Relation structure
4. Globally unique Element/Relation IDs
5. Element/Relation type references and kind compatibility
6. Element property requiredness, value types, and allowed values
7. Relation endpoint reference integrity and endpoint type compatibility
8. Relation cardinality
9. Minimum semantic requirements, including Rule expression declarations
10. Executable Rule examples when Rule Elements exist

Rule expression support is intentionally small and safe:

- `unique_by`
- `allowed_transitions`

No `eval` and no arbitrary Python execution are used.

## Test strategy

The three scenario repositories are positive integration fixtures. Unit tests include negative cases for invalid property types, missing required properties, invalid cardinality, unknown relation endpoint types, duplicate IDs, and unsupported schema versions / unknown fields.

## Scope and limitations

This is an executable engineering baseline, not a final SBKM V1.0 specification. It does not prove that natural-language definitions or business rules are correct. Passing Rule examples proves only that the implemented examples behave as expected; it is not a proof of completeness.

Not implemented: inheritance, namespace-qualified identity, external repository references, semantic migration, richer expression languages, persistence, and UI. Context and Module descriptors are supported as lightweight repository organization metadata; they are not full semantic module systems.

## Repository Runtime V0.1

A repository is rooted by `repository.yaml`. The manifest points to one shared metamodel and the roots for contexts, models and modules. Model files are discovered recursively as `model.yaml`; each file contains `elements` and `relations`. A repository may therefore split a domain model across files while retaining one global Element/Relation ID registry.

Example layout:

```text
examples/repository-demo/
├── repository.yaml
└── knowledge/
    ├── metamodel/sbkm.yaml
    ├── contexts/product-management/context.yaml
    ├── modules/product/module.yaml
    └── models/
        ├── product/model.yaml
        └── rules/model.yaml
```

Repository commands:

```bash
python -m sbkm validate-repo examples/repository-demo
python -m sbkm inspect examples/repository-demo
python -m sbkm graph examples/repository-demo
```

`validate-repo` builds a global registry, validates the merged model against the metamodel, resolves relation endpoints across model files, validates Context/Module element references, and detects duplicate global IDs and dependency cycles. Manifest paths are constrained to remain inside the repository root.

The current Repository Runtime is intentionally local and single-metamodel. It does not yet implement external repository dependencies, version pinning, namespace-qualified IDs, or concurrent editing. Context and Module descriptors are lightweight organizational metadata; they do not change the semantics of Element/Type/Relation. Semantic Diff and direct Impact Analysis are provided by the separate Evolution Runtime described below.

## Semantic Evolution Runtime V0.1

The first evolution slice deliberately adds no new metamodel construct and no per-Element version field. Stable IDs identify objects; Git commits/tags remain the source of repository history. The runtime compares two repository directories (for example, two Git worktrees or exported revisions).

Commands:

```bash
python -m sbkm diff path/to/before-repository path/to/after-repository
python -m sbkm diff path/to/before-repository path/to/after-repository --json
python -m sbkm impact path/to/before-repository path/to/after-repository
python -m sbkm impact path/to/before-repository path/to/after-repository --json
```

The snapshot indexes Elements and Relations by stable ID; source file paths and YAML list order are excluded. Diff detects added/removed objects and field-level modifications. Changes to Element `type`, `properties`, or `expression`, and Relation `type`, `source`, or `target` are classified as structural; other field changes are classified as content changes. This is a deterministic field comparison, not natural-language semantic understanding.

Impact analysis reports direct neighbors connected by explicit Relations and Context/Module references, using links from both snapshots so deleted links remain visible during comparison. It reports candidates only; it does not infer that a downstream artifact must change, and it does not perform transitive impact propagation.

The two compared repositories must have the same Repository ID. Version history and revision selection are delegated to Git; the runtime does not duplicate Git's commit, branch, merge, or rollback mechanisms.

## Validate a knowledge evolution

Compare two repository states and run the existing repository validation against
both states:

```bash
python -m sbkm evolve-validate ./repository-before ./repository-after
python -m sbkm evolve-validate ./repository-before ./repository-after --json
```

The report distinguishes checks that remain passing, regressions introduced by
the change, resolved failures, and pre-existing failures. It also lists directly
linked impact candidates that still require external or manual re-checking.
The overall status is `review_required` when those candidates remain unverified;
repository-internal checks passing does not mean the complete downstream change
has been approved. The CLI returns a non-zero exit code for both `failed` and
`review_required` states.

Important limitation: current checks are repository-wide, not attributed to
individual Elements. BDD suites, external design models and CI results are not
executed unless represented by supported repository validation inputs. An
impact candidate is a prompt for re-checking, not proof that it is broken.

## End-to-end evolution case: product-code uniqueness scope

`examples/evolution/product-code-scope/` contains two versions of the same Repository:

- `before/`: product code is unique by `(enterprise_id, code)`.
- `after/`: product code is unique by `(enterprise_id, management_scope_id, code)`.

The stable business-rule ID `rule.product-code-unique` is preserved. Its definition and executable expression are changed, and an explicit relation to `product.code` is added. The paired rule examples demonstrate the changed boundary: the same code across two management scopes was rejected before and is accepted after, while a duplicate within one management scope remains rejected.

Run the complete case from the project root:

```bash
python -m sbkm validate-repo examples/evolution/product-code-scope/before
python -m sbkm validate-repo examples/evolution/product-code-scope/after
python -m sbkm diff examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
python -m sbkm impact examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
python -m sbkm evolve-validate examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
```

See `examples/evolution/product-code-scope/CASE.md` for the business change and expected downstream review. A Gherkin example is included under `engineering/features/`; it is a human-readable linked artifact, not yet parsed or executed by the Runtime. Database/API/BDD/CI impact is not automatically validated in this prototype.
