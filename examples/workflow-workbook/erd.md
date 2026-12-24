---
kind: Engineering requirements document
title: Workflow Workbook
Status: Draft for review
Author: Justin Hittell
Date: December 24, 2026
Requested by: Justin Hittell
Related: Functional document v2
Tool version: Repository commit 9245802
---

## Summary

Workflow Workbook reads an approval workflow export from Oracle SOA Composer and produces an Excel workbook with one sheet per workflow.

## Goals

- Show who is asked to approve, in what order, and under what conditions.
- Use Oracle’s own export as the only source.
- Produce the same content each time the same export is run.

## Non-goals

- Changing approval rules in Oracle.
- Comparing one export with another.
- Judging whether a rule is correct.

## Design overview

The tool runs on the user’s computer in three stages, with no connection to Oracle.

```flow
group: Workflow Workbook
Oracle export | File downloaded from SOA Composer
* Read | Open the file and find changed workflows
* Interpret | Turn steps and rules into plain rows
* Build | Create the sheets and links
Excel workbook | Saved in the Output folder
```

<!-- table: widths=15.4,84.6 -->
| Stage | What happens |
|---|---|
| Read | Opens each export in the Input folder and uses its log to find workflows marked as changed. |
| Interpret | Reads each workflow’s settings, approval steps and rules, and matches each step to its rules. |
| Build | Creates the table of contents and one sheet per workflow, then saves under a name that is not already in use. |

## Rule interpretation

These rules decide how Oracle’s setup appears in the workbook.

<!-- table: widths=23.7,76.3 -->
| Item | How it is shown |
|---|---|
| Approver from the management chain | “Management Hierarchy”, with the starting participant, top participant and number of levels when the export has them. |
| Named user, group or role | “User”, with the names from the export. |
| Representative | “Representative”, when the rule looks up all representatives. |
| Automatic response | “Self Auto Approve” or similar, when the rule has an automatic action switched on. |
| Condition | Rewritten as a short expression, such as (increasePercent > 10). Parts are joined with AND or OR, and AND is used if the export does not say. |
| No condition | “Always applies”. |
| FYI or Required | FYI if Oracle defines the step that way or “FYI” appears in its name or rule set name. Otherwise Required. |
| Missing rule set | “Unresolved ruleset”, so the step stays visible. |

## Field mapping

Each workbook field comes from one of two objects in the Oracle export. Source fields use the names found in the export files.

<!-- table: widths=23.7,29.8,46.5 -->
| Object | File in the export | What it holds |
|---|---|---|
| Human task | .task file, one or more per workflow | Workflow settings, stages, steps and routing |
| Rule dictionary | .rules files under oracle/rules | Rule sets, conditions and approver actions |

### Workflow settings

<!-- table: widths=36,17.5,46.5 -->
| Workbook field | Object | Source field |
|---|---|---|
| Workflow (sheet name) | Rule dictionary | Name. Uses the human task name if no rule set applies |
| Task Name | Human task | name |
| Category | Human task | workflowConfiguration / category |
| Package Name | Human task | packageName. Shown as Product in the table of contents |
| Priority | Human task | priority |
| Early Completion Outcome | Human task | globalConfiguration / earlyCompletion / outcome |
| Outcomes | Human task | workflowConfiguration / outcomes |
| Hide task creator | Human task | hideCreator |
| Reviewers | Human task | Derived from steps or rule sets with “reviewer” in the name |
| Task Owner | Human task | globalConfiguration / taskOwner |
| Error assignees | Human task | onErrorParticipant |
| Make notification actionable | Human task | notification / actionable |
| Don’t send multiple notifications for the same human task event | Human task | notification / oneNotificationPerUserPerAction |
| Enable Reminder | Human task | notification / reminder. True if present |
| Allow all participants to route task to other participants | Human task | participants / isAdhocRoutingSupported |
| Allow participants to edit future participants | Human task | workflowConfiguration / allowParticipantsEditParticipants |
| Allow initiator to add participants | Human task | workflowConfiguration / allowInitiatorEditParticipants |
| Enable Auto Claim | Human task | workflowConfiguration / enableAutoClaim |
| Task Aggregation | Human task | globalConfiguration / aggregation |

### Approval table

Steps with approvers set directly on the human task have no rule. Their action type, participants, levels and condition come from supervisory or resource on the step.

<!-- table: widths=36,17.5,46.5 -->
| Workbook field | Object | Source field |
|---|---|---|
| Stage | Human task | stage / displayName, or name |
| Participant | Human task | Step displayName, or name |
| Response Type | Human task | Derived. See Rule interpretation |
| Participant Type | Human task | Step type, such as sequentialParticipant |
| Routing Source | Human task | Derived. Rule set, or set directly on the step |
| Ruleset | Human task | list / ruleset / name |
| Rule Name | Rule dictionary | RuleSet / Rule / Name |
| Action Type | Rule dictionary | Rule / Action / Target |
| Starting Participant | Rule dictionary | Action parameter startingPoint, or users, groups, approles |
| Top Participant | Rule dictionary | Action parameter uptoApprover |
| Number of Levels | Rule dictionary | Action parameter levels |
| Ignore Participant | Human task | Step moveForwardOnExpiry, or the workflow’s globalMoveForwardOnExpiry |
| Maximum for this assignee to complete the task | Human task | globalConfiguration / expirationDuration |
| Specify skip rule | Human task | skipUserAsApprover |
| Condition Summary | Rule dictionary | Rule / SimpleTest |

## Key decisions

D-1 to D-4 also appear in the functional document. The original reasons and alternatives were not recorded. [[Add them where you know them]]

