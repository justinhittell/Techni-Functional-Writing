---
kind: Functional document
title: Workflow Workbook
Status: Draft for review
Author: Justin Hittell
Date: December 24, 2026
Requested by: Justin Hittell
---

## Summary

Workflow Workbook turns an Oracle export of approval workflows into an Excel workbook. Each workflow gets its own sheet showing who is asked to approve, in what order, and under what conditions.

The tool only reads an exported file. It does not connect to Oracle and cannot change an approval rule.

**Why it is needed:** A lot of manual work goes into documenting rules and can be prone to inaccuracies. This can be automated and is consistently accurate

## Scope and data handling

**Not included:** changing approval rules, comparing two exports, and judging whether a rule is correct.

**Confidential content:** a workbook can contain names, email addresses and role names from the Oracle setup. Store and share it as you would the export itself.

## Requirements

<!-- table: widths=9.3,78.4,12.3 -->
| ID | Requirement | Test |
|---|---|---|
| FR-1 | Create one workbook for each Oracle export file in the Input folder. | TS-1 |
| FR-2 | Give each workflow its own sheet, if the export log marks it as changed and it has approval steps. | TS-2 |
| FR-3 | List every included workflow in a table of contents, with a link to its sheet. | TS-3 |
| FR-4 | Show each approval step: who is asked, whether a response is required or it is only a notice (FYI), and when the rule applies. | TS-4 |
| FR-5 | Show each workflow’s settings, including priority, outcomes, reminders and who is told about errors. | TS-5 |
| FR-6 | Label a step “Unresolved ruleset” when its rules are missing from the export, instead of leaving the step out. | TS-6 |
| FR-7 | Never overwrite an earlier workbook. New ones are numbered. | TS-7 |

<!-- pagebreak -->
## Process

A user exports the workflows from Oracle, drops the file into a folder, and runs the tool.

```flow
Export | Download the approval workflows from Oracle SOA Composer
Drop in | Put the export file in the Input folder
Run | Start the launcher. It reads the file and builds the workbook
Review | Open the workbook from the Output folder
```

## Workbook contents

The first sheet is a table of contents with a link to every workflow. Each workflow sheet lists its approval steps on the right and its general settings, such as priority, possible outcomes and reminders, on the left.

*This example uses made-up data and shows 6 of the 15 columns in the approval table.*

<!-- table: widths=15.4,16,12.8,19.3,16.9,19.5 plain size=9 -->
| Stage | Participant | Response Type | Action Type | Starting Participant | Condition Summary |
|---|---|---|---|---|---|
| Manager review | Line manager | Required | Management Hierarchy | Manager | Always applies |
| Finance review | Finance approver | Required | User | Finance approval group | (increasePercent > 10) |
| Notification | HR FYI | FYI | User | HR operations group | Always applies |

Conditions keep Oracle’s own field names, so some may need explaining.

## Key decisions

These decisions are reflected in the current tool. The original reasons were not recorded. [[Add the reason for each where you know it]]

<!-- table: widths=9.3,40.1,50.6 -->
| ID | Decision | Impact |
|---|---|---|
| D-1 | Work from an export file, not a live connection. | No Oracle access is needed to read the workbook, but it is only as current as the export. |
| D-2 | Include only workflows the export log marks as changed. | The workbook may not cover every workflow in Oracle. |
| D-3 | Deliver the result in Excel. | Users can filter, comment on and share the workbook. Edits to it do not reach Oracle. |
| D-4 | Keep every earlier workbook. | Past results stay available. Someone has to clear out old files. |

## Test scenarios

Run on December 24, 2026 with made-up export files, on a Mac.

<!-- table: widths=9.1,38.1,39.5,13.4 -->
| ID | Scenario | Expected result | Result |
|---|---|---|---|
| TS-1 | Run the tool with two export files in the Input folder. | Two workbooks are created. | Passed |
| TS-2 | Run an export that includes an unchanged workflow and one with no approval steps. | Neither workflow gets a sheet. All others do. | Passed |
| TS-3 | Check the table of contents against the sheets. | Every workflow sheet is listed, and each link points to the right sheet. | Passed |
| TS-4 | Run a workflow with a required step, an FYI step and a condition. | The approver, response type and condition match the export. | Passed |
| TS-5 | Run a workflow with known settings. | Priority, outcomes and reminder setting match the export. | Passed |
| TS-6 | Run a workflow whose rule set is missing. | The step appears and is labeled “Unresolved ruleset”. | Passed |
| TS-7 | Run the same export twice. | A second, numbered workbook is created. The first is unchanged. | Passed |
| TS-8 | Run a workflow with one inactive rule. | The inactive rule is hidden or labeled. | Known limit |
| TS-9 | Place an unreadable file between two valid exports. | Both valid exports are processed. | Known limit |

## Known limits

<!-- table: widths=34,66 -->
| Limit | Impact |
|---|---|
| Inactive rules look active | Rules switched off in Oracle appear in the workbook with nothing to mark them. Check Oracle before relying on a rule. |
| Long text is cut off | Very long conditions and approver lists end with “…”. The full text is only in Oracle. |
| Some workflows are left out | Workflows that are unchanged or have no approval steps are skipped, and the workbook does not say so. |
| One bad file stops the run | If a file cannot be read, the tool stops and does not process the files after it. |

## Open questions

<!-- table: widths=9.3,63,27.8 -->
| ID | Question | Owner |
|---|---|---|
| OQ-1 | Should inactive rules be hidden, or shown and labeled? | [[functional approver]] |
| OQ-2 | Should the workbook list the workflows it left out? | [[functional approver]] |
| OQ-3 | Who may receive a workbook, and where should it be stored? | [[name]] |

## Sign-off

<!-- table: widths=27.8,31.5,25.3,15.4 plain tall -->
| Role | Name | Signature | Date |
|---|---|---|---|
| Functional approver | [[name]] |  |  |
| Author | Justin Hittell |  |  |
