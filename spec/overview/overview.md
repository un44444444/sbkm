# SBKM Specification Overview

**Specification:** Structured Business Knowledge Model (SBKM)  
**Target version:** 0.1.0  
**Document status:** Public Preview Draft 0.1.0  
**Normative status:** Informative; this document creates no normative conformance requirements  
**Last updated:** 2026-12-23

---

## Abstract

The Structured Business Knowledge Model (SBKM) is an open, implementation-independent specification project for structuring, identifying, relating, validating, and evolving enterprise business knowledge.

SBKM is designed to define a business knowledge semantic layer that is independent of any particular software system, programming language, database, deployment architecture, or execution platform. It provides a stable way to represent business concepts, attributes, facts, rules, processes, decisions, needs, requirements, and their semantic relationships.

The planned specification set also addresses how business knowledge is organized in repositories, how knowledge states can be compared and assessed over time, and how business knowledge can be connected to external engineering artifacts and models. It does not replace established engineering methods or tools. Instead, it provides explicit semantic connections between business knowledge and those artifacts.

This document introduces the intended purpose, scope, concepts, architecture, and specification structure of SBKM. At this public-preview stage, most component specifications remain planned work; this Overview is informative and must not be treated as a complete, implementable standard.

## 1. Purpose and Scope

### 1.1 Purpose

Enterprise business knowledge is commonly distributed across requirements documents, domain models, process models, decision tables, databases, source code, tests, and the experience of individual people. These representations serve different engineering purposes and often have different lifecycles.

When business knowledge exists only implicitly in these artifacts, it can be difficult to identify it consistently, understand its relationships, determine where it is used, and assess the effects of business change.

SBKM addresses this problem by specifying a structured and implementation-independent representation of enterprise business knowledge. Its purpose is to make business knowledge independently identifiable, explicitly related, structurally verifiable, and capable of controlled evolution.

### 1.2 Scope

The planned SBKM v0.1 specification is intended to establish foundations for:

1. **Modeling** enterprise business knowledge as typed knowledge elements and semantic relations.
2. **Identifying** knowledge elements and relations with stable identities.
3. **Relating** knowledge through explicit, typed semantic relationships.
4. **Validating** model structure, declared constraints, and supported expression semantics.
5. **Evolving** knowledge by comparing states, identifying changes, analyzing potential impacts, and assessing evolution.
6. **Interoperating** with external engineering models and artifacts through references, semantic mappings, and traceability.

SBKM is intended for use by enterprises, software teams, business analysts, architects, tool builders, and researchers who need a durable representation of business knowledge across systems and engineering practices.

### 1.3 What SBKM Does Not Specify

The intended SBKM v0.1 scope does not include:

- a programming language or general-purpose business rule execution engine;
- a workflow engine, BPM engine, or test execution framework;
- a replacement for Domain-Driven Design (DDD), Behavior-Driven Development (BDD), EARS, BPMN, DMN, Requirements Engineering, database modeling, or software architecture methods;
- a universal ontology or unrestricted automated semantic reasoning system;
- automatic generation of source code, database schemas, APIs, or deployment configurations;
- automatic bidirectional synchronization or rewriting of external engineering artifacts;
- a replacement for Git or another general-purpose version-control system;
- a specific physical storage engine, hosted service, user interface, or collaboration protocol.

Implementations may provide integrations or additional capabilities, but such capabilities are not implied by conformance to the SBKM v0.1 core specifications unless explicitly stated.

## 2. Design Principles

SBKM is guided by the following principles.

### 2.1 Specification First

The SBKM specification is authoritative. A Runtime is an implementation of the specification, not the definition of it. The specification must remain independent of the internal data structures, programming language, and architecture of any particular Runtime.

### 2.2 Implementation Independence

Business knowledge is modeled independently of the software systems that represent or use it. SBKM does not prescribe a particular application architecture, database design, programming language, or deployment topology.

### 2.3 Separation of Modeling Concerns

SBKM distinguishes a **Business Knowledge Model (BKM)** from a **Software Design Model (SDM)**:

- A BKM describes business knowledge: what concepts, facts, rules, processes, decisions, needs, and requirements mean in a business context.
- An SDM describes how one or more software systems will represent and support that business knowledge.

A BKM may be related to multiple SDMs. Multiple SDMs may jointly support one BKM. The models are connected through explicit mappings and traceability; they are not required to share a metamodel or lifecycle.

