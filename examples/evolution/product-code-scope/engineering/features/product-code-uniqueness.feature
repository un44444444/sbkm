@sbkm-rule:rule.product-code-unique
Feature: Product code uniqueness within a management scope

  Scenario: Reuse a product code in another management scope
    Given enterprise "A" has product code "P001" in management scope "retail"
    When a product with code "P001" is registered in management scope "wholesale"
    Then the product registration is accepted

  Scenario: Reject a duplicate product code in the same management scope
    Given enterprise "A" has product code "P001" in management scope "retail"
    When another product with code "P001" is registered in management scope "retail"
    Then the product registration is rejected
