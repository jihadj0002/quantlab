# Architecture Rules

These rules are contractual. Breaking one requires an explicit decision recorded here.

| Rule | Explanation |
|---|---|
| AR-01 | Engines must not import Django models. |
| AR-02 | Engines must not import Django views. |
| AR-03 | Engines must not know about financial assets. |
| AR-04 | All engine operations have defined input/output contracts. |
| AR-05 | Application services coordinate engine execution. |
| AR-06 | Dataset access is handled through dataset services. |
| AR-07 | Provider-specific logic stays inside integration adapters. |
| AR-08 | Finance-specific rules stay inside the finance domain. |
| AR-09 | Mathematical results must be reproducible. |
| AR-10 | Frontend code must not contain mathematical business logic. |
| AR-11 | Experiments must reference dataset and engine versions. |
| AR-12 | New domains must be able to reuse existing engines. |
| AR-13 | Long-running computations must have execution controls. |
| AR-14 | All formula execution must use a restricted parser. |
| AR-15 | Real trading execution remains a separate, explicitly enabled capability. |

## Enforcement

- **AR-01/02/03/12:** an import-guard test (`tests/security/`) fails the suite if any module under
  `engines/` imports `django`, `apps`, `domains` or `integrations`.
- **AR-14:** the restricted parser has a blocking security test suite.
- **AR-09/11:** experiments store dataset id + version + artifact checksum, engine name + version,
  normalized parameters, and a reproducibility hash.
- **AR-10:** templates receive view models only; chart figures are built server-side.

## The guiding rule

The mathematics layer must never know it is being used for trading. Engines accept generic
numerical data and return structured results. Finance is only a consumer of the platform.