### 2.4 Minimal Core, Extensible Ecosystem

The core metamodel is intentionally limited to **Element**, **Type**, and **Relation**. Additional capabilities should use these constructs or separately specified extension mechanisms where practical. A new core construct requires clear justification against the complexity it introduces.

### 2.5 Explicit Identity and Relationships

Knowledge elements and semantic relations have stable identities. Names, labels, file paths, and serialization order are not substitutes for identity. Semantic relationships are represented explicitly rather than inferred solely from file layout or naming conventions.

### 2.6 Progressive Formalization

SBKM should support business knowledge at different levels of formalization. Descriptive content can be introduced before it is expressed in a machine-checkable language. An implementation must distinguish what it can validate from what it cannot validate; unsupported or unknown expression languages must not be reported as successfully validated.

### 2.7 Interoperability Without Ownership Transfer

SBKM connects to existing engineering practices while preserving their native models, formats, tools, and ownership. A reference to an external artifact does not mean that SBKM owns, parses, executes, or validates that artifact.

### 2.8 Verifiable Evolution

Changes to business knowledge should be identifiable and assessable. Deterministic checks and declared constraints form the basis of core behavior. Probabilistic or AI-assisted analysis may be offered as an optional aid, but it must not silently replace deterministic conformance behavior or be represented as proof.

## 3. Conceptual Architecture

SBKM is organized around a small core metamodel and a set of specifications that define business knowledge, repository management, evolution, and interoperability.

### 3.1 Core Metamodel

The SBKM Core Metamodel contains three constructs:

- **Element:** an independently identifiable, referenceable, manageable, and evolvable unit of business knowledge.
- **Type:** defines the classification, structural contract, and constraints applicable to Elements or Relations.
- **Relation:** an independently identifiable semantic relationship between Elements.

Element Types and Relation Types are forms of the unified Type abstraction. A Relation is a first-class object with its own stable identity; it is not merely an anonymous pointer between two Elements.

The current v0.1 design baseline limits standard Relations to binary relations. A business construct involving more than two participants can be represented as an Element connected to other Elements through multiple binary Relations.

Type inheritance is excluded from the current v0.1 design baseline.

### 3.2 Expression

An Expression is a standardized representation wrapper that may be attached to an Element or Relation where applicable. It is not a fourth Core Metamodel construct.

The conceptual structure is:

```yaml
expression:
  language: <language-identifier>
  body: <expression-content>
```

The language may be natural language, an SBKM-defined expression language, or an external domain-specific language (DSL). An implementation may validate an Expression only to the extent that it supports the declared language or profile. Unknown or unsupported languages must not be treated as successfully validated.

### 3.3 Standard Business Knowledge Types

The current SBKM v0.1 design baseline identifies the following standard business knowledge types, to be specified using the Core Metamodel:

| Type | Meaning |
|---|---|
| **Concept** | A concept in the business domain. It is not inherently equivalent to a DDD Entity or a database table. |
| **Attribute** | A business property with independent identity that can be referenced, reused, and evolved independently. |
| **Fact** | A business assertion or fact. It is distinct from a model-level Relation. The distinction between Fact Pattern and Fact Instance remains an open design topic. |
| **Rule** | A business rule, not merely a SQL constraint or program conditional. |
| **Process** | An organization of business activities, not an internal software call chain. |
| **Decision** | A business judgment or decision definition, not simply an if/else statement. |
| **Business Need** | A business problem, opportunity, or desired outcome; it answers why something is needed. |
| **Business Requirement** | A business capability or outcome that is required; it answers what is needed. |
| **Context** | The semantic scope in which business knowledge applies. It is not automatically equivalent to a DDD Bounded Context, Repository, Namespace, or software Module. |

These types do not add new Core Metamodel constructs. Their detailed definitions, properties, and constraints remain to be established in the Business Knowledge Model Specification; this Overview does not define their normative contracts.

## 4. Business Knowledge and Software Engineering Lifecycle

SBKM supports a separation between business analysis, software design, and implementation.

The following diagram shows the intended separation and the semantic links between the stages:

```mermaid
flowchart LR
    A[Business Analysis] --> B[Business Knowledge Model<br/>BKM]
    B -->|Semantic Mapping<br/>and Traceability| C[Software Design Model<br/>SDM]
    C --> D[Software Implementation]
    D -. realization evidence .-> C
    B -. business change .-> C
```

