import { useState } from "react";
import { layers, captions, Scale, range, prepare, Frame } from "./map";

function fmt(v: number) {
  return Math.abs(v) < 1e-12 ? "0" : String(+v.toPrecision(4));
}
export function Legend({
  i,
  data,
  scale,
  update,
}: {
  i: number;
  data: ReturnType<typeof prepare>;
  scale: Scale;
  update: (s: Scale) => void;
}) {
  const [, unit, , colors] = layers[i];
  const signed = i >= 7 && i <= 9;
  const [error, warn] = useState("");
  const { lo, hi, ticks, breaks, clipped, min, max } = data;
  function change(mode: string) {
    warn("");
    update(mode === "Custom" ? { mode, lo, hi } : { ...range(i), mode });
  }
  return (
    <div className="legend">
      {i === 11 ? (
        <div className="classes">
          {["Below " + fmt(breaks[0]), ...breaks.map((v) => "≥ " + fmt(v))].map(
            (v, k) => (
              <span key={v} style={{ borderTop: "9px solid #" + colors[k] }}>
                {v}
              </span>
            ),
          )}
        </div>
      ) : (
        <>
          <div className="row">
            <select
              aria-label="Colour scale"
              value={scale.mode}
              onChange={(e) => change(e.target.value)}
            >
              {["Fixed", "Automatic", "Logarithmic", "Custom"].map((m) => (
                <option key={m}>{m}</option>
              ))}
            </select>
            {scale.mode === "Automatic" && (
              <button onClick={() => change("Custom")}>Lock range</button>
            )}
            <b>{unit}</b>
          </div>
          {scale.mode === "Custom" && (
            <form
              className="group"
              onSubmit={(e) => {
                e.preventDefault();
                const d = new FormData(e.currentTarget),
                  high = Number(d.get("high")),
                  low = signed ? -high : Number(d.get("low"));
                if (
                  !Number.isFinite(high) ||
                  !Number.isFinite(low) ||
                  high <= low ||
                  (!signed && low < 0)
                )
                  return warn("Enter a valid increasing range.");
                warn("");
                update({ mode: "Custom", lo: low, hi: high });
              }}
            >
              {!signed && (
                <label>
                  Min{" "}
                  <input
                    name="low"
                    type="number"
                    required
                    step="any"
                    defaultValue={lo}
                  />
                </label>
              )}
              <label>
                {signed ? "± Limit" : "Max"}{" "}
                <input
                  name="high"
                  type="number"
                  required
                  step="any"
                  defaultValue={hi}
                />
              </label>
              <button>Apply</button>
              {error}
            </form>
          )}
          <div
            className="gradient"
            style={{
              background: "linear-gradient(90deg,#" + colors.join(",#") + ")",
            }}
          />
          <div className="ticks">
            {ticks.map((v, j) => (
              <span key={j}>{fmt(v)}</span>
            ))}
          </div>
          {scale.mode === "Automatic" && (
            <p>Rescales each frame. Lock the range to compare dates.</p>
          )}
          {clipped > 0 && (
            <p className="clip">
              {fmt((100 * clipped) / data.vals.length)}% outside the scale ·
              shown at the endpoints
            </p>
          )}
        </>
      )}
      <p>
        {captions[i]} · {unit}
      </p>
      <p>
        Current range {fmt(min)} – {fmt(max)} {unit}
        {max - min < 1e-5 * Math.max(1, max) ? " · Nearly uniform" : ""}
      </p>
    </div>
  );
}

export function Stats({
  f,
  threshold,
  change,
}: {
  f: Frame;
  threshold: number;
  change: (t: number) => void;
}) {
  const n = f.cfg.n ** 2,
    p = f.fields.subarray(2 * n, 3 * n);
  let sum = 0,
    min = Infinity,
    max = 0,
    above = 0;
  for (const v of p) {
    sum += v;
    min = Math.min(v, min);
    max = Math.max(v, max);
    if (v >= threshold) above++;
  }
  const sd = Math.sqrt(p.reduce((a, v) => a + (v - sum / n) ** 2, 0) / n);
  const r = f.last;
  function item(label: string, v: number, u = "") {
    return (
      <div className="row">
        <span>{label}</span>
        <b>
          {fmt(v)} {u}
        </b>
      </div>
    );
  }
  return (
    <div className="stats">
      <h2>Biomass distribution</h2>
      {item("Total", (sum * f.cfg.h ** 2) / 1000, "kg")}
      {item("Minimum", min, "g/m²")}
      {item("Maximum", max, "g/m²")}
      {item("Spatial SD", sd, "g/m²")}
      <label className="row">
        Threshold <output>{threshold} g/m²</output>
      </label>
      <input
        type="range"
        aria-label="Threshold"
        min=".1"
        max="10"
        step=".1"
        value={threshold}
        onChange={(e) => change(+e.target.value)}
      />
      {item("At or above", (100 * above) / n, "%")}
      {item("Below threshold", (100 * (n - above)) / n, "%")}
      <p>Cell percentages estimate distribution, not canopy cover.</p>
      {r && (
        <>
          <h2>Last completed day</h2>
          {item("Growth", r.growth, "g/m²")}
          {item("Mortality", r.mortality, "g/m²")}
          {item("Net growth", r.growth - r.mortality, "g/m²")}
          {item("Rain", r.rain, "mm")}
          {item("Uptake", r.uptake, "mm")}
          {item("Soil loss", r.soil_loss, "mm")}
          {item("Net water", r.rain - r.uptake - r.soil_loss, "mm")}
          <p>Cumulative water residual {r.water_error.toExponential(2)} mm</p>
        </>
      )}
    </div>
  );
}

export function Disturbances({
  f,
  send,
}: {
  f: Frame;
  send: (op: string, extra: object) => void;
}) {
  const [days, duration] = useState(30),
    [radius, size] = useState(7),
    [count, number] = useState(5),
    [loss, amount] = useState(50);
  return (
    <div className="stats">
      <h2>Disturbances</h2>
      <label className="row">
        Dry period <output>{days} days</output>
      </label>
      <input
        type="range"
        min="1"
        max="365"
        value={days}
        aria-label="Dry period"
        onChange={(e) => duration(+e.target.value)}
      />
      <button onClick={() => send("drought", { days: f.drought ? 0 : days })}>
        {f.drought ? "End dry period" : "Start dry period"}
      </button>
      <p>Rain returns to the slider value afterwards.</p>
      <h2>Random patches</h2>
      <label className="row">
        Count <output>{count}</output>
      </label>
      <input
        aria-label="Count"
        type="range"
        min="1"
        max="50"
        value={count}
        onChange={(e) => number(+e.target.value)}
      />
      <label className="row">
        Radius <output>{radius * 2} m</output>
      </label>
      <input
        aria-label="Patch radius"
        type="range"
        min="1"
        max="25"
        value={radius}
        onChange={(e) => size(+e.target.value)}
      />
      <label className="row">
        Biomass loss <output>{loss}%</output>
      </label>
      <input
        aria-label="Biomass loss"
        type="range"
        min="1"
        max="100"
        value={loss}
        onChange={(e) => amount(+e.target.value)}
      />
      <button
        onClick={() => send("disturb", { radius, count, fraction: loss / 100 })}
      >
        Apply patch loss
      </button>
    </div>
  );
}
