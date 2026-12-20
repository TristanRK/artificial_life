import { useEffect, useRef, useState } from "react";
import {
  Mountain,
  CloudRain,
  Play,
  Pause,
  GitBranch,
  FolderOpen,
  Save,
  Layers,
  SlidersHorizontal,
  Droplets,
  Plus,
} from "lucide-react";
import {
  WaterFrame,
  plane,
  paint,
  maps,
  fieldIds,
  N,
  cells,
  soils,
  average,
} from "./waterMap";
import "./water.css";
import { WeatherSettings, Forecast } from "./weather";
const tools = {
  inspect: "Inspect",
  raise: "Raise",
  lower: "Carve",
  water: "Add water",
  sand: "Sand",
  silt: "Silt",
  clay: "Clay",
};
const kinds = ["valley", "basin", "slope", "flat"];
type Tool = keyof typeof tools;
const fmt = (x: number) => x.toFixed(2);
function Slider({
  text,
  value,
  max,
  min = 0,
  step = 1,
  unit,
  update,
}: {
  text: string;
  value: number;
  max: number;
  min?: number;
  step?: number;
  unit: string;
  update: (value: number) => void;
}) {
  return (
    <label>
      <span className="row">
        {text}
        <b>
          {value} {unit}
        </b>
      </span>
      <input
        aria-label={text}
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => update(+e.target.value)}
      />
    </label>
  );
}
function Trend({ f, shoots = false }: { f: WaterFrame; shoots?: boolean }) {
  const key = shoots ? "shoots" : "ponded",
    a = f.history.filter((r) => r[key] != null),
    max = Math.max(10, ...a.map((x) => x[key]));
  return (
    <>
      <h2>{shoots ? "Live shoot history" : "Surface history"}</h2>
      <svg
        viewBox="0 0 240 75"
        aria-label={shoots ? "Daily mean shoots" : "Daily mean ponded water"}
      >
        {[5, 37, 69].map((y) => (
          <path
            key={y}
            stroke="#ddd"
            strokeDasharray="3 3"
            d={"M0 " + y + "h240"}
          />
        ))}
        {a.length > 0 && (
          <polyline
            fill="none"
            stroke={shoots ? "#176633" : "#24748c"}
            strokeWidth="2"
            points={a
              .map((r, i) =>
                [
                  (240 * i) / Math.max(1, a.length - 1),
                  69 - (64 * r[key]) / max,
                ].join(","),
              )
              .join(" ")}
          />
        )}
      </svg>
      <div className="row muted">
        Day {a[0]?.day ?? 0} – {f.day}
        <span>
          0–{fmt(max)} {shoots ? "g/m²" : "mm"}
        </span>
      </div>
    </>
  );
}
export function Water() {
  const plantPending = useRef(false);
  const [remaining, advance] = useState(0);
  const [f, set] = useState<WaterFrame>(),
    [running, play] = useState(false),
    [busy, wait] = useState(false),
    [online, connected] = useState(true),
    [layer, choose] = useState(0),
    [tool, pick] = useState<Tool>("inspect"),
    [hover, point] = useState<number[]>(),
    [radius, size] = useState(5),
    [strength, height] = useState(0.8),
    [depth, water] = useState(30),
    [storm, pulse] = useState(40),
    [speed, rate] = useState(1),
    [note, tell] = useState(""),
    [modal, show] = useState(""),
    [kind, terrain] = useState("valley"),
    [seed, random] = useState(0),
    [soil, profile] = useState("mixed"),
    [legend, legendSet] = useState({ min: 0, max: 0, clipped: 0 });
  const ws = useRef<WebSocket | null>(null),
    canvas = useRef<HTMLCanvasElement>(null),
    stroke = useRef<number[][]>([]),
    pending = useRef(0);
  function stop() {
    play(false);
    advance(0);
  }
  function send(op: string, args = {}) {
    if (ws.current?.readyState !== 1) return;
    pending.current++;
    wait(true);
    ws.current.send(JSON.stringify({ op, ...args }));
  }
  useEffect(() => {
    const s = (ws.current = new WebSocket("ws://" + location.host + "/water"));
    s.binaryType = "arraybuffer";
    s.onmessage = (e) => {
      const b = e.data,
        len = new DataView(b).getUint32(0, true);
      const planting = plantPending.current;
      plantPending.current = false;
      const frame = JSON.parse(
        new TextDecoder().decode(new Uint8Array(b, 4, len)),
      ) as WaterFrame;
      frame.fields = new Float32Array(b.slice(4 + len));
      choose((i) =>
        (i === 10 && frame.fork === null) ||
        (i >= 11 && !frame.planted) ||
        (i === 17 && frame.controlShoots === null)
          ? 0
          : i,
      );
      if (planting && frame.planted) choose(11);
      if (frame.note) tell(frame.note);
      if (frame.error) stop();
      set(frame);
      pending.current = Math.max(0, pending.current - 1);
      wait(pending.current > 0);
    };
    s.onclose = () => {
      connected(false);
      stop();
      tell("Disconnected. Reload and load a saved catchment.");
    };
    return () => s.close();
  }, []);
  useEffect(() => {
    if (!f || (!running && !remaining) || busy || !online) return;
    const id = setTimeout(
      () => {
        const days = remaining ? Math.min(10, remaining) : speed;
        send("step", { days });
        if (remaining) advance(remaining - days);
      },
      !remaining && speed === 1 ? 300 : 25,
    );
    return () => clearTimeout(id);
  }, [f, running, busy, speed, online, remaining]);
  useEffect(() => {
    if (f && canvas.current) legendSet(paint(canvas.current, f, layer));
  }, [layer, f]);
  useEffect(() => {
    if (note && online) {
      const id = setTimeout(() => tell(""), 4000);
      return () => clearTimeout(id);
    }
  }, [note, online]);
  if (!f) return <p>{note || "Preparing terrain…"}</p>;
  const frame = f,
    s = f.settings,
    r = f.history.at(-1),
    active = running || remaining > 0,
    disabled = active || busy || !online;
  const change = (name: string, value: string | number) =>
    send("settings", { values: { [name]: value } });
  function locate(e: React.PointerEvent) {
    const box = e.currentTarget.getBoundingClientRect();
    const p = [
      (e.clientX - box.left) / box.width,
      (e.clientY - box.top) / box.height,
    ].map((t) => Math.max(0, Math.min(N - 1, Math.floor(t * N))));
    point(p);
    return p;
  }
  function toolSelect(t: Tool) {
    stop();
    pick(t);
    choose(
      t === "sand" || t === "clay" || t === "silt"
        ? 2
        : t === "inspect"
          ? layer
          : t === "water"
            ? 0
            : 1,
    );
  }
  function dialog(name: string) {
    stop();
    show(name);
  }
  const j = hover ? hover[1] * N + hover[0] : 0;
  const row = (name: string, x: number, unit = "mm") => (
    <div className="row stat">
      <span>{name}</span>
      <b>
        {fmt(x)} {unit}
      </b>
    </div>
  );
  const slider = (
    text: string,
    key: "rain" | "stage" | "demand" | "share",
    max: number,
    unit: string,
    min = 0,
    step = 1,
  ) => (
    <label className="row">
      {text}
      <input
        key={s[key]}
        aria-label={text}
        type="number"
        step={step}
        min={min}
        max={max}
        defaultValue={s[key]}
        onKeyDown={(e) => {
          if (e.key === "Enter") e.currentTarget.blur();
        }}
        onBlur={(e) => {
          if (!e.target.checkValidity() || e.target.value === "") {
            e.target.value = String(s[key]);
            return;
          }
          if (+e.target.value !== s[key]) change(key, +e.target.value);
        }}
      />
      {unit}
    </label>
  );
  return (
    <div className="hydro">
      <header>
        <div className="brand">
          <span>
            <Mountain />
          </span>
          Artificial Life
        </div>
        <div className="group">
          <a href="/" target="_blank" rel="noopener">
            Vegetation ↗
          </a>
          <button onClick={() => dialog("New catchment")}>
            <Plus />
            New
          </button>
          <button onClick={() => dialog("Load catchment")}>
            <FolderOpen />
            Load
          </button>
          <button disabled={disabled} onClick={() => send("save")}>
            <Save />
            Save
          </button>
        </div>
      </header>
      <div className="wrap">
        <div className="row title">
          <div>
            <small>SEASONAL ECOLOGY &nbsp; / &nbsp; H04</small>
            <h1>Water & terrain</h1>
          </div>
          <div className="group">
            <span className="status">
              {!online ? "Offline" : active ? "Running" : "Paused"}
            </span>
            <b>Day {f.day}</b>
            <span>
              {f.kind} · seed {f.seed}
            </span>
          </div>
        </div>
        <div className="transport row">
          <div className="group">
            <button
              className="green"
              disabled={!online}
              onClick={() => {
                pick("inspect");
                active ? stop() : play(true);
              }}
            >
              {active ? <Pause /> : <Play />}
              {active ? "Pause" : "Play"}
            </button>
            <button
              disabled={disabled}
              onClick={() => send("step", { days: 1 })}
            >
              +1d
            </button>
            <button
              disabled={disabled}
              onClick={() => send("step", { days: 10 })}
            >
              +10d
            </button>
            <button
              disabled={disabled}
              onClick={() => {
                pick("inspect");
                advance(365);
              }}
            >
              {remaining ? remaining + "d left" : "+1 year"}
            </button>
            <select
              aria-label="Playback"
              value={speed}
              onChange={(e) => rate(+e.target.value)}
            >
              <option value="1">Daily</option>
              <option value="5">Fast · 5d</option>
              <option value="10">Max · 10d</option>
            </select>
          </div>
          <div className="group">
            <button
              disabled={disabled}
              onClick={() => send("step", { days: 1, pulse: storm })}
            >
              <CloudRain />
              Storm +{storm} mm
            </button>
            <button
              disabled={disabled}
              onClick={() =>
                f.fork === null ? send("branch") : dialog("Replace control")
              }
            >
              <GitBranch />
              {f.fork === null ? "Branch" : "Rebranch"}
            </button>
          </div>
        </div>
        <div className="climateRibbon">
          <div>
            Next day <b>{f.nextDate}</b>
          </div>
          <div>
            Rain <b>{fmt(f.nextRain)} mm</b>
          </div>
          <div>
            Temperature{" "}
            <b>
              {f.forecast[0][2] === null ? "—" : fmt(f.forecast[0][2]) + " °C"}
            </b>
          </div>
          <div>
            Demand <b>{fmt(f.forecast[0][1])} mm</b>
          </div>
          {f.dryDays > 0 && <strong>Drought · {f.dryDays}d left</strong>}
        </div>
        <div className="layout">
          <aside>
            <h2>
              <SlidersHorizontal />
              Water inputs
            </h2>
            <fieldset disabled={disabled}>
              <select
                aria-label="Rain schedule"
                value={s.weather}
                onChange={(e) => change("weather", e.target.value)}
              >
                <option value="seasonal">Seasonal climate</option>
                {f.hasFile && <option value="csv">Imported year</option>}
                <option value="manual">Constant rain</option>
                <option value="frequent">50 × 10 mm / year</option>
                <option value="intense">25 × 20 mm / year</option>
              </select>
              {s.weather === "manual"
                ? slider("Daily rain", "rain", 100, "mm", 0, 0.1)
                : null}
              <WeatherSettings f={f} send={send} />
              <Slider
                text="Storm pulse"
                value={storm}
                max={100}
                min={1}
                unit="mm"
                update={pulse}
              />
              <p>
                Storm adds one pulse to the active world and advances one day.
              </p>
              {!["seasonal", "csv"].includes(s.weather) &&
                slider("Demand", "demand", 10, "mm/d", 0, 0.1)}
              {!f.planted && slider("Shallow share", "share", 1, "", 0, 0.05)}
              <h2>Drainage</h2>
              <select
                aria-label="Boundary"
                value={s.boundary}
                onChange={(e) => change("boundary", e.target.value)}
              >
                <option value="south">South outlet</option>
                <option value="closed">Closed edges</option>
                <option value="column">No routing · export excess</option>
              </select>
              {s.boundary === "south" &&
                slider("Outlet level", "stage", 20, "m", -10, 0.1)}
              <p>
                {s.boundary === "south"
                  ? "Water can exit at the bottom edge above the outlet level."
                  : s.boundary === "closed"
                    ? "Surface water stays inside. Deep drainage can still leave."
                    : "Each cell exports excess independently."}
              </p>
            </fieldset>
            <h2>Edit terrain</h2>
            <div className="brushes">
              {(Object.keys(tools) as Tool[]).map((t) => (
                <button
                  key={t}
                  className={tool === t ? "green" : ""}
                  onClick={() => toolSelect(t)}
                >
                  {tools[t]}
                </button>
              ))}
            </div>
            {tool !== "inspect" && (
              <Slider
                text="Radius"
                value={radius}
                max={24}
                min={1}
                unit={"cells · " + radius * 4 + " m"}
                update={size}
              />
            )}
            {(tool === "raise" || tool === "lower") && (
              <Slider
                text="Height"
                value={strength}
                max={5}
                min={0.1}
                step={0.1}
                unit="m"
                update={height}
              />
            )}
            {tool === "water" && (
              <Slider
                text="Depth"
                value={depth}
                max={100}
                min={1}
                unit="mm"
                update={water}
              />
            )}
            <p>
              Drag on the map while paused. Soil edits preserve available water.
            </p>
          </aside>
          <section>
            <div className="row">
              <div className="group">
                <Layers />
                <select
                  value={layer}
                  aria-label="Water layer"
                  onChange={(e) => choose(+e.target.value)}
                >
                  {maps.map(([l], i) => (
                    <option
                      key={l}
                      value={i}
                      disabled={
                        (i === 10 && f.fork === null) ||
                        (i >= 11 && !f.planted) ||
                        (i === 17 && f.controlShoots === null)
                      }
                    >
                      {l}
                    </option>
                  ))}
                </select>
              </div>
              <span className="muted">512 × 512 m</span>
            </div>
            <div
              className="map"
              onPointerDown={(e) => {
                e.currentTarget.setPointerCapture(e.pointerId);
                const pos = locate(e);
                if (!disabled && tool !== "inspect") stroke.current = [pos];
              }}
              onPointerMove={(e) => {
                const [a, b] = locate(e),
                  path = stroke.current;
                if (path.length) {
                  const [x, y] = path[path.length - 1],
                    num = Math.ceil(Math.hypot(a - x, b - y) / radius);
                  for (let i = 1; i <= num && path.length < 512; i++)
                    path.push([
                      Math.round(x + ((a - x) * i) / num),
                      Math.round(y + ((b - y) * i) / num),
                    ]);
                }
              }}
              onPointerLeave={() => point(undefined)}
              onPointerCancel={() => (stroke.current = [])}
              onPointerUp={() => {
                if (stroke.current.length)
                  send("paint", {
                    tool,
                    points: stroke.current,
                    radius,
                    strength: tool === "water" ? depth : strength,
                  });
                stroke.current = [];
              }}
            >
              <canvas
                width={N}
                height={N}
                ref={canvas}
                aria-label={maps[layer][0]}
              />
              {hover && (
                <i
                  style={{
                    left: ((hover[0] + 0.5) * 100) / N + "%",
                    top: ((hover[1] + 0.5) * 100) / N + "%",
                    width:
                      ((tool === "inspect" ? 1 : 2 * radius) * 100) / N + "%",
                  }}
                />
              )}
              <span className="scale">64 m</span>
            </div>
            {layer === 2 ? (
              <div className="classes">
                {soils.map((name, i) => (
                  <span
                    key={name}
                    style={{ borderTop: "10px solid #" + maps[2][2][i] }}
                  >
                    {name}
                  </span>
                ))}
              </div>
            ) : (
              <div className="row muted">
                {fmt(legend.min)}
                <div
                  className="bar"
                  style={{
                    background:
                      "linear-gradient(90deg,#" +
                      maps[layer][2].join(",#") +
                      ")",
                  }}
                />
                {fmt(legend.max)} {maps[layer][1]}
              </div>
            )}
            <p>
              {maps[layer][3]}
              {legend.clipped > 0
                ? " · " + legend.clipped + " cells beyond scale"
                : ""}
            </p>
            <div className="readout">
              {hover ? (
                <>
                  <b>
                    Cell {hover.join(", ")} · {soils[plane(f, 1)[j]]}
                  </b>{" "}
                  · {fmt(plane(f, 0)[j])} m<br />
                  {maps[layer][0]}{" "}
                  {layer === 2
                    ? ""
                    : fmt(plane(f, fieldIds[layer])[j]) +
                      " " +
                      maps[layer][1]}{" "}
                  · Shallow {fmt(plane(f, 3)[j])} mm · Deep{" "}
                  {fmt(plane(f, 4)[j])} mm
                </>
              ) : (
                "Inspect any cell to read its soil, elevation and water stores."
              )}
            </div>
            {r?.shoots != null && <Trend f={f} shoots />}
            <Forecast f={f} />
          </section>
          <aside>
            <h2>Vegetation</h2>
            {!f.planted ? (
              <>
                <button
                  disabled={disabled}
                  className="green"
                  onClick={() => {
                    send("plant");
                    plantPending.current = true;
                  }}
                >
                  Plant both groups
                </button>
                <p>
                  Replaces prescribed uptake with two competing root groups.
                  Choose seasonal climate for rainfall.
                </p>
              </>
            ) : (
              <>
                <div className="metric">
                  Live shoots
                  <div>
                    {fmt(average(plane(f, 10)))} <em>g/m²</em>
                  </div>
                </div>
                {[
                  "Shallow-rooted",
                  "Deep-rooted",
                  "Reserves",
                  "Dormant tissue",
                  "Litter",
                ].map((label, i) => (
                  <div key={label}>
                    {row(label, average(plane(f, i + 11)), "g/m²")}
                  </div>
                ))}
                {r?.growth != null && (
                  <>
                    {row("New growth", r.growth, "g/m²/d")}
                    {row("From reserves", r.regrowth, "g/m²/d")}
                    {row("To litter", r.mortality, "g/m²/d")}
                  </>
                )}
                {f.controlShoots !== null && (
                  <>
                    {row("Control shoots", f.controlShoots, "g/m²")}
                    <button onClick={() => choose(layer === 17 ? 11 : 17)}>
                      {layer === 17 ? "Show shoots" : "Compare shoots"}
                    </button>
                  </>
                )}
              </>
            )}
            <h2>
              <Droplets />
              Water stores
            </h2>
            <div className="metric">
              Total available water
              <div>
                {fmt(f.storage)} <em>mm</em>
              </div>
            </div>
            {row("Surface", average(plane(f, 2)))}
            {row("Shallow · 0–20 cm", average(plane(f, 3)))}
            {row("Deep · 20–100 cm", average(plane(f, 4)))}
            <h2>Last day</h2>
            {r ? (
              <>
                {row("Rain", r.rain)}
                {r.demand != null && row("Demand", r.demand)}
                {r.withheld > 0 && row("Withheld", r.withheld)}
                {r.unmet != null && row("Unmet demand", Math.max(0, r.unmet))}
                {row("Infiltration", r.entry)}
                {row("Deep recharge", r.recharge)}
                {row("Surface export", r.export)}
                {row("Deep drainage", r.drainage)}
                {row("Evaporation", r.evaporation)}
                {row("Root uptake", r.uptake)}
              </>
            ) : (
              <p>Advance to see fluxes.</p>
            )}
            <p>Balance residual {f.residual.toExponential(1)} mm</p>
            <Trend f={f} />
            <h2>Control</h2>
            {f.control === null ? (
              <p>Branch before editing to compare two futures.</p>
            ) : (
              <>
                {row("Stored · day " + f.day, f.control)}
                {row("Difference", f.storage - f.control)}
                {row("Next rain", f.controlRain!)}
                <button onClick={() => choose(layer === 10 ? 0 : 10)}>
                  {layer === 10 ? "Show catchment" : "Compare surface"}
                </button>
              </>
            )}
          </aside>
        </div>
        <footer>
          H04 · 4 m cells · Synthetic soils and plant traits · Save before
          refreshing.
        </footer>
      </div>
      {note && <div role="status">{note}</div>}
      {modal && (
        <div className="overlay">
          <section role="dialog">
            <div className="row">
              <h2>{modal}</h2>
              <button onClick={() => show("")}>Close</button>
            </div>
            <p>
              Unsaved {modal === "Replace control" ? "control" : "world"}{" "}
              changes will be lost.
            </p>
            {modal === "New catchment" ? (
              <>
                <label>
                  Terrain{" "}
                  <select
                    value={kind}
                    onChange={(e) => terrain(e.target.value)}
                  >
                    {kinds.map((k) => (
                      <option key={k}>{k}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Seed{" "}
                  <input
                    type="number"
                    min={0}
                    max={999999}
                    value={seed}
                    onChange={(e) => random(+e.target.value)}
                  />
                </label>
                <label>
                  Soil{" "}
                  <select
                    value={soil}
                    onChange={(e) => profile(e.target.value)}
                  >
                    <option value="mixed">Mixed</option>
                    {soils.map((s, i) => (
                      <option key={i} value={i}>
                        {s}
                      </option>
                    ))}
                  </select>
                </label>
                <button
                  className="green"
                  disabled={disabled}
                  onClick={() => {
                    send("new", {
                      kind,
                      seed,
                      soil: soil === "mixed" ? soil : +soil,
                    });
                    show("");
                    pick("inspect");
                    choose(0);
                  }}
                >
                  Create catchment
                </button>
              </>
            ) : modal === "Load catchment" ? (
              f.saves.length ? (
                f.saves.map((name) => (
                  <button
                    key={name}
                    disabled={disabled}
                    onClick={() => {
                      send("load", { name });
                      show("");
                      pick("inspect");
                      choose(0);
                    }}
                  >
                    {name}
                  </button>
                ))
              ) : (
                <p>No catchment saves yet.</p>
              )
            ) : (
              <button
                disabled={disabled}
                onClick={() => {
                  send("branch");
                  show("");
                }}
              >
                Replace control
              </button>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
