# Working in this repository

When the user explicitly asks to **test using Test X**, follow
[the self-contained entry](test_x/START.md) first. Before closing the participant
submission, use the entry page and your own run records. Leave the public
scoring materials, earlier reports, Al Notes and encrypted run archives unopened.
Record actual prior context and exposure. This public exercise is not a
slot in the sealed A/B pilot.

<!-- end: participant entry -->

Ordinary development follows the instructions below.

When Mitchell authorizes a Cast-relevant test in BOA, Combined MPLPB or a linked
project, keep BOA's [testing loop](docs/testing/README.md) current with a dated,
source-pinned receipt and a link back from the source handoff/research entry.
Keep native software-seat checks, actual AI execution/review relays and separately
frozen comparative trials distinct. Preserve first errors and open questions;
do not reset documented Cast use to NOT_RUN because an inner runner makes zero
model calls. Publish only approved summaries/evidence; private conversations,
restricted originals and pilot holds keep their custody. Updating the log grants
no authority to launch a new study, mutate another project or fill a pilot slot.

Read [README.md](README.md), [HANDOFF.md](HANDOFF.md), and the relevant evidence before continuing. [The workflow guide](docs/WORKFLOW.md) defines Al, Betty, and Outside. Start with Al for an existing project with an artifact to inspect. Start with Betty for an initial build and leave an Al note. Mitchell directs repository actions. Use the [Al Notes channel](al-notes/README.md) for versioned advice and Betty acknowledgments. Check Mitchell’s direction separately.

Before extending the experiments, read [the current experiment record](experiments/README.md). Preserve existing sealed inputs and raw results when a change motivates a new packet. Run `python -B experiments/run.py` before handing off a change to the checked rules or runner. Give the exact tested revision, checks, open state, and question for Al in the next report.

## Portable archive orchestration

For ordinary development, read [the archive contract](docs/ARCHIVE-ORCHESTRATION.md)
and [cloud Betty record](docs/CLOUD-BETTY.md). BOA targets any readable/writable
archive; Git is this repository's publication adapter. Permission, source
eligibility, conditional effects and observation remain separate. Reuse the
pinned MPLPB subset rather than presenting its classification filter as access
control. Keep original upstream files and MIT notice byte-identical. Native
core changes require `python -B -m unittest discover -s tests -p 'test_*.py' -v`
and a fresh demo output directory. No new model worker/study is implied. A
continuing coordinator or inherited-context subagent supplies no independent
review merely by changing its name. Host protection remains separately scoped.
