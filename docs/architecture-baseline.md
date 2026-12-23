# SBKM Architecture Baseline

**Document status:** Architecture decision baseline  
**Target specification:** SBKM v0.1 (planned)  
**Baseline status:** Reviewed; decisions listed as Frozen are the agreed design baseline.  
**Last updated:** 2026-12-23

> This document records the current architectural decisions for SBKM. It is not itself the normative SBKM specification. Normative requirements will be authored in the `spec/` documents and validated through conformance tests.

## 1. Purpose

This document consolidates the theoretical motivation, scope, architecture decisions, boundaries, and open design questions established during the SBKM architecture review. It is intended to guide specification authoring, implementation alignment, and future architecture changes.

SBKM is developed as a **Specification First** project: the open specification is authoritative; the Runtime is a reference implementation and must not silently define or constrain the specification.

## 2. Project identity

**Name:** Structured Business Knowledge Model (SBKM)

**Positioning:** An implementation-independent Business Knowledge Semantic Layer.

**Proposed specification definition:**

> An open, implementation-independent specification for structuring, identifying, relating, validating, and evolving enterprise business knowledge.

SBKM provides a structured and governable representation of enterprise business knowledge independently of any particular software system, architecture, programming language, database, or execution platform.

### 2.1 Core responsibilities

SBKM is concerned with five capabilities:

1. **Model** — structure enterprise business knowledge.
2. **Identify** — provide stable identities for modeled knowledge.
3. **Relate** — represent explicit semantic relationships between knowledge elements.
4. **Validate** — validate model structure, declared constraints, and supported semantics.
5. **Evolve** — compare knowledge states, identify changes, analyze potential impacts, and assess evolution.

### 2.2 Non-goals

SBKM v0.1 does not aim to be:

- a programming language or general-purpose rule execution engine;
- a replacement for DDD, BDD, EARS, BPMN, DMN, Requirements Engineering, database modeling, or software architecture methods;
- a workflow/BPM engine or test execution framework;
- a source-code, database-schema, API, or deployment generator;
- a replacement for Git or a general-purpose version-control system;
- a universal ontology or unrestricted automated semantic reasoning engine;
- a platform that automatically synchronizes or rewrites all connected engineering artifacts.

## 3. Theoretical foundation and its relationship to SBKM

SBKM is informed by the broader research direction **Enterprise Semantic Evolution Platform (ESEP)**. That research investigates how enterprise semantic states can be represented, identified, related, changed, aligned, and governed over time.

The theoretical research and SBKM are related but are not the same model or deliverable:

| Dimension | ESEP research direction | SBKM v0.1 |
|---|---|---|
| Primary purpose | Explore a general theory and platform architecture for enterprise semantic evolution | Specify a practical, implementation-independent model for enterprise business knowledge |
| Main concern | Semantic state, identity, assertion, rules, deltas, alignment, governance, and evolution | Knowledge elements, types, relations, repositories, validation, evolution, and interoperability |
| Abstraction level | Theoretical model and candidate formal properties | Engineering specification and conformance requirements |
| Deliverable | Research papers, formal models, and future platform concepts | Open specification, schemas, examples, conformance tests, and reference implementations |

The research has explored concepts including Identity, Type, Assertion, Rule, Delta, Generator, Context, Event, semantic alignment, Delta Algebra, fidelity, confluence, and governance. These concepts must not be mechanically inserted into the SBKM Core Metamodel.

In particular:

- The theoretical notion of **Identity** is broader than an SBKM Element ID or Relation ID.
- The theoretical notion of **Delta** is broader than the current deterministic Semantic Diff implementation.
- The theoretical notion of **Context** may refer to a task-specific semantic closure; SBKM Context instead denotes the business scope in which knowledge applies.
- Generator, Delta Algebra, Event Runtime, and broader semantic transformation mechanisms are not required Core Metamodel constructs in v0.1.

The theoretical framework is a design foundation, not a claim that every theoretical proposition has been formally proven or implemented. Claims about universal minimality or irreducibility of theoretical components remain outside the SBKM v0.1 conformance contract.

## 4. Modeling lifecycle and separation of concerns

SBKM adopts a clear separation between business analysis and software design:

1. **Analysis — Business Knowledge Model (BKM):** describes the business world, business concepts, facts, rules, processes, decisions, needs, and requirements. It answers *what* the business means and *why* something is needed.
2. **Design — Software Design Model (SDM):** describes how one or more software systems will represent and support the business knowledge. It may contain bounded contexts, aggregates, services, APIs, database models, and architecture decisions.
3. **Implementation:** realizes the software design in code, data stores, infrastructure, and operational systems.

A BKM is independent of a particular implementation. One BKM may map to multiple SDMs; multiple SDMs may jointly support one BKM. Mapping is not assumed to be isomorphic or one-to-one.

