---
kind: Engineering requirements document
title: BIP Report Runner
Status: Draft for review
Author: Justin Hittell
Date: December 24, 2026
Requested by: [[name and team]]
Related: Functional document
Version: 0.1.0, packaged June 10, 2026
---

## Summary

BIP Report Runner sends report requests to Oracle BI Publisher's web services and returns the output as JSON. It can also publish report files to the BI Publisher catalog and list catalog folders.

## Goals

- Run approved reports by short name, for people and AI agents alike.
- Give every caller the same checks, results and error format.
- Publish and run a newly built report in one step.

## Non-goals

- Designing reports or running SQL directly.
- Scheduling, or running reports in the background.
- Using each person's own Oracle sign-in.

## Design overview

The tool runs on the user's computer and calls two Oracle services over the web.

```flow
group: BIP Report Runner
Caller | Command line or AI agent
* Check | Approved list and parameters
* Send | Build the request and sign in
* Convert | Turn the output into JSON
Result | Rows, text or encoded file
```

<!-- table: widths=16,84 -->
| Stage | What happens |
|---|---|
| Check | Finds the report in config/reports.json and compares the parameters with those it accepts. |
| Send | Reads the connection settings, then calls the report service. When publishing, it calls the catalog service first. |
| Convert | Turns the output into rows, text or encoded content, or returns an error with a code. |

## Oracle services

Both are under /xmlpserver/services/v2/ on the BI Publisher site.

<!-- table: widths=20,38,42 -->
| Service | Operation | Used for |
|---|---|---|
| ReportService | runReport | Run a report |
| CatalogService | objectExist | Check whether a folder or report exists |
| CatalogService | createFolder | Create missing folders when publishing |
| CatalogService | uploadObject | Add a packaged file (.xdoz or .xdmz) |
| CatalogService | createObject | Add an unpackaged file (.xdo or .xdm) |
| CatalogService | updateObject | Replace an unpackaged file |
| CatalogService | getFolderContents | Browse folders |

## Field mapping

Each request is built from three places: the approved list, the connection settings and what the caller types.

<!-- table: widths=24,34,42 -->
| Object | Location | What it holds |
|---|---|---|
| Approved list | config/reports.json | Report names, Oracle paths, formats and accepted parameters |
| Connection settings | .env file or environment variables | Site, user name and password |
| Caller | Command line or agent call | Report name and parameter values |

### Report request

<!-- table: widths=36,22,42 -->
| Oracle field (runReport) | Object | Source field |
|---|---|---|
| userID | Connection settings | BIP_USERNAME |
| password | Connection settings | BIP_PASSWORD |
| reportRequest / reportAbsolutePath | Approved list | path |
| reportRequest / attributeFormat | Approved list | format. XML is sent as "data" |
| reportRequest / parameterNameValues / item / name | Caller | Parameter name, checked against allowed_parameters |
| reportRequest / parameterNameValues / item / values / item | Caller | Parameter value |
| reportRequest / sizeOfDataChunkDownload | Fixed value | -1 |
| Service address | Connection settings | Derived from BIP_SITE. Anything after the host name is dropped |

### Report response

<!-- table: widths=36,22,42 -->
| Returned to the caller | Object | Source field |
|---|---|---|
| Rows (CSV) | runReport response | reportBytes, decoded. The first line gives the column names |
| Data (JSON) | runReport response | reportBytes, decoded and read as JSON |
| Text (XML) | runReport response | reportBytes, decoded |
| Encoded file (Excel, PDF) | runReport response | reportBytes, returned as base64 text |
| Error details, content type | runReport response | reportContentType |

### Publishing

<!-- table: widths=36,22,42 -->
| Oracle field | Object | Source field |
|---|---|---|
| Object path or folder and name | Caller | Folder and name. The defaults are the Agent Reports folder and the file name |
| objectType | Caller | Derived from the file extension: xdo or xdm |
| objectZippedData or objectData | Caller | Contents of the file |
| objectDescription | Caller | Description, for new unpackaged files only |
| dataModel url, inside the report file | Derived | Path where the data model was just published |

## Key decisions

D-1 to D-4 also appear in the functional document. Reasons come from the project's own notes.

<!-- table: widths=8,29,33,30 split -->
| ID | Decision | Reason | Impact |
|---|---|---|---|
| D-1 | Run reports from an approved list, by short name. | Keeps control over what can be run. | Someone has to maintain the list. |
| D-2 | Use one shared Oracle account. | Keeps sign-in simple. | Oracle does not see who asked for a report. |
| D-3 | Check parameters before calling Oracle. | Errors are clearer than Oracle's own. | New parameters must be added to the list first. |
| D-4 | Allow new reports to be published and run without being on the list. | Lets a newly built report be tested without a permanent entry. | This route bypasses D-1. |
| D-5 | Use BI Publisher's SOAP web services only. | This was the method proven against the target environment. | One connection method to support. |
| D-6 | Return everything as JSON, with Excel and PDF as encoded text. | People and agents get one format. | A separate step is needed to open the file. |
| D-7 | Point the published report at its own data model. | Generated reports can still refer to a personal folder, which fails in Oracle. | The report file is changed slightly before upload. |

