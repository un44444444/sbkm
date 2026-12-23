# Public Release Readiness

**Target:** first public GitHub preview  
**Assessment date:** 2026-12-23  
**Status:** Public-preview package prepared; final maintainer and GitHub publication checks remain

## Review outcome

The SBKM Overview has been reviewed against the Architecture Baseline, Implementation Status, and the current Python prototype package.

The review found the overall positioning and architecture coherent. The Overview was revised to:

- identify the document as a Public Preview Draft;
- avoid implying that the full SBKM v0.1 component specification set is already complete;
- distinguish the current design baseline from published normative requirements;
- add a BKM → SDM → Implementation lifecycle diagram;
- publish a status table for the planned specification set;
- state clearly that the Runtime prototype is not a conformant SBKM implementation.

## Release checklist

### Required before creating a public GitHub repository

- [x] Select and add Apache-2.0 as the unified license for specification documents, documentation, examples, and source code (subject to any explicitly stated third-party notices).
- [ ] Confirm repository name, owner/organization, and public description.
- [ ] Confirm contributor copyright attribution and third-party content provenance before publication.
- [ ] Review author/contributor attribution and ensure all included content can be published.
- [ ] Confirm the public-preview status and version labels in README and Overview.

### Recommended for the first public preview

- [x] Add a clear project README and navigation links.
- [x] Separate specification documents from architecture and implementation documentation.
- [x] Preserve the current runtime guide rather than making it the project front page.
- [x] Add a specification index with explicit publication states.
- [x] Add contribution guidance.
- [x] Add Python test workflow for GitHub Actions.
- [x] Add Python/build/editor artifacts to `.gitignore`.
- [x] Run the existing automated test suite.
- [ ] Review the initial GitHub repository settings, issue templates, and discussion policy.

## Validation performed

- `python -m pytest -q`: 30 tests passed.
- `python -m unittest discover -s tests -v`: 30 tests passed.
- Internal Markdown links: checked in the packaged repository.

These results validate the current prototype tests and repository documentation only. They do not establish conformance to the planned SBKM specification.

## Known release limitations

- Only the Overview exists as a specification document; all component specifications remain planned.
- The Runtime is a prototype with documented partial and missing capabilities.
- Conformance classes and normative test suites have not yet been defined.