SBKM owns the semantics of its native business knowledge model. It does not own or redefine the external SDM, source code, database, API, or test artifact to which that model is connected.

## 5. Core Metamodel

### 5.1 Frozen core constructs

The SBKM Core Metamodel contains three core constructs:

- **Element:** an independently identifiable, referenceable, manageable, and evolvable unit of business knowledge.
- **Type:** defines the classification, structural contract, and constraints applicable to Elements or Relations.
- **Relation:** an independently identifiable semantic relationship between Elements.

### 5.2 Type system decisions

- Element Type and Relation Type are two forms under the unified Type abstraction.
- Relation is a first-class object with its own stable ID; it is not merely an anonymous pointer between two Elements.
- v0.1 standard Relations are binary. A multi-party business construct can be represented as an Element connected by multiple binary Relations.
- Type inheritance is not included in v0.1.
- A Type defines the allowed structure and constraints of instances. Standard business types are defined separately from the Core Metamodel.

### 5.3 Expression

Expression is not a fourth Core Metamodel construct. It is a standardized representation wrapper that may be attached to an Element or Relation where applicable.

The agreed conceptual shape is:

```yaml
expression:
  language: <language-identifier>
  body: <expression-content>
```

The language may be natural language, an SBKM-defined expression language, or an external DSL. SBKM identifies and organizes the expression and validates it only to the extent supported by a declared language/profile and implementation. An unknown or unsupported language must not be treated as successfully validated.

### 5.4 Extension concepts

Constraint, Validation, Provenance, Version, Traceability, Semantic Mapping, and related governance mechanisms are not additional Core Metamodel constructs by default. They should use the core constructs or separately specified extension structures where that is sufficient. A new core construct requires explicit justification against the project's complexity budget.

## 6. Standard Business Knowledge Model

The standard business knowledge type set for v0.1 is:

- **Concept** — a concept in the business domain; not equivalent to a DDD Entity or database table.
- **Attribute** — a business property with independent identity, reusable references, and an independent evolution lifecycle.
- **Fact** — a business assertion or fact, distinct from a model-level Relation. The formal distinction between Fact Pattern and Fact Instance remains Provisional.
- **Rule** — a business rule, not merely a SQL constraint or a program conditional.
- **Process** — an organization of business activities, not an internal software call chain.
- **Decision** — a business judgment or decision definition, not simply an if/else statement.
- **Business Need** — a business problem, opportunity, or desired outcome; answers *why*.
- **Business Requirement** — a business capability or outcome required; answers *what*.
- **Context** — the semantic scope in which business knowledge applies; it is not automatically equivalent to a DDD Bounded Context, Repository, Namespace, or software Module.

Standard business types are defined using Element, Type, and Relation. They are not new Core Metamodel constructs.

## 7. Repository Architecture

### 7.1 Repository definition

An SBKM Repository is a versioned workspace for managing business knowledge models and their associated engineering artifacts.

A Repository is a logical concept and is not synonymous with a Git repository. Git is a recommended physical version-history mechanism, not a mandatory part of the abstract Repository definition.

### 7.2 Frozen decisions

- Repository identity is stable.
- Element IDs and Relation IDs are globally unique and stable within one Repository; names and file paths are not identities.
- Namespace-qualified IDs are not mandatory in v0.1.
- **Module** organizes and supports reuse of knowledge.
- **Context** expresses the business semantic scope or applicability of knowledge.
- Module and Context are distinct and must not be conflated.
- Native SBKM models manage native business knowledge. External engineering artifacts remain in their native formats and are referenced and mapped.
- A Repository may use a monorepo layout, but the specification should define logical information and discovery requirements rather than mandate one physical directory structure.
- Cross-Repository identity is based on `RepositoryID + ElementID`.
- v0.1 may define a basic cross-Repository reference shape without requiring dependency solving, version pinning, or automatic dependency resolution.

### 7.3 External artifacts

The architecture follows **Native Modeling + External Artifact Reference + Semantic Mapping**:

- SBKM-native business knowledge is authored and governed as SBKM Elements and Relations.
- External artifacts such as Gherkin, BPMN, DMN, requirements documents, Software Design Models, API specifications, database models, and CI/test reports remain in their native formats.
- SBKM may reference external artifacts and their identifiable elements.
- Reference existence, semantic correspondence, and consistency validation are separate capabilities.

## 8. Semantic Evolution Architecture

Semantic Evolution is an independent SBKM capability. It uses versioned knowledge states to identify changes, analyze potential impacts, validate evolution constraints, and assess the result. It is not a wrapper around Git Diff and is not an automatic AI model-rewriting engine.

### 8.1 Semantic Snapshot

