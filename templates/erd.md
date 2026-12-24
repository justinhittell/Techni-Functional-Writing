---
kind: Engineering requirements document
title: [[name]]
Status: Draft for review
Author: [[name]]
Date: [[date]]
Requested by: [[name]]
Related: [[functional document]]
Version documented: [[release or commit]]
---

## Summary

[[What it reads, what it does and what it produces.]]

## Goals

- [[goal]]

## Non-goals

- [[what it deliberately does not do]]

## Design overview

[[Where it runs and what it connects to.]]

```flow
group: [[name]]
[[Source]] | [[what comes in]]
* [[Stage]] | [[what it does]]
* [[Stage]] | [[what it does]]
[[Result]] | [[what comes out]]
```

<!-- table: widths=15,85 -->
| Stage | What happens |
|---|---|
| [[Stage]] | [[one sentence]] |

## Field mapping

[[Which objects the fields come from. Source fields use their exact names.]]

<!-- table: widths=24,30,46 -->
| Object | Location | What it holds |
|---|---|---|
| [[object]] | [[file, table or service]] | [[contents]] |

### [[Group of fields]]

<!-- table: widths=36,18,46 -->
| Field | Object | Source field |
|---|---|---|
| [[output field]] | [[object]] | [[exact name, or how it is derived]] |

## Key decisions

<!-- table: widths=8,29,33,30 -->
| ID | Decision | Reason | Impact |
|---|---|---|---|
| D-1 | [[what was decided]] | [[why, if known]] | [[effect]] |

## Error handling

<!-- table: widths=30,42,28 -->
| Situation | What the tool does | User action |
|---|---|---|
| [[situation]] | [[behavior, tested]] | [[what to do]] |

## Security and data

- [[access, credentials, sensitive data, where it is stored]]

## Setup and support

<!-- table: widths=24,76 -->
|  |  |
|---|---|
| Software needed | [[list]] |
| To run it | [[steps]] |
| Support owner | [[name or team]] |
| Code location | [[location]] |

## Known limits

<!-- table: widths=34,66 -->
| Limit | Impact |
|---|---|
| [[limit]] | [[effect and what to do]] |

## Test scenarios

Run on [[date]] with [[made-up or real]] data.

<!-- table: widths=9,38,39,14 -->
| ID | Scenario | Expected result | Result |
|---|---|---|---|
| TS-1 | [[what is done]] | [[what should happen]] | Not run |

## Traceability

<!-- table: widths=9,52,23,16 -->
| ID | Requirement | Design stage | Test |
|---|---|---|---|
| FR-1 | [[short name from the functional document]] | [[stage]] | TS-1 |

## Open questions

<!-- table: widths=9,63,28 -->
| ID | Question | Owner |
|---|---|---|
| OQ-1 | [[question]] | [[name]] |

## Sign-off

<!-- table: widths=28,31,25,16 plain tall -->
| Role | Name | Signature | Date |
|---|---|---|---|
| Functional approver | [[name]] |  |  |
| Author | [[name]] |  |  |
