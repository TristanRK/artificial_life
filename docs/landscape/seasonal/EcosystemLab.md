# Ecosystem lab

Start **Living Landscape.command** on the development Mac. The launcher opens
the current Ecosystem lab, usually at
[http://127.0.0.1:8740/#ecosystem](http://127.0.0.1:8740/#ecosystem).
If that port is serving an older application, the launcher uses a nearby port
and prints the address. Use the address opened by the launcher. Keep the
server running while experimenting. Each tab starts a separate experiment and
control on day 120. Save before closing or refreshing. The older pilot, water
and valley views remain available.

## Starter grazing experiment

1. Leave **Grazers to release** at four. Starvation mortality and reproduction
   stay off unless you enable those experimental options.
2. Choose **Release grazers**, then **+30d**. Gold dots show grazer locations.
   Experiment shoot biomass should fall relative to the ungrazed control.
3. With **Inspect** active, click a gold dot or choose **Inspect grazer**.
   After the first simulated day the inspector shows mass, tissue, short-term
   energy and up to 14 completed feeding days.
4. Choose **Start drought** or **Clear central 4 × 4** on the experiment.
   The control keeps the scheduled weather and intact vegetation. Compare the
   valley means.
5. Choose **Save pair** before the intervention if you want the post-release
   starting point, or save after inspection. **Restore** reloads plants,
   animals, clock, feeding history and the comparison. Advance again to check
   that the replay matches.

If several grazers share a cell, their dots fan out and a count marks the
cell. Click the animal you want, or use **Inspect grazer** and the sharing
buttons in the inspector.

![Ecosystem lab at day 120](ecosystem_lab.png)

## Recreate the cleared plot

1. Choose **New world**, weather seed 0, the 12 × 12 grid and day 365.
   Choose **Create pair**. Both maps share a year of growth without dispersal.
   Both now use seeds and runners. Save the pair to reuse this starting point.
2. Choose **Clear central 4 × 4**. All living tissue moves to litter in the
   experiment. The control remains intact. Compare total shoots and litter.
3. Choose **Wet end** to reach day 545, the end of the next wet season.
   Read the two central patch counts for the experiment and control. A cell
   counts for a strategy if its shoot density exceeds 0.01 g/m².
4. Choose **+365d** to compare the same season one year later. Use
   **Fast grower**, **Conservative grower** and **Species composition** to
   distinguish the strategies. Continued occupancy can depend on new arrivals.
5. Restore the initial save. Repeat with **No dispersal**, or use **Barrier**
   and drag from row 5, column 5 through row 8, column 8 on the experiment.
   The yellow rectangle rejects all recruitment inside, including transfers
   from within. The donors still pay. One rectangle is supported at a time.
   Clear the patch and compare again. **Remove barrier** reopens the area.

## Two failed wet seasons

Restore the day 365 pair. Select 730 days and choose **Start drought**. Optionally
clear the centre too. Advance two full years with **+365d** twice. The control
received the same scheduled weather without exclusion. Choose **Wet end**
to inspect the first recovery season. **Resume rain** restores the scheduled
weather rather than adding an immediate rain pulse.

To test two cleared plots directly, clear the experiment first, choose
**Replace control**, then change dispersal or apply drought only to the
experiment. Replacing the control copies current pools, history, rainfall
exclusion and barrier. Both clocks advance together. Pause takes effect after
the current batch. New interventions apply to the experiment only.

## Reading the observations

- Point to either map to inspect the same cell on both. The two maps share
  colour limits. Values beyond a scale endpoint use its endpoint colour.
  Inspect a cell for its numeric value. Composition is the conservative
  share of shoot biomass. Orange is fast, green is conservative and grey
  indicates total shoots at or below 0.01 g/m².
- The day counter counts completed days. The calendar names the next model
  day. Rain and uptake describe the last completed step. History includes
  up to 730 days. It shows solid experiment and dashed control lines.
  Edits update maps immediately. Historical daily records remain unchanged.
- Soil water includes upper and deep stores. The history's water storage
  also includes surface water. Biomass measures plant mass per ground area.
  Coverage uses a reporting threshold and does not imply local extinction.
- Grid changes alter terrain sampling and movement distances. Use 12 × 12
  for the [recorded trials](Recolonisation.md). A 24 × 24 or 48 × 48 run
  is exploratory. Physical processes and demographic rates are synthetic.
- **Save pair** writes local ZIP checkpoints under `lab/saves/ecosystem`.
  The files include both complete simulation states and the comparison day.
  Display settings such as map layer and playback speed belong to the tab.

## Verification

From the repository root, build the frontend with `cd lab && npm run build`
in a subshell. With the server listening on port 8740, run
`node lab/ecosystem-test.cjs` using installed Chrome and Playwright. This
creates a local test checkpoint. The browser test exercises the linked maps,
editing, rain exclusion, replay, speed controls, rebranching, central plot and
mobile layout. Run `python3 -m unittest discover -s tests` for model and session tests.

## Compare grazing with an ungrazed control

The starter path above is the grazing comparison. Replacing the control copies
its animal state from the experiment along with the landscape. For an ungrazed
baseline, keep the original control.

## Inspect an individual grazer

With **Inspect** active, click a grazer's gold dot or choose it from
**Inspect grazer** beneath the maps. The list names the side, animal and cell.

The inspector shows current mass, remaining tissue as a share of the
mobilisable tissue pool, short-term energy, and the animal's row and column.
If other grazers share that cell, buttons select them. The table shows up to 14
completed days, newest first, including dry matter eaten and the part of
maintenance demand left unpaid after feeding and reserve use. A new grazer
has no feeding records until the next simulated day. Restoring a save also
restores its recorded feeding history.

## Watch births and deaths

The release controls include optional starvation mortality, protected travel
energy, and reproduction. To see births in a short run, create a 24 × 24
pair at day 120 with weather seed zero. Enable **Experimental reproduction**,
release four grazers and advance 60 days. Open **Experiment herd size history**
to compare recent counts with the birth log. Saves preserve offspring and
the parent condition streaks that govern subsequent births.