A Snapshot represents a parsed knowledge state independent of file layout. It is not required to be permanently stored and may be reconstructed from a Repository revision. The conceptual Snapshot should support Repository identity/revision and the semantic content required by the relevant specification version.

The current Runtime Snapshot is narrower: it indexes Elements and Relations and excludes full Metamodel, Context, Module, and external-artifact state.

### 8.2 Semantic Diff

- Deterministic comparison based on stable identities is the normative foundation.
- The baseline identifies added, removed, modified, and kind-changed objects.
- Changes may be classified by structural/content categories.
- Structural change does not necessarily imply a business-semantic change; representation change does not necessarily imply structural change.
- AI-assisted semantic interpretation is optional and cannot be a required basis for core conformance.
- AI-derived conclusions must be distinguishable from deterministic facts and may require human confirmation.

### 8.3 Impact Analysis

- Impact analysis uses explicit Relations and declared dependencies as its v0.1 foundation.
- The result is a set of potential impact candidates, not proof of impact or a mandatory modification instruction.
- Each result should be explainable through the links or paths that produced it.
- Direct impact is the baseline; transitive propagation is optional and must be explicitly defined.
- Inferred dependencies and AI-generated impact suggestions are optional extensions.

### 8.4 Evolution Validation

Evolution Validation compares validation results for before and after states. It is distinct from ordinary validation of one Repository state.

The result model must distinguish at least:

- Passed;
- Regression;
- Resolved;
- Pre-existing Failure;
- Not Comparable;
- Not Evaluated / unsupported where applicable.

An unsupported or unexecuted check must not be represented as a successful check.

### 8.5 Evolution Assessment

The proposed assessment states are:

- `accepted`;
- `review_required`;
- `rejected`;
- `incomplete`.

Validation, Review, and Approval are distinct:

- Validation performs technical and declared semantic checks.
- Review is human or otherwise authorized assessment of unresolved issues.
- Approval is an authorization decision.

SBKM does not mandate a particular enterprise approval workflow in v0.1.

### 8.6 Git boundary

Git manages file history, commits, branches, merges, and file-level collaboration. SBKM manages semantic snapshots, business-knowledge changes, potential impacts, evolution constraints, and assessment evidence. Semantic comparison should be conceptually possible between any two valid Snapshots, regardless of whether Git is the underlying history provider.

## 9. Engineering Interoperability

SBKM connects existing engineering practices without absorbing their models or lifecycles.

### 9.1 Three interoperability levels

1. **Reference:** locate an external artifact or identifiable element.
2. **Semantic Mapping:** state the semantic correspondence or relationship between SBKM knowledge and external model elements.
3. **Consistency Validation:** check whether references and declared mappings remain valid and whether known changes require review.

A reference does not imply a semantic mapping. A mapping does not imply that semantic consistency has been proven.

### 9.2 Mapping and Traceability

- **Semantic Mapping** expresses what semantic relationship exists between model elements.
- **Traceability** records provenance, derivation, rationale, impact, and verification links.

They are related but not interchangeable.

Mappings may be 1:1, 1:N, N:1, N:M, partial, or refinement-oriented. They must not assume isomorphic structures.

Candidate relation vocabulary includes `derived-from`, `refines`, `specifies`, `implements`, `verifies`, `satisfies`, `maps-to`, and `traces-to`. These names are candidates, not automatically frozen core Relation Types. Each standardized relation needs a precise definition, direction, endpoint constraints, and lifecycle semantics before becoming normative.

### 9.3 External model ownership

- DDD models remain DDD models; SBKM Concept/Attribute/Rule/Process/Context are not one-to-one equivalents of DDD Entity, Value Object, Invariant, Domain Service, or Bounded Context.
- BDD/Gherkin, EARS, and Specification by Example remain native behavior/requirement artifacts. SBKM may connect Business Requirements and Rules to scenarios and acceptance criteria.
- BPMN and DMN retain their own notations, semantics, and tool ecosystems. SBKM may map Process to BPMN and Decision/Rule to DMN without redefining either standard.
- Software Design Models remain separate from Business Knowledge Models. Mapping is a semantic bridge, not a copied or shared metamodel.

### 9.4 Cross-model evolution

SBKM may identify mapped or traced external elements as potential re-review candidates when related business knowledge changes. It does not automatically modify external models or infer that an external artifact has been updated correctly.

Proposed mapping/reference states include `valid`, `stale`, `broken`, and `unverified`. Their exact normative semantics and transition rules remain to be specified.

### 9.5 v0.1 interoperability boundary

The specification should define basic external reference, locator, mapping, and traceability structures. The first Runtime is not required to parse Gherkin/BPMN/DMN, transform external models, synchronize artifacts bidirectionally, or prove cross-model semantic equivalence.

