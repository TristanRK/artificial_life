# Living Landscape

On the development Mac double-click **Living Landscape.command** in the
repository root. The launcher opens the current Ecosystem lab, usually at
http://127.0.0.1:8740/#ecosystem. If port 8740 is serving an older application,
the launcher uses a nearby port and prints the address. Use that address.
Keep the server running while experimenting. Stop a launcher-started server
with Ctrl+C.

## First experiment

Follow the [Ecosystem starter](../docs/landscape/seasonal/EcosystemLab.md):
release four grazers into a fresh pair, advance 30 days, inspect one animal,
compare a drought or central clearance with the ungrazed control, then save
and restore. Starvation mortality and reproduction stay off unless you enable
those experimental options.

The older plant-only pilot remains available at http://127.0.0.1:8740/.
Its original first experiment follows.

## Plant-only pilot

1. The initial world is the seed 0 full-feedback pilot at day 365.
   Branch to keep a control with identical fields and settings.
2. Choose Drought and +30d. Both worlds advance. Pause interrupts after the
   current batch of up to four days. Compare maps shows active biomass minus
   control, orange for loss and green for gain.
3. Restore rain sets 1.10 mm/day. Advance again and compare the mean biomass
   with the dashed control trace. Drought otherwise remains active.
4. Save before reloading or closing. Each tab has one independent working
   world and one optional control. Rebranch replaces the control. Checkpoints
   in lab/saves include both worlds, parameter and brush events and budgets.
   They stay local and are ignored by Git. Load reads this shared folder.
5. New world starts at day zero with default rates and your selected seed.
   Reset also offers the original pilot. Pause to adjust parameters.

A drag affects each covered cell once per stroke, across periodic edges.
Water adds 5 mm to the surface, Plant adds 4 g/m², Clear removes all
live biomass. Each stroke records up to 500 sampled centres. Added water and
net vegetation edits are included separately in cumulative conservation.
The chart shows end-of-day records for the last 365 days. Edits affect
current averages immediately and enter the chart on the next day.

## Reading the maps

Landscape defaults to log(1 + biomass) and Biomass to linear, both over
0–100 g/m². Fixed uses a linear preset. Automatic follows current extrema
and falls back to a zero-based range on nearly uniform fields. Lock range
captures those limits as Custom. Signed maps are centred on zero and
use symmetric limits. Clipped values retain their physical values.
Compare dates with a stable range. Read the cell inspector for numbers.

Set reference copies current biomass. Since day N includes all changes since
that snapshot, including brushes. Last day is the most recent integrated
24-hour biomass change including spread, excluding instantaneous edits.
It becomes available after a simulation day. Orange shows loss, cream no
change and green gain. Compare maps instead compares two worlds on the
same date. Reference and last-day maps persist in saves. Older saves use
the loaded field as reference. Use the updated lab for new checkpoints.

Spatial SD measures variation over the map. Local variation is population
SD over nine periodic cells. Biomass classes use the threshold T and breaks
at T, 5T and 15T g/m². Percentages describe cells, not fractional plant
cover. Water limitation is 100 k₁/(W+k₁), a dimensionless indicator of the
uptake response. Daily totals exclude brush edits, which are accounted for
separately. Colour preferences and thresholds are local display settings.

## Optional experiments

Start dry period overrides rain for the selected number of days and then
resumes the configured rate. End dry period releases that override early.
Drought instead sets the underlying rate to zero indefinitely. Rain variation
draws a new seeded 10 × 10 mosaic daily with multipliers uniform over
[1−variation,1+variation], normalised to preserve total rain. It is a
synthetic sensitivity test. Random patch loss reduces biomass once across
the union of seeded periodic discs. Use Branch before an intervention to
keep a paired control. The reference model has no active disturbances.

 Flux layers show instantaneous rates. Fields are streamed at float32