<!-- table: widths=8.2,40.1,51.6 -->
| ID | Decision | Impact |
|---|---|---|
| D-1 | Work from an export file, not a live connection. | No Oracle sign-in is needed to run the tool. The workbook is only as current as the export. |
| D-2 | Include only workflows the export log marks as changed. | The workbook may not cover every workflow in Oracle. |
| D-3 | Deliver the result in Excel. | Users can filter, comment on and share the workbook. Edits to it do not reach Oracle. |
| D-4 | Keep every earlier workbook. | Past results stay available. Someone has to clear out old files. |
| D-5 | Interpret rules with fixed logic, not AI. | Results are repeatable and can be traced to the code. A rule format the tool does not know needs a code change. |
| D-6 | Keep steps whose rules are missing, and label them. | Gaps in an export are visible to the reader. |
| D-7 | Package the Excel-building component with the tool. | Users do not install it separately. The tool depends on that packaged copy. |

## Error handling

<!-- table: widths=29.8,42.4,27.8 -->
| Situation | What the tool does | User action |
|---|---|---|
| Input folder is empty | Stops with a message. No workbook is created. | Add an export file. |
| File cannot be read | Stops with an error. Files after it are not processed. | Remove the file and run again. |
| Export has no log | Stops with an error naming the file. | Export again from Oracle. |
| No changed workflows | Reports that none were found. No workbook is created for that export. | Check the export. |
| Changed workflow is missing from the export | Leaves it out without a message. | Compare the workbook with the export log. |
| Rule set is missing | Shows the step as “Unresolved ruleset”. | Check the rule in Oracle. |

## Security and data

- The tool does not ask for or store passwords.
- Exports and workbooks stay on the user’s computer unless someone shares them.
- Both can contain names, email addresses and role names, and should be handled as confidential.
- On a Mac, the first run may download a component needed to build the workbook.

## Setup and support

<!-- table: widths=23.7,76.3 -->
|  |  |
|---|---|
| Software needed | Python 3 and Node.js. |
| To run it | Place the export in the Input folder and open the launcher. The workbook appears in the Output folder. |
| Support owner | [[name or team]] |
| Code location | [[where the business should expect to find it]] |

## Known limits

<!-- table: widths=34,66 -->
| Limit | Impact |
|---|---|
| Inactive rules look active | Rules switched off in Oracle appear with nothing to mark them. Check Oracle before relying on a rule. |
| Long text is cut off | Conditions stop at 2,000 characters and approver lists at 1,200 or less. Cut text ends with “…”. |
| Some workflows are left out | Workflows that are unchanged, have no approval steps or are missing from the export are skipped without notice. |
| One bad file stops the run | Files after an unreadable one are not processed. |
| No Windows launcher in this version | The user guide describes one, but the documented version includes only the Mac launcher. |

## Test scenarios

Run on December 24, 2026 with made-up export files, on a Mac. TS-1 to TS-9 are detailed in the functional document.

<!-- table: widths=9.1,38.1,39.5,13.4 -->
| ID | Scenario | Expected result | Result |
|---|---|---|---|
| TS-1 to TS-7 | One scenario for each requirement. | Each requirement is met. | Passed |
| TS-8 | Run a workflow with one inactive rule. | The inactive rule is hidden or labeled. | Known limit |
| TS-9 | Place an unreadable file between two valid exports. | Both valid exports are processed. | Known limit |
| TS-10 | Run with an empty Input folder. | A message appears and no workbook is created. | Passed |
| TS-11 | Run an export with no log. | An error names the file and no workbook is created. | Passed |
| TS-12 | Run an export with no changed workflows. | A message appears and no workbook is created. | Passed |
| TS-13 | Remove a changed workflow’s file from the export. | The tool warns that the workflow is missing. | Known limit |
| TS-14 | Run a workflow with a different value in every mapped field. | Each value appears in the mapped workbook field. | Passed |

## Traceability

<!-- table: widths=9.3,51.6,22.6,16.5 -->
| ID | Requirement | Design stage | Test |
|---|---|---|---|
| FR-1 | One workbook for each export file | Read, Build | TS-1 |
| FR-2 | One sheet for each changed workflow with approval steps | Read, Interpret | TS-2 |
| FR-3 | Table of contents with links | Build | TS-3 |
| FR-4 | Approver, response type and condition for each step | Interpret | TS-4, TS-14 |
| FR-5 | Workflow settings | Interpret | TS-5, TS-14 |
| FR-6 | Missing rule sets labeled | Interpret | TS-6 |
| FR-7 | Earlier workbooks never overwritten | Build | TS-7 |

## Open questions

<!-- table: widths=9.3,63,27.8 -->
| ID | Question | Owner |
|---|---|---|
| OQ-1 | Should inactive rules be hidden, or shown and labeled? | [[name]] |
| OQ-2 | Should the workbook list the workflows it left out? | [[name]] |
| OQ-3 | Who may receive a workbook, and where should it be stored? | [[name]] |
| OQ-4 | Is the packaged Excel-building component licensed and supported for business use? | [[name]] |
| OQ-5 | Is Windows required? | [[name]] |

## Sign-off

<!-- table: widths=27.8,31.5,25.3,15.4 plain tall -->
| Role | Name | Signature | Date |
|---|---|---|---|
| Functional approver | [[name]] |  |  |
| Author | Justin Hittell |  |  |

## Appendix: Program files

<!-- table: widths=44.2,55.8 plain -->
| File | Purpose |
|---|---|
| workflow_workbook.py | Reads the export, interprets the rules and saves the result |
| runtime/workflow_workbook_builder.mjs | Lays out the Excel sheets |
| run_workflow_workbook.command | Starts the tool on a Mac |
