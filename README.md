# Structured Business Knowledge Model (SBKM)

**An open, implementation-independent specification for enterprise business knowledge.**

SBKM is a Specification First project. Its goal is to define a stable semantic layer for structuring, identifying, relating, validating, and evolving business knowledge independently of particular software systems and implementation technologies.

> **Project status: Public Preview.** The Overview is an informative draft, not a complete normative standard. Most component specifications are planned work. The Python code in this repository is an engineering prototype and is not yet a fully conformant SBKM implementation.

## Start here

1. [SBKM Specification Overview](spec/overview/overview.md) — purpose, scope, principles, conceptual architecture, and specification roadmap.
2. [Architecture Baseline](docs/architecture-baseline.md) — reviewed architecture decisions and open design topics.
3. [Implementation Status](docs/implementation-status.md) — implemented, partial, and not-yet-implemented prototype capabilities.
4. [Runtime Prototype Guide](docs/runtime-prototype.md) — installation, commands, examples, and current file-format details.

## The central separation

SBKM distinguishes business knowledge from the software designs and implementations that realize it:

- **Business Knowledge Model (BKM):** describes business concepts, facts, rules, processes, decisions, needs, requirements, and their context.
- **Software Design Model (SDM):** describes how one or more software systems represent and support that business knowledge.
- **Implementation:** realizes the software design through code, data stores, APIs, infrastructure, and operational systems.

SBKM connects these models through explicit semantic mappings and traceability. It does not require them to share one metamodel or lifecycle.

## Repository layout

```text
sbkm/
├── spec/                  # Public specification documents
│   ├── README.md          # Specification set and publication status
│   └── overview/          # Informative specification overview
├── docs/                  # Architecture, implementation, and project documentation
├── sbkm/                  # Python reference prototype
├── tests/                 # Automated tests for the prototype
├── examples/              # Business knowledge and evolution examples
├── .github/workflows/     # Continuous integration
├── README.md
├── CONTRIBUTING.md
├── requirements.txt
└── .gitignore
```

## Prototype quick start

The prototype requires Python 3.10+ and PyYAML 6.x.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python -m sbkm validate-all examples
python -m pytest -q
```

For the complete command reference and known limitations, see [Runtime Prototype Guide](docs/runtime-prototype.md).

## Design and implementation status

The project deliberately separates three kinds of maturity:

- **Specification maturity:** whether a concept or requirement has been agreed and specified.
- **Implementation maturity:** whether the prototype or another implementation supports it.
- **Conformance maturity:** whether an implementation has been tested against published normative requirements.

These dimensions must not be conflated. Passing the prototype's tests does not establish conformance to the planned SBKM specification.

## Contributing

Early feedback on the Overview, architecture boundaries, use cases, and specification priorities is welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.

## License

The SBKM repository, including its specification documents, documentation, examples, and source code, is licensed under the [Apache License, Version 2.0](LICENSE), unless a file or third-party component explicitly states otherwise.
