# Contributing to SBKM

Thank you for your interest in SBKM. The project is in an early public-preview stage, and feedback on the specification boundaries is especially valuable.

## Good first contributions

- Clarify a business-knowledge modeling use case.
- Identify ambiguity or inconsistency in the Overview.
- Propose a focused improvement to an example.
- Add or improve tests for existing prototype behavior.
- Discuss a proposed specification requirement before implementing it.

## Design principles for contributions

1. Keep the specification independent of any particular runtime or programming language.
2. Preserve the distinction between Business Knowledge Models and Software Design Models.
3. Prefer explicit identity and semantic relationships.
4. Keep the core metamodel small; justify every additional core construct.
5. Distinguish deterministic validation from heuristic or AI-assisted analysis.
6. Do not describe planned or partial capabilities as implemented or normative.

## Changes to the specification

For substantial changes, please open an issue or discussion before submitting a pull request. Explain the use case, proposed semantics, compatibility implications, and why the change belongs in the core specification rather than an extension or implementation.

## Changes to the Python prototype

- Add or update automated tests for behavior changes.
- Run `python -m pytest -q` from the repository root.
- Update `docs/implementation-status.md` when implementation capabilities or limitations change.
- Keep runtime behavior aligned with published specifications; where the specification is not yet defined, identify the behavior as provisional prototype behavior.

## Pull requests

Please keep pull requests focused and include:

- the problem being addressed;
- the intended behavior or semantic change;
- tests or review evidence;
- documentation updates where relevant.

A passing test suite demonstrates prototype test success only; it does not establish SBKM specification conformance.