The BKM is not a software design model, and the SDM is not required to reproduce the BKM structure. The mapping is explicit and may be many-to-many.

### 4.1 Business Analysis

During analysis, a Business Knowledge Model describes the business domain and its knowledge independently of a particular software solution. It may include concepts, attributes, facts, rules, processes, decisions, business needs, business requirements, and applicable contexts.

The BKM answers questions such as:

- What concepts exist in the business domain?
- What do those concepts mean?
- Which facts and rules apply?
- What processes and decisions are part of the business?
- Why is a capability needed, and what business outcome is required?

### 4.2 Software Design

During design, one or more Software Design Models describe how software systems will represent and support the BKM. An SDM may contain bounded contexts, aggregates, entities, value objects, domain services, APIs, database models, components, and architecture decisions.

SBKM does not prescribe how a BKM must be transformed into an SDM. The mapping is a project- and architecture-specific design decision.

### 4.3 Implementation

Implementation realizes the software design through source code, databases, APIs, infrastructure, and operational systems. These implementation artifacts remain under the ownership and lifecycle of their respective engineering tools and repositories.

### 4.4 Mapping Across the Lifecycle

Mappings between BKM and SDM elements are not required to be one-to-one or structurally identical. A business concept may be represented differently in multiple software contexts. Several business concepts may also be jointly represented by one software design element, provided the mapping semantics and scope are explicit.

A change in business knowledge may identify design or implementation artifacts for review. It does not, by itself, prescribe or perform changes to those artifacts.

## 5. Repository Model

An **SBKM Repository** is a versioned workspace for managing business knowledge models and their associated engineering artifacts.

A Repository is a logical concept and is not synonymous with a Git repository. Git is a recommended physical version-history mechanism, but it is not mandatory to the abstract Repository model.

The repository architecture distinguishes:

- **Repository Identity:** identifies the Repository as a stable logical workspace.
- **Element and Relation Identity:** identifies knowledge elements and relations uniquely within a Repository.
- **Module:** organizes knowledge for navigation, ownership, and reuse.
- **Context:** describes the business semantic scope or applicability of knowledge.
- **Manifest:** provides repository-level metadata and entry points without becoming a second business model.

Module and Context have different responsibilities. A Module is an organizational construct; a Context is a semantic applicability construct. Neither should be treated as a substitute for the other.

SBKM supports native modeling of business knowledge and references to external artifacts. External artifacts may retain their native formats and authoritative tools. SBKM does not require all artifacts to be converted into its own model.

The detailed repository structure, identity rules, manifest requirements, and reference behavior are planned for the Repository Specification.

## 6. Semantic Evolution

Business knowledge changes over time. The SBKM architecture defines an intended semantic evolution model for identifying and assessing such changes.

The planned v0.1 semantic evolution specification is organized around five related capabilities:

1. **Semantic Snapshot:** a representation of a parsed knowledge state that is independent of physical file layout.
2. **Semantic Diff:** a deterministic comparison of two knowledge states, based primarily on stable identities.
3. **Impact Analysis:** identification of potential impact candidates using explicit Relations and declared dependencies.
4. **Evolution Validation:** comparison of validation outcomes across before and after states, including regressions and unresolved checks.
5. **Evolution Assessment:** an overall assessment that distinguishes technical validation from review and approval.

### 6.1 Deterministic Core

Deterministic comparison and declared constraints form the basis of SBKM v0.1 evolution behavior. AI-assisted semantic interpretation may be introduced as an optional extension, but it is not a prerequisite for conformance and must be distinguished from deterministic results.

### 6.2 Impact Candidates Are Not Change Instructions

Impact Analysis identifies candidates for review. A candidate does not prove that an artifact is affected, that a modification is mandatory, or that the modification has been completed. Results should be explainable through the explicit relationships or dependencies that led to the candidate.

### 6.3 Validation, Review, and Approval

SBKM distinguishes:

- **Validation:** technical or declared semantic checks against supported constraints;
- **Review:** human assessment of findings and impact candidates;
- **Approval:** an authorization decision to accept an evolution.

The architecture defines the assessment vocabulary **Accepted**, **Review Required**, **Rejected**, and **Incomplete**. The v0.1 specification will define the precise state semantics and transition rules. SBKM does not require a particular enterprise approval workflow.

An unsupported or unperformed check must not be represented as passed. Internal repository validation passing does not, by itself, mean that the overall evolution has been accepted.

