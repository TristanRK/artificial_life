import { Ecosystem } from "./ecosystem";
import { Valley } from "./valley";
import { Water } from "./water";
import { useMemo, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Play,
  Pause,
  RotateCcw,
  GitBranch,
  Save,
  FolderOpen,
  Leaf,
  CloudRain,
  SlidersHorizontal,
  Layers,
  MousePointer2,
  Sprout,
  Eraser,
  Activity,
  Mountain,
  Sun,
  Plus,
  Droplets,
  X,
} from "lucide-react";
import { Frame, decode, renderer, layers, prepare, range, Scale } from "./map";
import "./style.css";
import { Legend, Stats, Disturbances } from "./diagnostics";

const params: [string, string, number, number, string][] = [
  ["rain", "Rainfall", 4, 0.05, "mm/d"],
  ["alpha", "Infiltration", 0.5, 0.01, "/d"],
  ["surface", "Surface flow", 200, 5, "m²/d"],
  ["variation", "Rain variation", 1, 0.05, "fraction"],
  ["loss", "Soil water loss", 0.4, 0.01, "/d"],
  ["conversion", "Growth yield", 15, 0.5, "g/m²/mm"],
  ["uptake", "Water uptake", 0.08, 0.005, "mm·m²/g/d"],
  ["mortality", "Mortality", 0.5, 0.01, "/d"],
  ["spread", "Spread", 1, 0.01, "m²/d"],
];
const tools = ["Inspect", "Water", "Plant", "Clear"];
function Chart({ f }: { f: Frame }) {
  const series = f.history.map((r) => r[1]),
    top = Math.max(1, ...series, ...f.baseline) * 1.08;
  const path = (v: number[]) =>
    v
      .map(
        (y, i) =>
          (i ? "L" : "M") +
          (i * 250) / Math.max(1, v.length - 1) +
          "," +
          (100 - (y * 100) / top),
      )
      .join(" ");
  return (
    <>
      <svg
        viewBox="0 0 250 105"
        role="img"
        aria-label="Mean live biomass over time"
      >
        {[0, 50, 100].map((y) => (
          <path
            key={y}
            d={"M0 " + y + "h250"}
            stroke="#ddd"
            strokeDasharray="3 3"
          />
        ))}
        {series.length > 0 && (
          <path d={path(series) + " L250 100H0Z"} fill="#dfebda" />
        )}
        <path d={path(series)} fill="none" stroke="#207457" strokeWidth="2.5" />
        <path
          d={path(f.baseline)}
          fill="none"
          stroke="#c2783f"
          strokeWidth="2"
          strokeDasharray="4 3"
        />
      </svg>
      <div className="row muted">
        <span>Day {f.history[0]?.[0] ?? 0}</span>
        <span>Day {f.day}</span>
      </div>
    </>
  );
}
function Parameter({
  title,
  value,
  unit,
  max,
  step,
  disabled,
  update,
}: {
  title: string;
  value: number;
  unit: string;
  max: number;
  step: number;
  disabled: boolean;
  update: (v: number) => void;
}) {
  const [draft, change] = useState(value);
  function commit(e: React.SyntheticEvent<HTMLInputElement>) {
    const v = +e.currentTarget.value;
    if (v !== value) update(v);
  }
  return (
    <label className="parameter">
      <span className="row">
        {title}
        <output>
          {draft} <em>{unit}</em>
        </output>
      </span>
      <input
        aria-label={title}
        disabled={disabled}
        type="range"
        min={0}
        max={max}
        step={step}
        value={draft}
        onChange={(e) => change(+e.target.value)}
        onPointerUp={commit}
        onPointerCancel={() => change(value)}
        onKeyUp={commit}
      />
    </label>
  );
}
function App() {
  const [f, set] = useState<Frame>(),
    [layer, setLayer] = useState(0),
    [tool, pick] = useState(0),
    [radius, size] = useState(7),
    [playing, play] = useState(false),
    [speed, rate] = useState(5),
    [left, target] = useState(0),
    [busy, wait] = useState(false),
    [note, tell] = useState(""),
    [modal, show] = useState(""),
    [seed, seedSet] = useState("0"),
    [hover, point] = useState<number[]>(),
    [online, connect] = useState(true);
  const [scales, update] = useState<Record<number, Scale>>({});
  const [threshold, change] = useState(1);
  const scale = scales[layer] ?? range(layer);
  const data = useMemo(
    () =>
      f ? prepare(f, layer, scales[layer] ?? range(layer), threshold) : null,
    [f, layer, scales, threshold],
  );
  const previous = useRef(0);
  const socket = useRef<WebSocket | null>(null),
    canvas = useRef<HTMLCanvasElement>(null),
    draw = useRef<ReturnType<typeof renderer> | null>(null),
    stroke = useRef<number[][]>([]);
  function stop() {
    play(false);
    target(0);
  }
  function send(op: string, extra = {}) {
    if (socket.current?.readyState !== 1) return;
    wait(true);
    socket.current.send(JSON.stringify({ op, ...extra }));
  }
  useEffect(() => {
    const ws = (socket.current = new WebSocket(
      "ws://" + location.host + "/live",
    ));
    ws.binaryType = "arraybuffer";
    ws.onmessage = (e) => {
      const frame = decode(e.data);
      set(frame);
      wait(false);
      if (frame.error) stop();
      if (frame.note) tell(frame.note);
      if (!frame.hasDelta) setLayer((i) => (i === 9 ? 8 : i));
      if (frame.fork === null) setLayer((i) => (i === 7 ? 0 : i));
    };
    ws.onclose = () => {
      stop();
      connect(false);
      wait(false);
      tell("Disconnected. Reload to start a session or load a save.");
    };
    return () => ws.close();
  }, []);
  useEffect(() => {
    if (note && online) {
      const id = setTimeout(() => tell(""), 4500);
      return () => clearTimeout(id);
    }
  }, [note, online]);
  useEffect(() => {
    if (!f || !canvas.current) return;
    draw.current ??= renderer(canvas.current);
    draw.current(f, layer, data!.fractions);
  }, [f, layer, data]);
  useEffect(() => {
    if (!f || busy || (!playing && !left) || !online) return;
    const n = left ? Math.min(4, left) : speed === 0 ? 4 : 1;
    const t = setTimeout(
      () => {
        previous.current = performance.now();
        send("step", { days: n });
        if (left) target(left - n);
      },
      left || !speed
        ? 0
        : Math.max(0, 1000 / speed - (performance.now() - previous.current)),
    );
    return () => clearTimeout(t);
  }, [playing, left, busy, speed, f, online]);
  if (!f) return <p>{note || "Loading the living landscape…"}</p>;
  const frame = f,
    c = f.cfg,
    N = c.n * c.n,
    run = playing || left > 0;
  function mean(i: number) {
    return (
      frame.fields.subarray(i * N, (i + 1) * N).reduce((a, b) => a + b, 0) / N
    );
  }
  function locate(e: React.PointerEvent) {
    const r = e.currentTarget.getBoundingClientRect();
    const p = [
      (e.clientX - r.left) / r.width,
      (e.clientY - r.top) / r.height,
    ].map((a) => Math.min(c.n - 1, Math.max(0, Math.floor(c.n * a))));
    point(p);
    return p;
  }
  function select(i: number) {
    stop();
    pick(i);
  }
  const j = hover ? hover[1] * c.n + hover[0] : 0;
  const [label, unit] = layers[layer];
  const blocked = busy || !online;
  function reset(seed: number | null) {
    stop();
    send("reset", { seed });
    show("");
    setLayer(0);
    pick(0);
  }
  return (
    <>
      <header>
        <div className="brand">
          <span>
            <Mountain size={23} />
          </span>
          Artificial Life
          <a href="/#ecosystem" target="_blank" rel="noopener">Ecosystem ↗</a>
          <a href="/#valley" target="_blank" rel="noopener">Soil &amp; plants ↗</a>
          <a href="/#water" target="_blank" rel="noopener">
            Water &amp; terrain ↗
          </a>
        </div>
        <div className="group">
          <button
            onClick={() => {
              stop();
              show("new");
            }}
          >
            <Plus />
            New world
          </button>
          <button
            onClick={() => {
              stop();
              show("load");
            }}
          >
            <FolderOpen />
            Load
          </button>
          <button
            disabled={blocked}
            onClick={() => {
              stop();
              send("save");
            }}
          >
            <Save />
            Save
          </button>
        </div>
      </header>
      <div className="wrap">
        <div className="row title">
          <div>
            <small>DRYLAND EXPERIMENT &nbsp; / &nbsp; L01</small>
            <h1>Living landscape</h1>
          </div>
          <div className="group">
            <span className="status">
              {!online ? "Offline" : run ? "Running" : "Paused"}
            </span>
            <b>Day {f.day}</b>
            <span className="muted">Seed {f.seed}</span>
          </div>
        </div>
        <div className="transport row">
          <div className="group">
            <button
              className="green"
              disabled={!online}
              onClick={() => {
                pick(0);
                run ? stop() : play(true);
              }}
            >
              {run ? <Pause /> : <Play />}
              {run ? "Pause" : "Play"}
            </button>
            <button
              title="Reset world"
              aria-label="Reset world"
              onClick={() => {
                stop();
                show("reset");
              }}
            >
              <RotateCcw />
            </button>
            {[1, 30, 365].map((n) => (
              <button
                key={n}
                disabled={run || blocked}
                onClick={() => {
                  pick(0);
                  target(n);
                }}
              >
                +{n}d
              </button>
            ))}
          </div>
          <div className="group">
            {left > 0 && <span>{left}d left</span>}
            <select
              aria-label="Speed"
              value={speed}
              onChange={(e) => rate(+e.target.value)}
            >
              {[1, 5, 20, 0].map((s) => (
                <option key={s} value={s}>
                  {s ? s + " days/s" : "Max speed"}
                </option>
              ))}
            </select>
            <button
              disabled={blocked}
              onClick={() => {
                stop();
                if (f.fork !== null) show("replace");
                else send("branch");
              }}
            >
              <GitBranch />
              {f.fork !== null ? "Rebranch" : "Branch"}
            </button>
          </div>
        </div>
        <div className="layout">
          <aside>
            <h2>
              <SlidersHorizontal />
              Environment
            </h2>
            <fieldset disabled={blocked || run}>
              <div className="group">
                <button
                  disabled={f.drought > 0}
                  onClick={() => send("settings", { values: { rain: 0 } })}
                >
                  <Sun />
                  Drought
                </button>
                <button
                  disabled={f.drought > 0}
                  onClick={() => send("settings", { values: { rain: 1.1 } })}
                >
                  <CloudRain />
                  Restore rain
                </button>
              </div>
              {params.map(([k, title, m, step, u], idx) => (
                <div key={k}>
                  {idx === 5 && (
                    <h2>
                      <Leaf />
                      Vegetation
                    </h2>
                  )}
                  <Parameter
                    key={c[k]}
                    title={title}
                    value={c[k]}
                    unit={u}
                    max={m}
                    step={step}
                    disabled={k === "alpha" && !c.feedback}
                    update={(v) => send("settings", { values: { [k]: v } })}
                  />
                </div>
              ))}
              <label className="row">
                Infiltration feedback
                <input
                  type="checkbox"
                  key={String(c.feedback)}
                  defaultChecked={!!c.feedback}
                  onChange={(e) =>
                    send("settings", { values: { feedback: e.target.checked } })
                  }
                />
              </label>
              <Disturbances f={f} send={send} />
            </fieldset>
            <p>
              {run
                ? "Pause to change parameters or paint."
                : c.feedback
                  ? "Plants increase local infiltration."
                  : "Fixed infiltration at 1/9 per day."}
            </p>
          </aside>
          <section>
            <div className="row">
              <div className="group">
                <Layers />
                <select
                  aria-label="Map layer"
                  value={layer}
                  onChange={(e) => setLayer(+e.target.value)}
                >
                  {layers.map(([l], i) => (
                    <option
                      key={i}
                      value={i}
                      disabled={
                        (i === 7 && f.fork === null) || (i === 9 && !f.hasDelta)
                      }
                    >
                      {l}
                    </option>
                  ))}
                </select>
              </div>
              <span className="muted">400 × 400 m</span>
            </div>
            {f.drought > 0 && (
              <p className="clip">
                No rainfall · {f.drought} dry days left, then {c.rain} mm/day
              </p>
            )}
            <div
              className="map"
              onPointerDown={(e) => {
                e.currentTarget.setPointerCapture(e.pointerId);
                const p = locate(e);
                if (tool && !blocked) stroke.current = [p];
              }}
              onPointerMove={(e) => {
                const p = locate(e);
                const s = stroke.current;
                if (s.length && s.length < 500) {
                  const [x, y] = s[s.length - 1],
                    dx = p[0] - x,
                    dy = p[1] - y;
                  const count = Math.ceil(Math.hypot(dx, dy) / radius);
                  for (let i = 1; i <= count && s.length < 500; i++)
                    s.push([
                      Math.round(x + (dx * i) / count),
                      Math.round(y + (dy * i) / count),
                    ]);
                }
              }}
              onPointerLeave={() => point(undefined)}
              onPointerCancel={() => (stroke.current = [])}
              onPointerUp={() => {
                if (stroke.current.length)
                  send("brush", {
                    tool: tools[tool].toLowerCase(),
                    radius,
                    points: stroke.current,
                  });
                stroke.current = [];
              }}
            >
              <canvas
                ref={canvas}
                width={c.n}
                height={c.n}
                aria-label={label}
              />
              {hover && (
                <i
                  style={{
                    left: (hover[0] + 0.5) / 2 + "%",
                    top: (hover[1] + 0.5) / 2 + "%",
                    width: (tool ? radius : 1) + "%",
                  }}
                />
              )}
              <span className="scale">50 m</span>
            </div>
            <Legend
              key={layer}
              i={layer}
              data={data!}
              scale={scale}
              update={(s) => update({ ...scales, [layer]: s })}
            />
            <div className="group reference">
              <button disabled={blocked || run} onClick={() => send("pin")}>
                Set reference
              </button>
              <button onClick={() => setLayer(8)}>Since day {f.refDay}</button>
              <button disabled={!f.hasDelta} onClick={() => setLayer(9)}>
                Last day
              </button>
            </div>
            <div className="tools">
              {[MousePointer2, Droplets, Sprout, Eraser].map((Icon, i) => (
                <button
                  key={i}
                  className={i === tool ? "green" : ""}
                  onClick={() => select(i)}
                >
                  <Icon />
                  {tools[i]}
                </button>
              ))}
            </div>
            {tool > 0 ? (
              <label className="row">
                {["", "+5 mm", "+4 g/m²", "Remove plants"][tool]} · {radius * 2}{" "}
                m radius{" "}
                <input
                  aria-label="Brush radius"
                  type="range"
                  min="1"
                  max="25"
                  value={radius}
                  onChange={(e) => size(+e.target.value)}
                />
              </label>
            ) : (
              <p>
                {hover
                  ? "Cell " +
                    hover.join(", ") +
                    " · " +
                    data!.vals[j].toFixed(3) +
                    " " +
                    unit
                  : "Move across the map to inspect a cell."}
              </p>
            )}
          </section>
          <aside>
            <h2>
              <Activity />
              World averages
            </h2>
            {["Live biomass", "Soil water", "Surface water"].map((t, i) => (
              <div className="metric" key={i}>
                {t}
                <div>
                  {mean(2 - i).toFixed(2)} <em>{i ? "mm" : "g/m²"}</em>
                </div>
              </div>
            ))}
            <h2>Biomass history</h2>
            <Chart f={f} />
            <h2>
              <GitBranch />
              Control
            </h2>
            {f.fork === null ? (
              <p>
                Branch before editing. A copy will advance alongside this world
                with its original settings.
              </p>
            ) : (
              <>
                <p>Branched on day {f.fork}. Dashed line shows the control.</p>
                <b>{mean(5).toFixed(2)} g/m²</b>
                <p>Difference {(mean(2) - mean(5)).toFixed(3)} g/m²</p>
                <button onClick={() => setLayer(layer === 7 ? 0 : 7)}>
                  {layer === 7 ? "Show landscape" : "Compare maps"}
                </button>
              </>
            )}
            <Stats f={f} threshold={threshold} change={change} />
          </aside>
        </div>
        <footer>
          Periodic edges · 2 m cells · Theoretical model · Save before
          refreshing. Each tab has its own session.
        </footer>
      </div>
      {note && <div role="status">{note}</div>}
      {modal && (
        <div className="overlay">
          <section role="dialog">
            <div className="row">
              <h2>
                {
                  {
                    new: "New world",
                    load: "Load checkpoint",
                    replace: "Replace control?",
                    reset: "Reset world?",
                  }[modal]
                }
              </h2>
              <button aria-label="Close" onClick={() => show("")}>
                <X />
              </button>
            </div>
            <p>
              Unsaved {modal === "replace" ? "control" : "world"} changes will
              be lost.
            </p>
            {modal === "new" && (
              <label>
                Random seed{" "}
                <input
                  type="number"
                  value={seed}
                  onChange={(e) => seedSet(e.target.value)}
                />
              </label>
            )}
            {modal === "load" ? (
              f.saves.length ? (
                f.saves.map((name) => (
                  <button
                    disabled={blocked}
                    key={name}
                    onClick={() => {
                      send("load", { name });
                      show("");
                      pick(0);
                    }}
                  >
                    {name}
                  </button>
                ))
              ) : (
                <p>No checkpoints yet.</p>
              )
            ) : modal === "replace" ? (
              <button
                disabled={blocked}
                onClick={() => {
                  send("branch");
                  show("");
                }}
              >
                Replace control
              </button>
            ) : (
              <div className="group">
                <button
                  disabled={blocked}
                  onClick={() => reset(modal === "new" ? +seed : f.seed)}
                >
                  Start day 0
                </button>
                <button
                  disabled={blocked}
                  className="green"
                  onClick={() => reset(null)}
                >
                  Pilot · day 365
                </button>
              </div>
            )}
          </section>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  location.hash === "#ecosystem" ? <Ecosystem /> : location.hash === "#valley" ? <Valley /> : location.hash === "#water" ? <Water /> : <App />,
);
