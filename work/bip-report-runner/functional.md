---
kind: Functional document
title: BIP Report Runner
Status: Draft for review
Author: Justin Hittell
Date: December 24, 2026
Requested by: [[name and team]]
---

## Summary

BIP Report Runner runs Oracle BI Publisher reports without anyone signing in to Oracle and clicking through the screens. A person or an AI agent asks for an approved report by its short name, and the data comes back in a standard format.

It can also publish a new report to Oracle and run it straight away. It does not design reports or change employee, payroll or setup data.

**Why it is needed:** Running an existing report meant signing in to Oracle and navigating to it by hand, or rebuilding its logic in code.

## Scope and data handling

**Not included:** designing reports, scheduling them, combining several reports, and running reports under each user's own Oracle access.

**Confidential content:** results can contain employee and payroll data. They go to whoever ran the command, so treat them as you would the report itself.

**Access:** every request uses one shared Oracle account. Anyone who can run the tool sees whatever that account can see.

## Requirements

<!-- table: widths=9,78,13 -->
| ID | Requirement | Test |
|---|---|---|
| FR-1 | List the approved reports with their descriptions, formats and accepted parameters. | TS-1 |
| FR-2 | Run an approved report by its short name and return the result. | TS-2 |
| FR-3 | Refuse to run a report by short name if it is not on the approved list. | TS-3 |
| FR-4 | Reject missing or unexpected parameters before contacting Oracle. | TS-4 |
| FR-5 | Return CSV reports as rows, with values kept exactly as Oracle sent them. | TS-5 |
| FR-6 | Publish a new report and its data model to Oracle, then run it. | TS-6 |
| FR-7 | Return every failure as a message with a code and a description. | TS-7 |
| FR-8 | Let a user browse Oracle's report folders without being able to change them. | TS-8 |

## Process

There are two ways to run a report. Most requests use the approved list.

### Run an approved report

```flow
Ask | Give the report's short name and any parameters
Check | The tool checks the approved list and the parameters
Run | Oracle runs the report
Receive | The data or a clear error comes back
```

### Publish and run a new report

```flow
Provide | Give the report file and its data model file
Publish | The tool places both in an Oracle folder
Run | Oracle runs the new report
Receive | The data or a clear error comes back
```

## Approved reports

These five are on the list in the version documented.

<!-- table: widths=34,42,10,14 -->
| Short name | What it returns | Format | Parameters |
|---|---|---|---|
| absence_plan_lookup | Absence plans by status and date | CSV | 2 optional |
| core-hr-departments | Departments audit | Excel | None |
| payroll_elements_config_report | Payroll elements configuration | Excel | None |
| per_jobs_f_basic_report | Jobs | Excel | None |
| worker_snapshot | One worker's details by person number | CSV | 1 required, 1 optional |

## Result example

*This example uses made-up data. Column names depend on the report.*

<!-- table: widths=33,34,33 plain -->
| PERSON_NUMBER | DEPARTMENT | START_DATE |
|---|---|---|
| 00042 | Finance | 2024-01-15 |
| 00043 | Tax, Legal | 2023-07-01 |

## Key decisions

<!-- table: widths=8,29,33,30 -->
| ID | Decision | Reason | Impact |
|---|---|---|---|
| D-1 | Run reports from an approved list, by short name. | Keeps control over what can be run. An agent cannot make up a report. | Someone has to maintain the list. |
| D-2 | Use one shared Oracle account. | Keeps sign-in simple and managed in one place. | Oracle does not see who asked for a report. |
| D-3 | Check parameters before calling Oracle. | Errors are clearer than Oracle's own. | New parameters must be added to the list first. |
| D-4 | Allow new reports to be published and run without being on the list. | Lets a newly built report be tested without a permanent entry. | This route bypasses D-1. |

## Test scenarios

Run on December 24, 2026 on a Mac, against a stand-in for Oracle with made-up data. Nothing was run against a real Oracle environment.

<!-- table: widths=9,38,39,14 -->
| ID | Scenario | Expected result | Result |
|---|---|---|---|
| TS-1 | Ask for the list of reports. | All five appear with format and parameters. | Passed |
| TS-2 | Run reports in each format: CSV, Excel, PDF, XML and JSON. | Each result comes back. | Passed |
| TS-3 | Ask for a report that is not on the list. | It is refused and Oracle is not contacted. | Passed |
| TS-4 | Leave out a required parameter, then add an unknown one. | Both are refused, naming the parameter. | Passed |
| TS-5 | Run a CSV report with leading zeros and a comma inside a value. | Both values are unchanged. | Passed |
| TS-6 | Publish a new report and data model, then run it. | Both are placed in Oracle, linked together, and the result comes back. | Passed |
| TS-7 | Use a wrong password, an unreachable address, a missing report and a malformed result. | Each returns its own code and message. | Passed |
| TS-8 | Browse a folder, then try to send a change. | The folder is listed and the change is refused. | Passed |
| TS-9 | Publish a packaged report a second time under the same name. | The report is replaced. | Known limit |
| TS-10 | Run a report that takes 33 seconds. | The result comes back. | Known limit |
| TS-11 | Run each approved report in the real Oracle environment. | Each returns its data. | Not run |

## Known limits

<!-- table: widths=34,66 -->
| Limit | Impact |
|---|---|
| Two approved reports may not exist | Project notes from June 10, 2026 say the jobs report and an earlier departments entry were not found in Oracle. Confirm all five before relying on the list. |
| Publishing is not restricted | Anyone who can run the tool can publish and run any report the shared account allows, in any folder it can write to. |
| No record of use | The tool does not log who ran which report, or when. |
| Excel and PDF are not saved as files | They come back as encoded text that another program has to turn into a file. |
| Slow reports fail | The tool stops waiting if Oracle does not respond for 30 seconds. |
| Packaged reports cannot be replaced | Publishing one again needs a new name, or the old one has to be removed in Oracle first. |

## Open questions

<!-- table: widths=9,63,28 -->
| ID | Question | Owner |
|---|---|---|
| OQ-1 | Who approves additions to the report list? | [[name]] |
| OQ-2 | Who may publish new reports, and to which folders? | [[name]] |
| OQ-3 | What should the shared account be able to see? | [[name]] |
| OQ-4 | Is a record of who ran each report required? | [[name]] |
| OQ-5 | Which of the five approved reports are still needed? | [[name]] |

## Sign-off

<!-- table: widths=28,31,25,16 plain tall -->
| Role | Name | Signature | Date |
|---|---|---|---|
| Functional approver | [[name]] |  |  |
| Author | Justin Hittell |  |  |