## 7. Engineering Interoperability

SBKM is designed to coexist with established engineering methods and artifact formats. It provides semantic connections without replacing the tools or standards that own those models.

### 7.1 Three Interoperability Levels

The architecture distinguishes three levels:

1. **Reference:** locate an external artifact or model element.
2. **Semantic Mapping:** state the semantic relationship between SBKM knowledge and an external model element.
3. **Consistency Validation:** check whether mappings and related artifacts remain valid or require review after change.

These levels are distinct. The existence of a reference does not establish a semantic mapping. The existence of a mapping does not prove semantic consistency.

### 7.2 Mapping and Traceability

**Semantic Mapping** describes how elements in different models correspond or relate in meaning.

**Traceability** records relationships such as origin, rationale, derivation, verification, impact, and evidence across the engineering lifecycle.

They are related but not interchangeable. A mapping may be one-to-one, one-to-many, many-to-one, many-to-many, partial, or a refinement relationship. SBKM does not assume that external models are isomorphic to its own model.

### 7.3 External Engineering Methods

Examples of intended interoperability include:

| Engineering practice or artifact | Possible SBKM connection |
|---|---|
| DDD Domain Model | Map business Concepts, Attributes, Rules, and other knowledge to design elements such as Entities, Value Objects, Aggregates, or Domain Services. These are not type-equivalent constructs. |
| BDD / Gherkin | Reference scenarios associated with Business Requirements or Rules, including scenarios that specify or verify expected behavior. |
| EARS / Requirements Engineering | Trace business needs and business requirements to more detailed system or software requirements. |
| BPMN | Reference or map SBKM Processes to native BPMN process models. |
| DMN | Reference or map SBKM Decisions and Rules to native DMN decision models and decision logic. |
| Software Design Models | Map business knowledge to one or more software design views, including domain, data, API, and architecture models. |

These are examples of possible mappings, not mandatory one-to-one correspondences. SBKM does not redefine DDD, Gherkin, BPMN, DMN, or other external specifications.

### 7.4 Cross-Model Evolution

When a business knowledge element changes, SBKM may use Mapping and Traceability relationships to identify external artifacts that may require review. SBKM does not assume that an external artifact has been updated merely because it is linked, nor does it automatically synchronize or validate the artifact unless a separately specified integration provides that capability.

The detailed reference, mapping, traceability, and consistency contracts are planned for the Engineering Interoperability Specification.

## 8. Specification Structure

The planned SBKM specification is modular. Each component specification will define the normative requirements for its respective area. The table below describes the intended specification set, not a claim that all documents have been published.

### 8.0 Specification publication status

At the time of this Public Preview Draft, only the Overview document is present as a specification document. The remaining entries are planned work items. The Architecture Baseline records design decisions, but it is not a substitute for normative component specifications.

| Specification | Publication status |
|---|---|
| Overview | Public Preview Draft |
| Core Metamodel | Planned |
| Business Knowledge Model | Planned |
| Repository | Planned |
| Semantic Evolution | Planned |
| Engineering Interoperability | Planned |
| Serialization and Exchange | Planned |
| Conformance | Planned |

| Document | Responsibility |
|---|---|
| **Overview** | Introduces SBKM purpose, scope, principles, architecture, and specification organization. |
| **Core Metamodel Specification** | Defines Element, Type, Relation, identity, expression representation, and core structural constraints. |
| **Business Knowledge Model Specification** | Defines the standard business knowledge types and their semantic contracts. |
| **Repository Specification** | Defines Repository identity, Manifest, organization, discovery, and reference behavior. |
| **Semantic Evolution Specification** | Defines Snapshot, Diff, Impact Analysis, Evolution Validation, and Evolution Assessment. |
| **Engineering Interoperability Specification** | Defines external references, Semantic Mapping, Traceability, and consistency-related contracts. |
| **Serialization and Exchange Specification** | Defines the normative serialized representation, encoding, schema, and exchange rules. |
| **Conformance Specification** | Defines conformance claims, required tests, and the basis for implementation compatibility statements. |

The Overview is informative. Where a detailed component specification defines a normative requirement, that component specification is authoritative for the requirement.

### 8.1 Normative Language

Normative requirements in SBKM component specifications use the key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY**. These words are to be interpreted as requirement levels, not as ordinary prose emphasis.

The Overview does not establish additional normative requirements beyond describing the intended architecture and scope.

