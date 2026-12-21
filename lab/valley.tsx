import { useEffect, useRef, useState } from "react";
import "./valley.css";

type Metrics = Record<string, number>;
type Plot = {
  layers: Record<string, number[]>;
  metrics: Metrics;
  annual: Metrics[];
};
type Frame = {
  recovery: boolean;
  mode: string;
  weather: number;
  pattern: number;
  day: number;
  plots: Plot[];
};
const modes: Record<string, string> = {
  flat: "Texture reference",
  proxy: "Field association",
  mild: "Mild patches",
  patch: "Moderate patches",
  shuffle: "Shuffled patches",
  wide: "Extreme patches",
  pore: "Reduced pore space",
  slow: "Half conductivity",
  compact: "Compacted soil",
};
const layers: Record<string, string> = {
  occupancy: "Root groups",
  shallowState: "Shallow · survival",
  deepState: "Deep · survival",
  shoots: "Live shoots",
  shallow: "Shallow group mass",
  deep: "Deep group mass",
  conductivity: "Relative conductivity",
  moisture: "Soil water · both layers",
  entry: "Infiltration · year to date",
  drain: "Deep drainage · year to date",
  flow: "Outgoing surface flow · year to date",
};
const occupancyLabels = ["Neither", "Shallow only", "Deep only", "Both"];
const occupancyColors = ["#efe9d9", "#e99a48", "#427ca8", "#348254"];
const metrics = [
  ["shallow_area", "Shallow area"],
  ["deep_area", "Deep area"],
  ["shared", "Shared area"],
  ["peak", "Peak shoots"],
  ["entry", "Infiltration"],
  ["drainage", "Drainage"],
  ["export", "Outlet export"],
  ["uptake", "Plant uptake"],
];
function format(key: string, v: number) {
  return key.endsWith("_area") || key === "shared"
    ? (100 * v).toFixed(1) + "%"
    : v.toFixed(1) + (key === "peak" ? " g/m²" : " mm");
}
export function Valley() {
  const socket = useRef<WebSocket | null>(null);
  const [f, set] = useState<Frame>(),
    [busy, wait] = useState(true),
    [goal, run] = useState(0),
    [error, fail] = useState("");
  const [layer, show] = useState("conductivity"),
    [cell, inspect] = useState(65);
  useEffect(() => {
    const ws = new WebSocket("ws://" + location.host + "/valley");
    socket.current = ws;
    ws.onmessage = (e) => {
      const data = JSON.parse(e.data);
      if (data.error) {
        fail(data.error);
        return;
      }
      set(data);
      wait(false);
    };
    ws.onclose = () =>
      fail(
        (old) => old || "Connection closed. Reload to start a new comparison.",
      );
    return () => ws.close();
  }, []);
  function send(msg: object) {
    wait(true);
    socket.current!.send(JSON.stringify(msg));
  }
  useEffect(() => {
    if (!f || busy || error || !goal) return;
    if (f.day >= goal) {
      run(0);
      return;
    }
    const timer = setTimeout(
      () => send({ days: Math.min(30, goal - f.day, 365 - (f.day % 365)) }),
      100,
    );
    return () => clearTimeout(timer);
  }, [f, busy, error, goal]);
  if (error || !f)
    return <p className="valley">{error || "Preparing matched valleys…"}</p>;
  const { day, plots, mode, weather, pattern, recovery } = f;
  const year = Math.max(1, Math.ceil(day / 365));
  const reset = (change: object) =>
    send({ action: "reset", mode, weather, pattern, recovery, ...change });
  const survival = layer.endsWith("State");
  const group = layer.replace("State", "");
  const groups = survival
    ? ["Absent", "Residual tissue", "Dormant proxy", "Active shoots"]
    : occupancyLabels;
  const colors = survival
    ? ["#ece7d8", "#bb8a65", "#7763ab", "#198252"]
    : occupancyColors;
  const cat = survival || layer === "occupancy";
  const biomass = ["shallow", "deep", "shoots"].includes(layer);
  const unit = layer === "conductivity" ? "×" : biomass ? " g/m²" : " mm";
  const max = Math.max(0.01, ...plots.flatMap((p) => p.layers[layer]));
  const ramp = biomass ? "#1b724c" : "#185482";
  const value = (v: number) => (cat ? groups[v] : v.toFixed(2) + unit);
  const locked = busy || !!goal;
  return (
    <div className="valley">
      <div className="vhead">
        <div>
          <a href="/" target="_blank" rel="noopener">
            Living Landscape
          </a>{" "}
          / Paired experiment
          <h1>Soil &amp; plants</h1>
        </div>
        <div>
          <strong>
            Year {year} · Day {day - (year - 1) * 365}
          </strong>
          <br />
          Rain this year · {plots[0].metrics.rain.toFixed(1)} mm
        </div>
      </div>
      <div className="vcontrols">
        <label>
          Experiment
          <select
            disabled={locked}
            value={recovery ? "gap" : "soil"}
            onChange={(e) => {
              const gap = e.target.value === "gap";
              show(gap ? "occupancy" : "conductivity");
              reset({ recovery: gap });
            }}
          >
            <option value="soil">Soil comparison</option>
            <option value="gap">Gap recovery</option>
          </select>
        </label>
        <label>
          Soil scenario
          <select
            disabled={locked}
            value={mode}
            onChange={(e) => reset({ mode: e.target.value })}
          >
            {Object.entries(modes).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </label>
        {["Weather", "Pattern"].map((name, i) => (
          <label key={name}>
            {name}
            <select
              disabled={
                locked ||
                !!(i && ["flat", "compact", "slow", "pore"].includes(mode))
              }
              value={i ? pattern : weather}
              onChange={(e) => reset({ [name.toLowerCase()]: +e.target.value })}
            >
              {[0, 1, 2].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
        ))}
        <button onClick={() => reset({})} disabled={locked}>
          Reset
        </button>
        <button
          disabled={locked || day === 3650}
          onClick={() => send({ days: 1 })}
        >
          +1 day
        </button>
        <button
          disabled={locked || day === 3650}
          onClick={() => run(day + 365 - (day % 365))}
        >
          Year end
        </button>
        <button
          className="green"
          disabled={!goal && (busy || day === 3650)}
          onClick={() => run(goal ? 0 : 3650)}
        >
          {goal ? "Pause" : day === 3650 ? "Complete" : "Run decade"}
        </button>
      </div>
      <p>
        {recovery ? (
          "Both valleys use identical soil and weather. The central 16 cells are cleared on day 1 of year 2. From then on, seeds move one cell or stay local on day 120 each year. Changing settings restarts both valleys."
        ) : (
          <>
            Changing soil or seeds restarts both valleys. Each receives the same
            35 storms per year. Compaction halves conductivity and reduces pore
            space by five percentage points.
          </>
        )}
      </p>
      <div className="vpanel">
        <div className="vcontrols">
          <select
            aria-label="Map layer"
            value={layer}
            onChange={(e) => show(e.target.value)}
          >
            {Object.entries(layers).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
          {cat ? (
            groups.map((g, i) => (
              <span key={g}>
                <i style={{ background: colors[i] }} />
                {g}
              </span>
            ))
          ) : (
            <span>
              0{" "}
              <i
                style={{
                  width: 100,
                  background: "linear-gradient(90deg,#f6f1dc," + ramp + ")",
                }}
              />{" "}
              {value(max)} · shared scale per frame
            </span>
          )}
        </div>
        <div className="vgrid">
          {plots.map((p, i) => (
            <div key={i}>
              <h3>
                {recovery
                  ? i
                    ? "Local seeds"
                    : "Moving seeds"
                  : i
                    ? "Texture reference"
                    : modes[mode]}
              </h3>
              <div className="vmap">
                {p.layers[layer].map((v, j) => (
                  <div
                    key={j}
                    onPointerEnter={() => inspect(j)}
                    onClick={() => inspect(j)}
                    className={cell === j ? "selected" : ""}
                    style={{
                      boxShadow:
                        recovery &&
                        j % 12 >= 4 &&
                        j % 12 < 8 &&
                        j >= 48 &&
                        j < 96
                          ? "inset 0 0 0 1px #36273f"
                          : undefined,
                      background: cat
                        ? colors[v]
                        : "color-mix(in srgb," +
                          ramp +
                          " " +
                          (100 * v) / max +
                          "%,#f6f1dc)",
                    }}
                  />
                ))}
              </div>
              <p>
                Row {1 + Math.floor(cell / 12)} · Col {1 + (cell % 12)} ·{" "}
                <b>{value(p.layers[layer][cell])}</b>
              </p>
              {survival && (
                <p>
                  {["Shoot", "Reserve", "Buds"].map((pool) => (
                    <span key={pool}>
                      {pool}{" "}
                      {Number(p.layers[group + pool][cell].toPrecision(3))}{" "}
                    </span>
                  ))}
                  g/m²
                </p>
              )}
            </div>
          ))}
          <div>
            <h3>Valley comparison</h3>
            <table>
              <thead>
                <tr>
                  <th>Metric</th>
                  <th>{recovery ? "Moving" : "Scenario"}</th>
                  <th>{recovery ? "Local" : "Reference"}</th>
                </tr>
              </thead>
              <tbody>
                {recovery && (
                  <tr>
                    <td>Gap occupied</td>
                    {plots.map((p, i) => (
                      <td key={i}>{p.metrics.gap} / 16</td>
                    ))}
                  </tr>
                )}
                {metrics.map(([k, label]) => (
                  <tr key={k}>
                    <td>{label}</td>
                    {plots.map((p, i) => (
                      <td key={i}>{format(k, p.metrics[k])}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
            <p>
              {recovery && "Gap counts use combined living mass. "}Area counts
              cells above 0.01 g/m² of shoots, reserves and buds per group. Peak
              and water totals cover the current year to date.
            </p>
          </div>
        </div>
        <small>
          96 × 96 m · 8 m cells · South outlet ↓ · Hover or tap a cell to
          compare.{" "}
          {survival
            ? "Active means at least 0.01 g/m² of shoots. Below that, purple marks cells with both buds and reserves. Brown marks other living traces. Absent means zero living mass in this group."
            : layer === "flow"
              ? "Flow sums water leaving each cell, including water that enters another cell."
              : layer === "conductivity"
                ? "Conductivity is relative to each underlying texture."
                : "Soil properties remain fixed throughout the decade."}
        </small>
      </div>
      <div className="vpanel">
        <h3>
          Year-end record ·{" "}
          {recovery ? "moving / local" : "scenario / reference"}
        </h3>
        {plots[0].annual.length ? (
          <table>
            <thead>
              <tr>
                <th>Year</th>
                {recovery && <th>Gap cells</th>}
                {metrics.slice(0, 4).map(([k, l]) => (
                  <th key={k}>{l}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {plots[0].annual.map((_, i) => (
                <tr key={i}>
                  <td>{i + 1}</td>
                  {recovery && (
                    <td>{plots.map((p) => p.annual[i].gap).join(" / ")}</td>
                  )}
                  {metrics.slice(0, 4).map(([k]) => (
                    <td key={k}>
                      {plots.map((p) => format(k, p.annual[i][k])).join(" / ")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p>
            Advance to year end to record plant persistence and peak biomass.
          </p>
        )}
      </div>
    </div>
  );
}
