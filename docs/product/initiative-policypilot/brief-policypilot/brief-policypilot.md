---
title: "PolicyPilot"
template: brief
status: accepted
created: "2026-12-22"
updated: "2026-12-25"
sources:
  - docs/delivery/policypilot-delivery-plan.md
  - docs/superpowers/specs/2026-12-08-policypilot-design.md
  - docs/adr/
  - reference/p1-policypilot/PROBLEM_STATEMENT.md
  - reference/p1-policypilot/docs/DATA_GUIDE.md
  - reference/p1-policypilot/docs/SUBMISSION.md
---

# PolicyPilot: product brief

## Executive summary

PolicyPilot is an assistant for a bank's card-disputes team. An analyst asks a question in plain English, optionally for a past date, and gets an answer backed by the exact sentence, document and version that was in force on that date. When the documents don't cover the question, it says so.

It exists because banks rarely get disputes wrong through not knowing the rule. They get them wrong because the right answer sits in the wrong version of the wrong document. A normal chatbot over the same files makes that worse: it finds the outdated cheat sheet and quotes it confidently.

Version 1 covers US Regulation E and Regulation Z disputes on the Harborline Bank case-study corpus. It runs on Azure in real dev and production environments, and its quality is measured on 117 reference questions before and after each policy change.

## Problem

Every dispute runs on a legal clock. Under Regulation E, a bank generally has 10 business days to finish investigating or give provisional credit. Under Regulation Z, a billing error must be resolved within two billing cycles, and no later than 90 days.

The bank's own rules sit on top, spread over 364 files in five systems. Four things go wrong:

- **Old versions stay findable.** A 2018 deadline cheat sheet is still linked from the intake page, and it gives the wrong starting date for the 60-day limit.
- **Sources disagree.** A procedure says notices are mailed within 3 business days. A later bulletin changed that to a secure message within 1, and the procedure was never updated.
- **Every case has its own date.** A 2021 case must be judged by the 2021 rules.
- **Deadlines need real maths.** Business days skip weekends and federal holidays.

## Solution

A web app where the analyst types a question and picks an as-of date (today by default). The answer comes with:

- the exact quotes it relies on, each with document ID and version;
- the linked regulation section;
- a note when sources disagree, saying which one wins and why;
- calculated deadlines and case facts that come from tools, not from the model's guess;
- a clear "not covered by the documents" when that is the honest answer.

When the bank publishes a change, PolicyPilot applies it without rebuilding everything, and respects changes that only take effect later.

## What makes it different

| Alternative | Where it falls short |
|---|---|
| Searching SharePoint and the wiki | Returns old and new versions side by side, with no view of which applied when |
| A standard "chunk, embed and chat" bot | Handles easy lookups; fails on past dates, conflicts, deadlines and case data |
| Asking an experienced colleague | Often right, but leaves no citation an auditor can check |

The edge is checkability: each quote is matched word for word against the cited version before the user sees it.

## Who it serves

- **Disputes analyst (primary).** Has a customer's claim open and a clock running. Wants the right rule and the date by which to act, in seconds.
- **Compliance officer (primary).** Reviews past cases. Wants to know what the rule was on the day the customer called, with proof.
- **Policy owner (secondary).** Publishes changes and wants to know the assistant reflects them from the right date.

It is not for bank customers, and it does not decide disputes.

## Success criteria

- At least 90% of the 117 reference questions answered correctly, reported per question type.
- Every quote shown to a user appears word for word in the cited version.
- Questions the documents don't cover are refused, not guessed.
- All three change releases are applied in order, and answers change on the right date.
- The same tested build moves from dev to production through an approval, with no stored cloud passwords.

The graded targets are in the [Initiative PRD](../prd-policypilot/prd-policypilot.md#okrs).

## Scope

**In version 1:** the full corpus, case database and three change releases; cited answers for any date; conflict notes; deadline, case-data and regulation tools; web app with sign-in; dev and production on Azure; evaluation report and demo.

**Outside version 1:** bank customers as users, deciding or updating cases, disputes law outside Regulation E and Regulation Z, and languages other than English.

**Honest framing:** Harborline Bank is a fictional case-study bank. The regulations and public data are real ([ADR-001](../../../adr/001-project-framing.md)).

## Vision

The same approach fits any team whose answers depend on which version of a rule applied on which date, such as lending, insurance claims or HR policy.
