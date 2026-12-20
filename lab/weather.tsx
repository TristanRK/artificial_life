import { useState } from "react";
import { WaterFrame } from "./waterMap";

type Command = (op: string, data: object) => void;
const params = [
  ["annual", "Rain mm/year", 0, 3000, 1],
  ["events", "Rain events", 1, 365, 1],
  ["wet_days", "Wet season days", 1, 365, 1],
  ["climate_seed", "Weather seed", 0, 999999, 1],
  ["temperature", "Mean °C", -10, 45, 0.1],
  ["amplitude", "Amplitude °C", 0, 20, 0.1],
  ["base_demand", "mm/day at 22°C", 0, 15, 0.1],
] as const;

export function WeatherSettings({ f, send }: { f: WaterFrame; send: Command }) {
  const s = f.settings;
  const [error, warn] = useState("");
  const [days, setDays] = useState(30);
  return (
    <div className="weatherSettings">
      {s.weather === "seasonal" && (
        <form
          key={JSON.stringify(s)}
          onSubmit={(e) => {
            e.preventDefault();
            const values = Object.fromEntries(
              Array.from(new FormData(e.currentTarget), ([k, v]) => [
                k,
                Number(v),
              ]),
            );
            send("settings", { values });
          }}
        >
          {params.map(([k, label, min, max, step]) => (
            <label key={k} className="row">
              {label}
              <input
                required
                type="number"
                aria-label={label}
                name={k}
                defaultValue={s[k]}
                min={min}
                max={max}
                step={step}
              />
            </label>
          ))}
          <button className="green">Apply climate</button>
          <p>Synthetic year from 1 October. Warmer days increase demand.</p>
        </form>
      )}
      <details>
        <summary>Import daily weather</summary>
        <p>365 rows from 1 October, repeated each year. CSV columns in order</p>
        <code>day,rain_mm,demand_mm,temp_c</code>
        <input
          aria-label="Weather CSV"
          type="file"
          accept=".csv"
          onChange={async (e) => {
            const file = e.target.files?.[0];
            e.target.value = "";
            if (!file) return;
            if (file.size > 100000) {
              warn("File exceeds 100 kB");
              return;
            }
            warn("");
            try {
              send("weather_file", { text: await file.text() });
            } catch {
              warn("Unable to read CSV");
            }
          }}
        />
        {error}
      </details>
      <h2>Rain exclusion</h2>
      {f.dryDays === 0 && (
        <label className="row">
          Duration (days)
          <input
            aria-label="Dry days"
            type="number"
            min={1}
            max={730}
            value={days || ""}
            onChange={(e) => setDays(+e.target.value)}
          />
        </label>
      )}
      <button
        disabled={
          !f.dryDays && (!Number.isInteger(days) || days < 1 || days > 730)
        }
        onClick={() => send("drought", { days: f.dryDays ? 0 : days })}
      >
        {f.dryDays ? "End drought" : "Start drought"}
      </button>
      <p>
        {f.dryDays
          ? f.dryDays + " days remaining. "
          : "Scheduled rain stops temporarily. "}
        Manual storms still apply.
      </p>
    </div>
  );
}

const fmt = (x: number) => +x.toFixed(2);
function download(f: WaterFrame) {
  const rows = ["day,rain_mm,demand_mm,temp_c"];
  const start = (365 - (f.day % 365)) % 365;
  if (start !== 0 || f.forecast.some((a) => a[2] === null)) return;
  f.forecast.forEach(([rain, demand, temp], i) =>
    rows.push([i + 1, rain, demand, temp].join(",")),
  );
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([rows.join("\n") + "\n"], { type: "text/csv" }),
  );
  a.download = "weather-year-" + (1 + Math.floor(f.day / 365)) + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export function Forecast({ f }: { f: WaterFrame }) {
  const [index, focus] = useState(0);
  const rows = f.forecast;
  const [rain, demand, temp, scheduled] = rows[index];
  const date = new Date(Date.UTC(2000, 9, 1, ((f.day + index) % 365) * 24));
  const max = Math.max(1, ...rows.map((v) => v[3])),
    dmax = Math.max(1, ...rows.map((v) => v[1]));
  const loss = rows.reduce((t, v) => t + v[3] - v[0], 0);
  return (
    <div className="forecast">
      <div className="row">
        <b>Next 365 days</b>
        <span>{fmt(f.nextYearRain)} mm rain</span>
      </div>
      <div className="row muted">
        <span>Rain · 0–{fmt(max)} mm</span>
        <span>Demand · 0–{fmt(dmax)} mm</span>
      </div>
      <svg
        viewBox="0 0 365 86"
        role="img"
        aria-label="Rain bars and atmospheric demand line for upcoming days"
        onPointerMove={(e) => {
          const box = e.currentTarget.getBoundingClientRect();
          focus(
            Math.max(
              0,
              Math.min(
                364,
                Math.floor(((e.clientX - box.left) * 365) / box.width),
              ),
            ),
          );
        }}
        onPointerLeave={() => focus(0)}
      >
        <rect width={Math.min(f.dryDays, 365)} height={86} fill="#f2decf" />
        {rows.map(
          ([r, , , plan], i) =>
            plan > 0 && (
              <rect
                key={i}
                x={i}
                y={84 - (plan / max) * 79}
                height={(plan / max) * 79}
                width={1}
                fill={r ? "#257ea8" : "#c3a998"}
              />
            ),
        )}
        <polyline
          fill="none"
          stroke="#ad532a"
          strokeWidth="1.3"
          points={rows
            .map((r, i) => i + "," + (84 - (79 * r[1]) / dmax))
            .join(" ")}
        />
        <path d={"M" + index + " 0v86"} stroke="#1b4338" strokeWidth=".8" />
      </svg>
      <div className="muted">
        {date.toLocaleDateString("en-GB", {
          day: "numeric",
          month: "short",
          timeZone: "UTC",
        })}{" "}
        · Rain {fmt(rain)} mm · Demand {fmt(demand)} mm
        {temp !== null && " · " + fmt(temp) + " °C"}
        {scheduled > rain && " · " + fmt(scheduled - rain) + " mm withheld"}
      </div>
      {f.dryDays > 0 && (
        <p className="clip">
          {f.dryDays} dry days left · {fmt(loss)} mm withheld in this window.
          Shading marks the drought.
        </p>
      )}
      {temp !== null && f.day % 365 === 0 && (
        <button onClick={() => download(f)}>Export weather CSV</button>
      )}
    </div>
  );
}
