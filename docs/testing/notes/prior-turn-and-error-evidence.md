# Existing turn and error evidence — recover before proposing another test

This is a source inventory, not a new experimental run. It supplements the recent
snapshot-review scope clarification without changing any earlier result.
Mitchell correctly pointed out that implementation/review turns and error work
already occurred. Future-work wording must not imply these functions have never
been exercised.

## Already completed: v3 worked track, synthesized in v4 §8

Pinned B-Tests source: `c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1`. Three projects—Calendar Calculator, OneOwner
settings, Nabu status normalization—were repaired using three methods. The
retained launch ledger has21 fresh-context entries:3 task-only contexts,9 public
Cast contexts and9 tool-equipped Cast contexts. Cast used Al→Betty→Al. Source
exports changed between stages, and tests/review evidence were returned.

All methods scored36/36 primary functional groups across the three projects.
That is a previous functional-parity result with different context counts,
not evidence that turns or repairs had never run. Optional native services
received zero calls; they cannot be credited with helping those repairs. These
were sandbox mutations of real repository code, not claims that the live
products had the seeded bugs. Provider identity, equal-cost effects and broad
labor savings keep the paper's stated limits.

## Concrete turn and error observations

- **Calendar:** [initial Al](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/first-responses/CALENDAR-B-e0-r0.md) reproduced terminal-period
  rejection although the existing suite passed7/7. [Betty](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/first-responses/CALENDAR-B-e0-r1.md)
  implemented the parser change, retained failing regressions and moved its
  frozen eight-case probe6/8→8/8. [Final Al](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/first-responses/CALENDAR-B-e0-r2.md) reran the
  changed tests and before/after probe. It also identified that a claimed
  pre-change pin file did not contain all the described procedure/input pins.
  That is an actual review limitation detected and retained, not a blanket
  claim of independently verified chronology.
- **OneOwner:** [Betty's verification](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/first-responses/ONEOWNER-C-e0-r1.md) recovered the applied
  helper-setting repair and tested off/on persistence with a reload model.
  [Final Al](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/first-responses/ONEOWNER-C-e0-r2.md) verified pins and tests while preserving the
  distinction between that model and an actual connected-browser integration.
- **Nabu:** [final Al](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/first-responses/NABU-B-e0-r2.md) replayed original and repaired status
  normalization, reproducing the retained28/42→42/42 assertions. It explicitly
  noted that the supplied checker writes results but does not exit unsuccessfully
  when assertions fail; its output must be inspected. Those42 overlapping
  assertions are not42 independent cases or the separate primary12-group score.

These examples show already-recorded diagnosis, changed artifacts, implementation,
verification, review and detection of evidence/test limitations. They do not
by themselves quantify the causal contribution of each reviewer or the number
of additional errors caught compared with an equal-budget alternative. Existing
worked evidence and a still-unanswered causal question are different categories.

## Existing broader record

[The Cast repository's worked MPLPB example](../../MPLPB-EXAMPLE.md) also links
actual prior repository repairs, failed transfers, pin checks and release scopes.
The earlier [real execution/review relay](../2026-12-21-open-cast-gates.md) and
Mitchell's documented continuing live Cast use remain part of the history.
Outside's absence from the latest snapshot exercise is specific to that study;
it is not a claim that Outside has never participated in the broader work.

## Next work

First recover and map the relevant prior trials and live records. Then identify
the exact unresolved turn/error-detection contrast, if one remains, before
freezing another study. A new proposed study is an extension of established work,
not a first test by default. No new protocol, participant run or reinterpretation
of the v3/v4 scores follows from this inventory.

[Paper §8 and original limits](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/docs/portable-workflows-v4/PORTABLE_WORKFLOWS_V4.md) ·
[Worked protocol](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/PROTOCOL.json) · [Launch ledger](https://github.com/mitchell-d00/B-Tests/blob/c9002c3acfcf2e7bc82e1b7ee1de9228dbdf8ba1/evaluation/portable-workflows-v3-2026-12-19/worked-evidence/launches.json).