precision while the engine retains float64. Speed labels are targets.
The browser requests steps, so background tabs may run slower. The thermal,
seasonal and nutrient extensions are outside this reference model.

## Rebuild from the repository root

Requires Python 3.12, Node 22.12+ with npm, make and a C++17 compiler.

~~~sh
python3 -m venv lab/.venv
source lab/.venv/bin/activate
python -m pip install -r lab/requirements.txt
make -C landscape
(cd lab && npm ci && npm run build)
python -m unittest discover -s tests
node lab/scale-test.cjs
python -m uvicorn lab.server:app --host 127.0.0.1 --port 8740
~~~

Use a local single-user machine. Keep the server on loopback. The browser
test uses installed Chrome and a running server. Running node lab/smoke.cjs
creates one day-365 checkpoint. Regenerate reference.npz by copying the
full-365.npz output of the [pilot](../landscape/README.md).

## Water and terrain

[H02 guide and reproducible ridge experiment](../docs/landscape/seasonal/H02.md).
Open http://127.0.0.1:8740/#water for the independent catchment workspace.
Build both native libraries with make -C landscape and rebuild the client
after switching branches. Run node lab/water-test.cjs with the local server
running and Chrome installed. This writes a catchment test save.

[H03 seasonal weather, CSV format and paired drought](../docs/landscape/seasonal/H03.md)

[H04 seasonal vegetation and water](../docs/landscape/seasonal/H04.md)

## Paired soil experiment

Open [Soil & plants](http://127.0.0.1:8740/#valley) from the pilot.
Start with moderate patches and both seeds at zero. Choose Run decade,
then switch from relative conductivity to Root groups. Both groups start
in every cell. Watch the year-end record as the initially green maps
separate. Green means both groups exceed the mass threshold, even if
shoots are dormant. Use Live shoots to see current aboveground biomass.

The reference retains all three textures. Conductivity ratios are local
multipliers within each texture. Continuous layers use a common scale
across the pair that updates each frame. Compare numbers across dates.
Soil water is stored water in both layers. Infiltration, deep drainage
and outgoing flow accumulate during the current year. Water can leave
several cells before leaving the valley. Only outlet export measures
surface water lost from the valley.

Changing a scenario or seed clears the comparison. Pause finishes the
current batch of at most 30 days. Year end advances to the next annual
record. Each tab owns a temporary comparison and stops after ten years.
Reloading starts again. See [experiment notes](../docs/landscape/seasonal/H04b10.md).

## Gap recovery

In Soil & plants, choose **Gap recovery**. Both panels now use the selected
soil map. Advance to year end and one more day to clear the outlined
4 × 4 patch. Run the decade to compare seeds moving to neighbouring cells
with seeds retained locally. The annual table records how many cleared
cells contain living plants. See [recovery methods](../docs/landscape/seasonal/Recovery.md).

## Survival maps

Select **Shallow · survival** or **Deep · survival** under Map layer.
Inspect a cell for shoot, reserve and bud mass. Purple means low shoots
with buds and reserves available. Only cream indicates zero living mass.
The [survival study](../docs/landscape/seasonal/Dormancy.md) explains how
these maps differ from Root groups. The experimental pulse exclusions
and reserve treatments run offline.

### Hatfield weather replay

In Water & terrain, import [hatfield_lab.csv](../docs/landscape/seasonal/hatfield_lab.csv) as the weather CSV. The lab repeats October 2016 through September 2017. This explores gridded weather. The [harvest experiment](../docs/landscape/seasonal/Environment.md) uses separate September starts and clipping treatments.

[Integrated readiness](../docs/landscape/seasonal/Readiness.md) covers replay, backend performance and limits on comparing different grid sizes.

If port 8740 is serving an older application, the launcher opens the current
Ecosystem lab on a nearby port. Use the address opened by the launcher. Both
instances use the same local checkpoint directory. A current server reports
`{"ecosystem_protocol":6}` at `/lab-version`.
