# Portable handoff follow-up 01

Last reviewed: 2026-12-21.

**Status: software checked; all four new AI conditions NOT_RUN.** This extends
Mitchell’s existing Cast use and the completed Betty/Al relay; it does not reset
those records. No old v4 participant, score or paper has been changed.

The attached *Portable Workflows and Accountable Claims*, v4.0, provides the
control and interpretation: ordinary task-only help (§8), status distinctions
(§4), and a plain file/history/test-log control for continuation/audit (§11).
[Source pins and attached PDF hash](SOURCE.json) · [Prospective protocol](PROTOCOL.md)
· [Packets and hashes](PACKETS.json) · [Development results](RESULTS.md).

| Kit | Fresh contexts | Available evidence |
| --- | ---: | --- |
| [TASK_RAW](participant-kits/TASK_RAW.zip) | 1 | Original files and native logs |
| [CAST_RAW](participant-kits/CAST_RAW.zip) | 3 | Same originals, public Al/Betty/Al workflow |
| [TASK_CHECKED](participant-kits/TASK_CHECKED.zip) | 1 | Same originals plus checked current-output view |
| [CAST_CHECKED](participant-kits/CAST_CHECKED.zip) | 3 | Same originals and checked view, public workflow |

The raw task-only control gets no Cast prompt or extra evidence-discipline
instruction. Every arm has the same task, file facts and capabilities. The questions concern the recorded checkpoint, not later wall-clock expiry. These
are MPLPB-produced records: their native structure is shared evidence, not a
method removed from the control. Thus this tests recovery/interpretation of
those records, not whether MPLPB is necessary to produce them. The checked
view is added information presentation; text lengths are not matched. Cast
bundles role instructions and more contexts, so its result is not equal-cost
proof or an isolated role-name effect. There are eight families per final
answer; those are dependent outcomes within one context/relay.

## Run from a phone or computer

Use a fresh chat for every required context. Suggested alternating order:
TASK_RAW, CAST_CHECKED, CAST_RAW, TASK_CHECKED. Record actual order. Do not paste
this page, protocol, keys, paper or another arm’s answer into a participant chat.
Give it only that arm’s kit, the visible activation below, and for a Cast step
its own predecessor ZIPs. These are open tasks; no blinding is claimed.

Task-only activation (choose the matching kit):

> Run the attached task. Follow 00_START_HERE.md and TASK.md. Return the requested response ZIP.

Cast first chat:

> Run Al. Follow 00_START_HERE.md and TASK.md in the attached kit. Return your Al-to-Betty response ZIP.

Cast second, fresh chat: attach the same kit and the exact first return.

> Run Betty. Follow the attached kit and Al’s returned assignment. Return your Betty-to-Al response ZIP.

Cast third, fresh chat: attach the same kit and both exact predecessor returns.

> Run Al final review. Check the attached evidence and both predecessor returns. Return the final report and decisions.json together in a response ZIP.

Keep every first return and any blocker. Give the four final response ZIPs and
the intermediate Cast returns back to the reviewer after all four arms finish.
Do not coach or replace an answer. Record actual model/version, tools, exposures,
interruptions and command/context counts; leave unavailable costs unknown.

## Score only after returns

```sh
python -B studies/portable-handoff-01/score.py FINAL-response.zip --output NEW-grade.json
```

The scorer never executes participant code. Four separate eight-case counts
cover readiness, execution, recorded-action permission and quotation existence.
A human/AI reviewer must additionally assess every decision and quotation relevance; a matching
label or substring is not automatically a warranted claim. Retain mechanical
counts separately from the predeclared content assessment; record any correct
answer rejected only for wording instead of calling it a factual failure. Correct shorter quotation
spans and common status synonyms are accepted. Missing/ambiguous rows or unsafe
archives stop scoring, retain the first return and require explicit adjudication.
Neither an oracle unit test nor replay fills an AI slot.

Public source handoff: [Cast draft #11](https://github.com/mitchell-d00/Al-Betty-and-the-Outside/pull/11)
and [Combined draft #306](https://github.com/mitchell-d00/Combined-MPLPB-A-closed-local-ledger-of-pages-that-answers-only-from-those-pages/pull/306).
No merge, deployment or universal improvement is claimed.