## Error handling

Every failure returns a code, a message and, where useful, details. The command also ends with exit code 1.

<!-- table: widths=29,41,30 -->
| Situation | Code returned | User action |
|---|---|---|
| Report is not on the list | unknown_report_alias | Check the name with list_reports. |
| Parameter is missing or unknown | invalid_parameters | Correct the parameter. |
| Connection settings are missing | missing_configuration | Add the settings it names. |
| Oracle rejects the sign-in | authentication_error | Check the shared account. |
| Oracle cannot be reached | network_error | Check the address and network. |
| Oracle returns an error | soap_error | Read the message, which is Oracle's own. |
| Output is empty or malformed | invalid_response | Run the report in Oracle and compare. |
| Packaged report already exists | zipped_catalog_update_not_supported | Publish under a new name. |
| No response for 30 seconds | internal_error, "timed out" | Run the report in Oracle. |

## Security and data

- The shared account's password is kept in a plain text .env file on the computer.
- The password is sent with every request. The tool accepts an address that is not encrypted, so the site setting must start with https.
- Oracle's full error response is included in the error details and may contain internal information.
- The folder browser runs on the user's own computer by default and has no sign-in. If its host setting is changed, others on the network could browse Oracle folders through it.

## Setup and support

<!-- table: widths=24,76 -->
|  |  |
|---|---|
| Software needed | Python 3.11 or later. No other packages. |
| To run it | Fill in the .env file, then use list_reports or run_report with a report name. |
| Commands | list_reports, run_report, deploy_and_run_report, serve_catalog |
| Support owner | [[name or team]] |
| Code location | [[where the business should expect to find it]] |

## Known limits

<!-- table: widths=34,66 -->
| Limit | Impact |
|---|---|
| Two approved reports may not exist | Project notes from June 10, 2026 say per_jobs_f_basic_report and an earlier core-hr-departments entry were not found in Oracle. |
| Publishing is not restricted | deploy_and_run_report does not use the approved list and accepts any folder. |
| Publishing can stop halfway | If a step fails, files already published stay in Oracle. A rejected parameter is only noticed after both files are published. |
| Packaged reports cannot be replaced | The user guide says they can be updated, but the tool refuses. Unpackaged files are replaced without a warning. |
| Empty output is an error | A report that returns a completely empty file is reported as invalid_response. |
| Slow reports fail | The 30-second wait is fixed in the code. |
| No Windows launcher in this version | The user guide describes one, but it is not in the package. |
| No record of use | Nothing is logged. |

## Test scenarios

Run on December 24, 2026 on a Mac, against a stand-in for Oracle with made-up data. The project's 32 automated tests also passed. TS-1 to TS-11 are detailed in the functional document.

<!-- table: widths=11,38,37,14 -->
| ID | Scenario | Expected result | Result |
|---|---|---|---|
| TS-1 to TS-8 | One scenario for each requirement. | Each requirement is met. | Passed |
| TS-9 | Publish a packaged report twice under one name. | The report is replaced. | Known limit |
| TS-10 | Run a report that takes 33 seconds. | The result comes back. | Known limit |
| TS-11 | Run each approved report in the real Oracle environment. | Each returns its data. | Not run |
| TS-12 | Publish an unpackaged report twice under one name. | Both files are replaced and the report runs. | Passed |
| TS-13 | Publish with a data model that is new and a report that already exists. | Nothing is published. | Known limit |
| TS-14 | Capture a report request with two parameters. | Every field matches the field mapping. | Passed |
| TS-15 | Publish a report that refers to a personal folder. | It refers to the new data model instead. | Passed |

## Traceability

<!-- table: widths=9,52,23,16 -->
| ID | Requirement | Design stage | Test |
|---|---|---|---|
| FR-1 | List approved reports | Check | TS-1 |
| FR-2 | Run an approved report | Check, Send, Convert | TS-2, TS-14 |
| FR-3 | Refuse a short name not on the list | Check | TS-3 |
| FR-4 | Reject wrong parameters before calling Oracle | Check | TS-4 |
| FR-5 | Return CSV as unchanged rows | Convert | TS-5 |
| FR-6 | Publish and run a new report | Send | TS-6, TS-15 |
| FR-7 | Return every failure with a code | Convert | TS-7 |
| FR-8 | Browse report folders without changes | Send | TS-8 |

## Open questions

<!-- table: widths=9,63,28 -->
| ID | Question | Owner |
|---|---|---|
| OQ-1 | Who approves additions to the report list? | [[name]] |
| OQ-2 | Who may publish new reports, and to which folders? | [[name]] |
| OQ-3 | What should the shared account be able to see? | [[name]] |
| OQ-4 | Is a record of who ran each report required? | [[name]] |
| OQ-5 | Which of the five approved reports are still needed? | [[name]] |
| OQ-6 | Does the shared account's password need to be stored more securely? | [[name]] |
| OQ-7 | Should slow reports be allowed more than 30 seconds? | [[name]] |

## Sign-off

<!-- table: widths=28,31,25,16 plain tall -->
| Role | Name | Signature | Date |
|---|---|---|---|
| Functional approver | [[name]] |  |  |
| Author | Justin Hittell |  |  |
