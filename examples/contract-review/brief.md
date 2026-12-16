# Contract review | Synthetic input packet | 4 May 2026

All characters, rules, measurements and proposed actions here are invented for a product exercise. No legal documents or advice are involved.

## A · Decision memo

An unnamed fictional tool turns a batch of contracts into short summaries for internal review. The promise to operations leads is that every submitted file gets an accountable disposition before the batch goes to a partner. The team plans a quarter of work on faster summaries and a wider rollout next month. It believes slow generation drives the manual checklists seen in pilots. It would keep the current workflow if speed alone resolved the problem. Known backlog items include slow scans and improving the low-confidence badge. No decision on release has been made.

## B · Workflow spec

A coordinator submits a batch and sees a receipt with the original file count. The parser routes unreadable files to an exceptions tab visible only to the coordinator. Each readable file produces one draft. A reviewer can approve a draft or return it for changes. A batch shows Ready when every draft has approval and at least one draft exists. Retrying a failed file creates a draft on success and recalculates Ready. Downloads already sent never update. A partner receives a PDF of approved summaries headed Ready with no count of original files or exceptions. Only the coordinator can retry. No explicit exclusion action exists.

## C · Pilot dashboard, April

For 40 distinct batches there were 400 distinct submitted files. At first export 380 had drafts and all 380 had approval. The dashboard calls approvals divided by drafts “coverage” and reports 100%. Eight batches had at least one file in exceptions at first export. Median generation time for successful drafts was 42 seconds, down from 65 in March with a different mix of files. No partner receipt or use event exists. No timing data on checklist creation was collected.

## D · Research notes, April

Two coordinators in one pilot office described keeping a spreadsheet of submitted filenames and sending it separately. One described doing so even on fast batches. One partner said the PDF was usually enough for an initial conversation. No partner was observed making a final decision. Staff might have agreed on a separate exception process. No policy was supplied.

## E · Test boundaries

Use only dummy files and simulated roles. One five-day prototype session is available before the rollout review on 11 May. The team can vary speed and exception presence independently. No customer files or live releases. No assigned test owner.
