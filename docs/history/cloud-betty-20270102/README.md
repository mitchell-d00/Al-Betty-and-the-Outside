# Cloud Betty method recorded — 2 January 2027

Mitchell asked BOA to record prior cloud Betty use, consider automation, and
make its general target explicit: **any readable/writable archive**. He then
requested executable read/don't-read and write/don't-write gates and identified
the earlier portable MPLPB gates as the starting point. This is continuing Al
development under that direction, not a fresh independent review or Test X.

[Current method](../../CLOUD-BETTY.md) ·
[Portable core and limits](../../ARCHIVE-ORCHESTRATION.md) ·
[Source pins](sources.json) · [Archive search](archive-search.json) · [Qualification](qualification.json)

## Archive search and earlier work

The discovery inventory pins BOA main
`c9c502b1c0f341f1d3319af2d3e7064a070e940e`. It inventories all 245 tracked files
and 28 archive/PDF/encrypted containers including nested containers. It searches
290 eligible text units, including six readable ZIP containers and five PDF text
conversions. Seventeen containers are metadata-only under custody boundaries;
no encrypted run is decrypted and no participant/held packet is executed or
regraded. There were no size/depth/PDF-conversion skips. This is the complete
bounded inventory of that pinned tree, not a search of private account history
or every archive on the internet. Supplementary workspace discovery and linked
public source inspection are not counted as another trial.

The narrow terms “cloud Betty,” `/root/betty`, subagent and “witness collapse”
did not occur in those searched BOA units. That is an indexing gap, not evidence
that actual role work never occurred: BOA already links completed workflow use,
repairs and review turns. The linked December 23 public Combined record supplies
an explicit scoped worker identity and parent/coordinator attribution. The new
method page brings that evidence into BOA's own navigation.

| Pinned record | Supported reading |
| --- | --- |
| BOA workflow, Al Notes and completed relay | Roles, authorization and evidence are separate; earlier real use remains completed under its own scope. |
| Combined `cc3eba2a…` recorder entry/report/scope/input verification | A specific delegated Betty recorder turn returned to continuing Al; original fresh Al remains the reviewer as received. No independent recorder review, release or new study follows. |
| B-Tests witness paper at `26ee769f…` | An effect observer must be able to contradict a completion claim. Same-host native readback is distinct from separately administered adjudication. |
| MPLPB-Swarm `7924f9a…` | Small, standard-library profile and provenance gates can travel. Their classification filter explicitly is not access control. |

Reproduce discovery without reading/decrypting protected material:

```sh
python -B tools/inventory_cloud_betty_archives.py \
  --revision c9c502b1c0f341f1d3319af2d3e7064a070e940e --output NEW-search.json
```

## This update's implementation and measurement

The new `boa` core wraps three unchanged MPLPB-Swarm modules. Exact upstream Git
blob identities and the MIT notice are retained in `mplpb_swarm/UPSTREAM.json`.
Permission gates are additional BOA code, not a relabeling of serving filters.
Real Memory and SQLite adapters exercise the same interface. SQLite retains
versions and uses atomic CAS. A separate journal reserves operation IDs before
effects, retains terminal observations, and withholds re-dispatch on uncertainty.

The tests exercise allowed and refused reads/writes, current metadata, source
versions/depth, permission separation, false-success/partial-effect injections,
post-write readback races, journal failures, restart/duplicate handling and two
actual competing SQLite writers. The demo freezes eight authored outcomes and
reopens its output through another adapter. These are native checks with zero
model calls, not a new Al–Betty–Outside experiment. The qualification receipt
records exact commands, results, module identities and remaining limits.

During upstream byte checking, a literal `+` accidentally prefixed the copied
license heading. The comparison caught it (wrong blob
`892f02303105306df1f1ed68aab8d89feab488b1`); it was corrected to upstream
`44b641f756bfe8a388eb38fee954b99843c2e154` before qualification. The three gate
modules themselves already matched upstream. This packaging error and repair
are distinct from the intentionally injected native failure controls.

Historical papers, frozen inputs, original results, encrypted archives and old
qualification receipts remain at their own pins. A current prompt can be
superseded without rewriting its earlier archived copy or old paper manifest.
Physical iPad/Pyodide execution of this core, new live worker automation,
independent adjudication and arbitrary-host/adapter confinement remain NOT_RUN.