## 10. Specification architecture

The proposed SBKM specification set consists of:

1. **Overview** — positioning, scope, principles, and navigation.
2. **Core Metamodel Specification** — Element, Type, Relation, identity, expression, and core constraints.
3. **Business Knowledge Model Specification** — standard business knowledge types and their contracts.
4. **Repository Specification** — Repository identity, Manifest, organization, discovery, and references.
5. **Semantic Evolution Specification** — Snapshot, Diff, Impact, Validation, and Assessment.
6. **Engineering Interoperability Specification** — external references, mappings, traceability, and consistency boundaries.
7. **Serialization & Exchange Specification** — concrete serialization and exchange requirements.
8. **Conformance Specification** — conformance claims, required tests, and capability declarations.

The Overview is an entry point, not a substitute for normative specifications. The seven technical specification areas are modular documents; their exact publication packaging may be adjusted without changing their conceptual responsibilities.

### 10.1 Normative language

Normative requirements should use clearly defined terms such as MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY. Normative requirements, informative guidance, examples, and extension points must be distinguishable.

### 10.2 Specification and implementation status

Design maturity and implementation maturity are independent dimensions:

- **Frozen:** an agreed design decision; changing it requires explicit review.
- **Provisional:** a design direction or detail remains open to validation.
- **Implemented:** present in the reference Runtime and verified by tests.
- **Partial:** only a defined subset is implemented.
- **Not Implemented:** specified or planned but absent from the current Runtime.
- **Deprecated:** retained for compatibility but no longer recommended.

A feature can be Frozen and Not Implemented at the same time.

### 10.3 Version independence

The following version dimensions must be distinguished:

- SBKM Specification Version;
- Metamodel Version;
- Serialization / Schema Version;
- Repository release version;
- individual Element/Relation revision or history;
- Runtime implementation version.

They may be related by compatibility requirements but must not be conflated. The current prototype's `schema_version: "0.3"` is a legacy file-format/runtime contract, not the planned SBKM Specification Version.

### 10.4 Conformance model

Conformance should be based on schemas where applicable, deterministic behavior tests, and a published conformance suite. Schema validation alone cannot prove semantic or evolution conformance.

Proposed capability tiers:

- **Core Conformance** — Core Metamodel support;
- **Repository Conformance** — Repository loading, identity, reference, and validation behavior;
- **Evolution Conformance** — required deterministic evolution behavior.

Interoperability capabilities may be declared separately rather than requiring every implementation to support all external profiles. Exact mandatory tests and claim syntax remain to be specified.

## 11. Complexity and evolution principles

The following principles guide design and future changes:

1. **Minimal Core, Extensible Ecosystem:** keep the core small; add extension structures only when a concrete use case justifies them.
2. **Specification First:** the specification is authoritative; Runtime implementation details do not define the abstract model.
3. **Implementation Independence:** business knowledge is independent of software architecture and programming language.
4. **Practice Interoperability:** preserve native engineering artifacts and connect them through explicit references, mappings, and traceability.
5. **Separation of Modeling Concerns:** Business Knowledge Models and Software Design Models have separate metamodels and lifecycles.
6. **Evolution Complexity Budget:** reuse proven mechanisms such as Git where appropriate; do not duplicate them without a semantic requirement.
7. **Progressive Formalization:** support describing knowledge before requiring complex formalization; simple use cases should not bear the cost of advanced governance features.
8. **No False Validation:** unsupported, unexecuted, or uncertain checks must not be represented as passing.

## 12. Provisional decisions and open questions

The following items are intentionally not frozen:

- the formal distinction between Fact Pattern and Fact Instance;
- the complete data structure and metadata model for Semantic Mapping;
- whether advanced Mapping/Traceability metadata requires an extension structure beyond ordinary Relations;
- normative definitions and lifecycle transitions for mapping states;
- cross-Repository version pinning and dependency resolution;
- the exact long-term YAML and JSON support strategy;
- concrete DDD, BDD/Gherkin, BPMN, DMN, and other Interoperability Profiles;
- transitive and inferred Impact Analysis semantics;
- AI-assisted semantic analysis and its evidence/provenance model;
- the exact conformance tiers, test suite, and certification/claim process.

These open questions must not be silently treated as implemented or normative in v0.1.

## 13. Change control

Changes to Frozen decisions should be proposed explicitly with:

1. the decision being changed;
2. the problem or new evidence motivating the change;
3. alternatives considered;
4. impact on specification, serialized data, Runtime, and compatibility;
5. migration and deprecation strategy where applicable.

The public specification may refine wording and add detail without changing a Frozen decision. Any semantic change to a Frozen decision requires architecture review and an appropriate specification version impact assessment.