### 8.2 Specification, Schema, and Runtime

The project separates three artifacts:

- **Specification:** defines concepts, semantics, constraints, and required behavior.
- **Schemas:** provide machine-readable validation of the parts of the serialization format that can be expressed structurally.
- **Reference Runtime:** demonstrates one implementation of the specification.

A schema cannot, by itself, prove all semantic, evolution, or interoperability properties. Conformance therefore requires appropriate structural and behavioral tests, not schema validation alone.

## 9. Versioning and Compatibility

SBKM distinguishes several version dimensions:

- **Specification Version:** version of the overall published specification.
- **Metamodel Version:** version of the metamodel contract used by a Repository.
- **Serialization or Schema Version:** version of the serialized representation and its machine-readable schema.
- **Repository Version:** version or release identifier assigned to a Repository state.
- **Element Revision or History:** the evolution history of an individual knowledge element, where supported by the repository and version-control mechanism.
- **Runtime Version:** version of a particular implementation.

These version dimensions are related but are not interchangeable. In particular, a prototype's existing schema version must not be assumed to be the published Specification Version.

The detailed compatibility and migration rules remain to be specified. The exact versioning policy for SBKM v0.1 is an open specification task for the Serialization and Conformance specifications.

## 10. Conformance and Implementations

SBKM is intended to support independent implementations in different programming languages and architectures.

An implementation may support only a declared subset of the overall specification. It must not claim conformance to capabilities it does not implement or validate. Conformance claims should identify the specification version and the relevant capability areas.

The architecture proposes conformance levels for Core, Repository, and Evolution capabilities, with Interoperability capabilities declared separately. The final conformance classes, mandatory test cases, and declaration format are defined by the Conformance Specification; they are not finalized by this Overview draft.

The Python Runtime in this repository is a reference prototype. It demonstrates parts of metamodel validation, repository validation, deterministic semantic comparison, direct impact candidate analysis, and evolution validation. It is not yet a fully conformant implementation of the planned SBKM v0.1 specification. See `docs/implementation-status.md` for the current implementation status and known limitations.

## 11. Extension and Future Development

SBKM is designed to have a small stable core and an extensible ecosystem. Potential future extensions include:

- interoperability profiles for particular engineering methods and artifact formats;
- richer Semantic Mapping and Traceability metadata;
- cross-Repository references and dependency versioning;
- additional expression languages and validation profiles;
- deeper impact propagation and more comprehensive evolution evidence;
- optional AI-assisted analysis, clearly distinguished from deterministic conformance behavior.

These possibilities are not automatically part of SBKM v0.1. Each extension should be justified by concrete use cases, specified independently where appropriate, and reviewed against the project's complexity budget.

## 12. Related Project Documents

- [Architecture Baseline](../../docs/architecture-baseline.md) — records the reviewed architectural decisions and open design questions.
- [Implementation Status](../../docs/implementation-status.md) — records the current reference prototype's implemented, partial, and unimplemented capabilities.
- [Project README](../../README.md) — provides the repository entry point and quick-start information.

---

## Appendix A. Terminology at a Glance

| Term | Short definition |
|---|---|
| Business Knowledge Model (BKM) | An implementation-independent model of enterprise business knowledge. |
| Software Design Model (SDM) | A model describing how software systems represent and support business knowledge. |
| Element | An independently identifiable unit of business knowledge. |
| Type | A classification and structural contract for Elements or Relations. |
| Relation | An independently identifiable semantic relationship between Elements. |
| Expression | A language-tagged representation attached to an Element or Relation where applicable. |
| Repository | A versioned workspace for managing business knowledge models and associated artifacts. |
| Module | A logical organization and reuse construct within a Repository. |
| Context | A semantic scope in which business knowledge applies. |
| Semantic Snapshot | A representation of a parsed knowledge state. |
| Semantic Diff | A deterministic comparison between knowledge states. |
| Impact Analysis | Identification of potential impact candidates caused by a change. |
| Semantic Mapping | An explicit statement of a semantic relationship between different models. |
| Traceability | Records of origin, rationale, derivation, verification, impact, or evidence across artifacts. |

## Appendix B. Status of This Document

This document is a Public Preview Draft. It records the current architectural direction but is not a complete standard and does not establish implementation conformance. The component specifications listed in Section 8 remain planned work. Frozen architecture decisions may guide those specifications, while provisional topics remain open until resolved in the relevant normative document.
