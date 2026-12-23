# Evolution Case: Product Code Uniqueness Scope

## Business change

The uniqueness scope of a product code changes from:

`(enterprise_id, code)`

to:

`(enterprise_id, management_scope_id, code)`

Within one enterprise, the same code may now be reused by different product-management scopes, but it must remain unique inside one scope.

## Identity decision

The business rule keeps the same stable ID: `rule.product-code-unique`.
Its meaning and executable expression change, but it remains the same governed business rule rather than being deleted and recreated.

The rule explicitly governs `product` and `product.code`.

## Expected behavior change

| Dataset | Before | After |
|---|---|---|
| Same enterprise + same code + different management scopes | Reject | Allow |
| Same enterprise + same code + same management scope | Reject | Reject |
| Different enterprises + same code | Allow | Allow |

## Run the case

From the project root:

```bash
python -m sbkm validate-repo examples/evolution/product-code-scope/before
python -m sbkm validate-repo examples/evolution/product-code-scope/after
python -m sbkm diff examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
python -m sbkm impact examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
python -m sbkm evolve-validate examples/evolution/product-code-scope/before examples/evolution/product-code-scope/after
```

The `before` and `after` repositories deliberately share the same Repository ID. Their repository release labels differ.

## Expected downstream review

The business change suggests reviewing at least:

- product-code uniqueness requirements;
- BDD scenarios for code reuse across management scopes;
- database uniqueness constraints or indexes;
- API/import validation that enforces uniqueness;
- reports or integrations that assume enterprise-wide uniqueness.

These are review expectations, not claims that the current Runtime can parse or validate external BDD, database, API, or CI artifacts. Current Impact Analysis only discovers explicit links represented in the SBKM Repository.
