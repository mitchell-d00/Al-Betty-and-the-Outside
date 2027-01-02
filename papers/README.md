# Papers and operating prompt

**Post-submission research material.** An Anna taking Test X should leave these
papers, prior results and participant archives unopened until the first answer
closes. The exercise is public; this is staged access, not technical blinding.

**New adoption paper:** [BOA: Archive-Agnostic Orchestration for Human-Directed AI Work](boa-archive-orchestration-2027-01-02/README.md), version 1.0, 2 January 2027. [PDF](boa-archive-orchestration-2027-01-02/BOA_Archive_Orchestration.pdf) · [paper/adoption ZIP](../handoff/BOA_Archive_Orchestration_v1.0.zip). A new methods/software adoption synthesis with pinned examples and explicit evidence limits; not a new live-agent study.

| Document | Location and status |
| --- | --- |
| *Al, Betty, and the Outside* · 25 November 2026 | [Original PDF](archive/Al-Betty-and-the-Outside-2026-11-25.pdf), unchanged historical methods paper |
| *Empirical Al, Betty and the Outside* · 27 November 2026 | [PDF](archive/Empirical-Al-Betty-and-the-Outside-2026-11-27.pdf) · [Markdown](archive/Empirical-Al-Betty-and-the-Outside-2026-11-27.md), preliminary empirical report |
| Current TeamBuilding governance prompt | [Markdown](TeamBuilding-Governance-Prompt.md) · [PDF](TeamBuilding-Governance-Prompt.pdf), 2 January 2027: archive-agnostic entry, cloud-worker scope and executable portable gates |
| Supplied full-repository ZIP | [Pinned snapshot](archive/snapshots/README.md), original bytes and source provenance |

The [27 November governance prompt](archive/governance-2026-11-27/TeamBuilding-Governance-Prompt.pdf) and its [Markdown](archive/governance-2026-11-27/TeamBuilding-Governance-Prompt.md) remain byte-identical to the earlier version. The historical paper manifest retains the identities at its own date; the new method receipt supplies current identities.

The first paper is preserved as supplied; its historical starting procedure is
not silently rewritten. The current prompt distinguishes existing-repository
Al-first and new-project Betty-first entry. The empirical report distinguishes
deterministic software checks, public Test X observations and the unrun A/B pilot.

[Audit and custody limits](archive/AUDIT-2026-11-27.md) ·
[File manifest](archive/ARCHIVE-MANIFEST.json)

Rebuild only the current governance PDF with `python -B papers/build.py --document governance`. The older `python -B papers/build.py` route rebuilds both listed PDFs using Pandoc,
XeLaTeX and DejaVu fonts. The builder does not rewrite the original methods PDF
or supplied ZIP. Its PDF links point to repository files so a downloaded paper
does not require local Markdown companions.
