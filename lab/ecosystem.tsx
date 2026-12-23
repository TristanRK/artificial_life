import { useEffect, useRef, useState } from "react";
import {
  Sprout,
  Play,
  Pause,
  Scan,
  Eraser,
  Fence,
  Save,
  GitBranch,
  CloudOff,
  Plus,
  X,
} from "lucide-react";
import "./ecosystem.css";

type GrazerDay = {
  day: number;
  condition: number | null;
  reserve_mj: number;
  intake_kg: number;
  unmet_mj: number;
};
type Grazer = {
  name: string;
  row: number;
  col: number;
  mass_kg: number;
  juvenile: boolean;
  tissue_mj: number;
  reserve_mj: number;
  traits: {
    body_kg: number;
    tissue_fraction: number;
    tissue_mj_per_kg: number;
  };
  history: GrazerDay[];
  starvation_streak: number;
};

type Plot = {
  grazers: Grazer[];
  births: { day: number; name: string; parent: string; energy_mj: number }[];
  population: [number, number][];
  deaths: { day: number; name: string; cause: string }[];
  layers: Record<string, number[]>;
  movement: string;
  barrier: number[] | null;
  dry: number;
  biomass: number;
  coverage: number;
  moisture: number;
  uptake: number;
  rain: number;
  residual: number;
  series: number[][];
};
type Frame = {
  reproduction_enabled: boolean;
  starvation_enabled: boolean;
  travel_protected: boolean;
  day: number;
  date: string;
  n: number;
  fork: number;
  seed: number;
  note: string;
  saves: string[];
  active: Plot;
  control: Plot;
};
function decodeFrame(message: string | ArrayBuffer) {
  if (typeof message === "string") return JSON.parse(message);
  const offset = 4 + new DataView(message).getUint32(0, true);
  const frame = JSON.parse(
    new TextDecoder().decode(new Uint8Array(message, 4, offset - 4)),
  );
  const values = new Float64Array(message, offset);
  let cursor = 0;
  function take(count: number) {
    const result = Array.from(values.subarray(cursor, cursor + count));
    cursor += count;
    return result;
  }
  for (const plot of [frame.active, frame.control]) {
    plot.layers = Object.fromEntries(
      plot.keys.map((key: string) => [key, take(frame.n * frame.n)]),
    );
    plot.series = Array.from({ length: plot.samples }, () => take(5));
  }
  if (cursor !== values.length)
    throw new Error("Unexpected ecosystem frame length");
  return frame;
}

type Send = (op: string, params?: Record<string, unknown>) => void;
const green = ["#f1e5cd", "#b8d687", "#559758", "#15543c"],
  blue = ["#f3ead7", "#97cbd0", "#3879a2", "#163656"];
const layers: Record<string, [string, string, string[], number]> = {
  total: ["Total shoots", "g/m²", green, 300],
  fast: [
    "Fast grower",
    "g/m²",
    ["#f5ead6", "#f9c476", "#d56a32", "#923718"],
    250,
  ],
  saver: ["Conservative grower", "g/m²", green, 250],
  composition: [
    "Species composition",
    "",
    ["#ce5a22", "#f7df9c", "#157260"],
    1,
  ],
  reserve: ["Reserves", "g/m²", ["#f8efda", "#d1b84f", "#775c12"], 60],
  buds: ["Dormant tissue", "g/m²", ["#eee6d9", "#b299c7", "#573976"], 6],
  litter: ["Litter", "g/m²", ["#f6ecd8", "#c19366", "#684431"], 600],
  water: ["Soil water", "mm", blue, 170],
  upper: ["Upper water", "mm", blue, 34],
  lower: ["Deep water", "mm", blue, 136],
  elevation: [
    "Elevation",
    "m",
    ["#265753", "#a8b888", "#bc986b", "#f9eedb"],
    0,
  ],
  soil: ["Soil texture", "", ["#e3c182", "#a69e76", "#ab634b"], 2],
};
const soils = ["Loamy sand", "Silt", "Silty clay"];
const fmt = (x: number) =>
  x !== 0 && Math.abs(x) < 0.01 ? "<0.01" : x.toFixed(2);
const moves: Record<string, string> = {
  both: "Seeds + runners",
  seeds: "Seeds",
  runners: "Runners",
  off: "No dispersal",
};
function cellMates(grazers: Grazer[], row: number, col: number) {
  return grazers.filter((animal) => animal.row === row && animal.col === col);
}
function markerPosition(grazer: Grazer, mates: Grazer[], n: number) {
  const left = ((grazer.col + 0.5) / n) * 100;
  const top = ((grazer.row + 0.5) / n) * 100;
  if (mates.length < 2) return { left: left + "%", top: top + "%" };
  const index = mates.findIndex((animal) => animal.name === grazer.name);
  const angle = -Math.PI / 2 + (2 * Math.PI * index) / mates.length;
  const radius = (100 / n) * 0.3;
  return {
    left: left + Math.cos(angle) * radius + "%",
    top: top + Math.sin(angle) * radius + "%",
  };
}
function colour(value: number, key: string, max: number) {
  const pal = layers[key][2];
  if (key === "soil") return pal[value];
  if (value < 0 && key === "composition") return "#dddcd6";
  const t = Math.max(0, Math.min(value / max, 1)) * (pal.length - 1),
    i = Math.min(Math.floor(t), pal.length - 2);
  return (
    "rgb(" +
    [1, 3, 5]
      .map((j) => {
        const a = parseInt(pal[i].slice(j, j + 2), 16),
          b = parseInt(pal[i + 1].slice(j, j + 2), 16);
        return Math.round(a + (b - a) * (t - i));
      })
      .join(",") +
    ")"
  );
}
function read(p: Plot, key: string, i: number) {
  const v = p.layers[key][i];
  if (key === "soil") return soils[v];
  if (key === "composition")
    return v < 0 ? "Bare" : Math.round(100 * v) + "% saver";
  return fmt(v) + " " + layers[key][1];
}
function GrazerInspector({
  plots,
  selected,
  select,
}: {
  plots: Plot[];
  selected: string;
  select: (key: string) => void;
}) {
  const options = plots.flatMap((plot, side) =>
    plot.grazers.map((animal) => ({
      animal,
      plot,
      side,
      key: side + ":" + animal.name,
      label:
        (side ? "Control" : "Experiment") +
        " grazer " +
        animal.name +
        " · row " +
        (animal.row + 1) +
        " · column " +
        (animal.col + 1),
    })),
  );
  if (!options.length) return null;
  const chosen = options.find((option) => option.key === selected);
  const grazer = chosen?.animal;
  const mates =
    grazer && chosen
      ? cellMates(chosen.plot.grazers, grazer.row, grazer.col).filter(
          (animal) => animal.name !== grazer.name,
        )
      : [];
  const capacity =
    grazer &&
    grazer.traits.body_kg *
      grazer.traits.tissue_fraction *
      grazer.traits.tissue_mj_per_kg;
  const percent = (condition: number | null) =>
    condition === null ? "—" : (100 * condition).toFixed(1) + "%";
  return (
    <section className="eco-grazer-inspector" aria-label="Grazer inspection">
      <label>
        Inspect grazer{" "}
        <select
          value={grazer ? selected : ""}
          onChange={(event) => select(event.target.value)}
        >
          <option value="">Choose a grazer</option>
          {options.map(({ key, label }) => (
            <option key={key} value={key}>
              {label}
            </option>
          ))}
        </select>
      </label>
      {grazer && (
        <>
          <p>
            {grazer.juvenile ? "Juvenile" : "Adult"} ·{" "}
            {grazer.mass_kg.toFixed(1)} kg body mass ·{" "}
            {percent(capacity ? grazer.tissue_mj / capacity : null)} tissue
            reserve · {grazer.reserve_mj.toFixed(2)} MJ short-term energy
          </p>
          <p>
            Row {grazer.row + 1} · Column {grazer.col + 1}
          </p>
          {mates.length > 0 && chosen && (
            <p className="eco-grazer-mates">
              Sharing this cell:{" "}
              {mates.map((animal) => (
                <button
                  type="button"
                  key={animal.name}
                  onClick={() => select(chosen.side + ":" + animal.name)}
                >
                  Grazer {animal.name}
                </button>
              ))}
            </p>
          )}
          {grazer.starvation_streak > 0 && (
            <p>
              Days at depleted tissue with unpaid maintenance:{" "}
              {grazer.starvation_streak}
            </p>
          )}
          {grazer.history.length ? (
            <div className="eco-grazer-history">
              <table>
                <caption>Last {grazer.history.length} completed days</caption>
                <thead>
                  <tr>
                    <th scope="col">Day</th>
                    <th scope="col">Tissue left</th>
                    <th scope="col">Short-term MJ</th>
                    <th scope="col">Intake (kg dry)</th>
                    <th scope="col">Unpaid maintenance (MJ)</th>
                  </tr>
                </thead>
                <tbody>
                  {[...grazer.history].reverse().map((record) => (
                    <tr key={record.day}>
                      <th scope="row">{record.day}</th>
                      <td>{percent(record.condition)}</td>
                      <td>{record.reserve_mj.toFixed(2)}</td>
                      <td>{record.intake_kg.toFixed(2)}</td>
                      <td>{record.unmet_mj.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p>Advance the simulation to record a feeding day.</p>
          )}
        </>
      )}
    </section>
  );
}

function WorldMap({
  p,
  active,
  layer,
  n,
  max,
  tool,
  send,
  index,
  inspect,
  locked,
  radius,
  selectedGrazer,
  selectGrazer,
}: {
  p: Plot;
  active: boolean;
  layer: string;
  n: number;
  max: number;
  tool: string;
  send: Send;
  index: number;
  inspect: (v: number) => void;
  locked: boolean;
  radius: number;
  selectedGrazer: string;
  selectGrazer: (name: string) => void;
}) {
  const ref = useRef<HTMLCanvasElement>(null),
    start = useRef(-1),
    last = useRef(-1),
    cells = useRef(new Set<number>());
  const [preview, setPreview] = useState<number[]>([]);
  function box(i: number, j: number) {
    return [
      Math.floor(Math.min(i, j) / n),
      Math.floor(Math.max(i, j) / n) + 1,
      Math.min(i % n, j % n),
      Math.max(i % n, j % n) + 1,
    ];
  }
  useEffect(() => {
    const ctx = ref.current!.getContext("2d")!,
      s = 768 / n;
    p.layers[layer].forEach((v, i) => {
      ctx.fillStyle = colour(v, layer, max);
      ctx.fillRect((i % n) * s, Math.floor(i / n) * s, s, s);
    });
    ctx.fillStyle = "#ad351895";
    if (tool === "Clear")
      preview.forEach((i) =>
        ctx.fillRect((i % n) * s, Math.floor(i / n) * s, s, s),
      );
    function outline(bounds: number[], color: string, dash: boolean) {
      const [y, b, x, r] = bounds;
      ctx.strokeStyle = color;
      ctx.lineWidth = 4;
      ctx.setLineDash(dash ? [12, 7] : []);
      ctx.strokeRect(x * s + 2, y * s + 2, (r - x) * s - 4, (b - y) * s - 4);
    }
    if (p.barrier) outline(p.barrier, "#ffdf37", true);
    if (tool === "Barrier" && preview.length) outline(preview, "#fff", true);
    outline(box(index, index), "#183d32", false);
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2;
    ctx.strokeRect(
      (index % n) * s + 4,
      Math.floor(index / n) * s + 4,
      s - 8,
      s - 8,
    );
  }, [p, layer, n, max, index, preview, tool]);
  const editable = active && !locked && tool !== "Inspect";
  function point(e: React.PointerEvent<HTMLCanvasElement>) {
    const r = e.currentTarget.getBoundingClientRect(),
      clamp = (v: number) => Math.min(n - 1, Math.max(0, Math.floor(v * n)));
    const x = clamp((e.clientX - r.left) / r.width),
      y = clamp((e.clientY - r.top) / r.height),
      i = y * n + x;
    inspect(i);
    if (start.current < 0 || !editable) return;
    if (tool === "Barrier") setPreview(box(start.current, i));
    else {
      const a = last.current < 0 ? i : last.current,
        dx = x - (a % n),
        dy = y - Math.floor(a / n),
        count = Math.max(1, Math.abs(dx), Math.abs(dy));
      for (let k = 0; k <= count; k++) {
        const cx = Math.round((a % n) + (dx * k) / count),
          cy = Math.round(Math.floor(a / n) + (dy * k) / count);
        for (
          let row = Math.max(0, cy - radius);
          row <= Math.min(n - 1, cy + radius);
          row++
        )
          for (
            let col = Math.max(0, cx - radius);
            col <= Math.min(n - 1, cx + radius);
            col++
          )
            cells.current.add(row * n + col);
      }
      setPreview([...cells.current]);
    }
    last.current = i;
  }
  function cancel() {
    start.current = last.current = -1;
    cells.current.clear();
    setPreview([]);
  }
  return (
    <div className="eco-map">
      <div className="eco-line">
        <b>{active ? "Experiment" : "Control"}</b>
        <span>{p.dry ? p.dry + " dry days left" : "Seasonal rain"}</span>
      </div>
      <div className="eco-map-surface">
        <canvas
          aria-label={active ? "Experiment map" : "Control map"}
          ref={ref}
          width="768"
          height="768"
          style={{
            cursor: editable ? "crosshair" : "default",
            touchAction: editable ? "none" : "auto",
          }}
          onPointerDown={(e) => {
            if (e.button !== 0) return;
            point(e);
            if (!editable) return;
            e.currentTarget.setPointerCapture(e.pointerId);
            const r = e.currentTarget.getBoundingClientRect();
            start.current =
              Math.floor(((e.clientY - r.top) / r.height) * n) * n +
              Math.floor(((e.clientX - r.left) / r.width) * n);
            point(e);
          }}
          onPointerMove={point}
          onPointerCancel={cancel}
          onPointerUp={(e) => {
            if (start.current >= 0 && editable) {
              point(e);
              if (tool === "Barrier")
                send("barrier", { box: box(start.current, last.current) });
              else send("clear", { cells: [...cells.current] });
            }
            cancel();
          }}
        />
        <div className="eco-grazer-markers">
          {p.grazers.map((grazer) => {
            const mates = cellMates(p.grazers, grazer.row, grazer.col);
            return (
              <button
                type="button"
                key={grazer.name}
                aria-label={
                  (active ? "Experiment" : "Control") +
                  " grazer " +
                  grazer.name +
                  (mates.length > 1 ? " · " + mates.length + " in cell" : "")
                }
                aria-pressed={selectedGrazer === grazer.name}
                disabled={tool !== "Inspect"}
                onClick={() => selectGrazer(grazer.name)}
                className="eco-grazer-marker"
                style={markerPosition(grazer, mates, n)}
              />
            );
          })}
          {p.grazers
            .filter(
              (grazer, index, herd) =>
                herd.findIndex(
                  (other) => other.row === grazer.row && other.col === grazer.col,
                ) === index,
            )
            .map((grazer) => {
              const mates = cellMates(p.grazers, grazer.row, grazer.col);
              if (mates.length < 2) return null;
              return (
                <span
                  key={"count-" + grazer.row + "-" + grazer.col}
                  className="eco-grazer-count"
                  style={{
                    left: ((grazer.col + 0.5) / n) * 100 + "%",
                    top: ((grazer.row + 0.5) / n) * 100 + "%",
                  }}
                >
                  {mates.length}
                </span>
              );
            })}
        </div>
      </div>
      <div className="eco-line">
        <span>
          {moves[p.movement]}
          {p.barrier ? " · barrier" : ""}
          {" · " +
            p.grazers.length +
            (p.grazers.length === 1 ? " grazer" : " grazers")}
        </span>
        <strong>{read(p, layer, index)}</strong>
      </div>
    </div>
  );
}
function Trend({ f }: { f: Frame }) {
  const [metric, setMetric] = useState("Shoots");
  const groups = metric === "Shoots" ? [1, 2] : [metric === "Uptake" ? 3 : 4],
    a = f.active.series,
    b = f.control.series;
  const max =
    Math.max(0.01, ...[...a, ...b].flatMap((r) => groups.map((g) => r[g]))) *
    1.08;
  const colours = ["", "#bf501f", "#146a50", "#2b7096", "#2b7096"];
  return (
    <section className="eco-trend">
      <div className="eco-line">
        <b>Daily history</b>
        <select
          aria-label="History metric"
          value={metric}
          onChange={(e) => setMetric(e.target.value)}
        >
          <option>Shoots</option>
          <option>Uptake</option>
          <option>Water storage</option>
        </select>
      </div>
      {a.length < 2 ? (
        <p>Advance two days to see trends.</p>
      ) : (
        <>
          <div className="eco-key">
            {metric === "Shoots" ? (
              <>
                <b style={{ color: colours[1] }}>Fast</b>
                <b style={{ color: colours[2] }}>Saver</b> g/m²
              </>
            ) : metric === "Uptake" ? (
              "mm/day"
            ) : (
              "mm"
            )}{" "}
            · Dashed lines show the control
          </div>
          <svg
            viewBox="0 0 600 138"
            width="100%"
            role="img"
            aria-label={metric + " history"}
          >
            {[0, 0.5, 1].map((q) => (
              <g key={q}>
                <path d={"M60 " + (115 - q * 100) + "H594"} stroke="#dfe6de" />
                <text x="50" y={119 - q * 100} textAnchor="end">
                  {(max * q).toFixed(max < 1 ? 3 : 1)}
                </text>
              </g>
            ))}
            {[a, b].flatMap((series, j) =>
              groups.map((g) => (
                <polyline
                  key={j + "-" + g}
                  points={series
                    .map(
                      (r, i) =>
                        60 +
                        (i * 534) / (a.length - 1) +
                        "," +
                        (115 - (100 * r[g]) / max),
                    )
                    .join(" ")}
                  stroke={colours[g]}
                  strokeWidth="2.2"
                  strokeDasharray={j ? "6 4" : undefined}
                  fill="none"
                />
              )),
            )}
            <text x="60" y="135">
              Day {a[0][0]}
            </text>
            <text x="594" y="135" textAnchor="end">
              Day {f.day}
            </text>
          </svg>
        </>
      )}
    </section>
  );
}
export function Ecosystem() {
  const socket = useRef<WebSocket | null>(null),
    pending = useRef(false);
  const [f, setFrame] = useState<Frame>(),
    [busy, setBusy] = useState(true),
    [run, play] = useState(false),
    [speed, setSpeed] = useState(5),
    [error, fail] = useState(""),
    [note, setNote] = useState("");
  const [layer, setLayer] = useState("total"),
    [tool, setTool] = useState("Inspect"),
    [radius, setRadius] = useState(0),
    [cell, inspect] = useState(65),
    [save, setSave] = useState(""),
    [modal, open] = useState(false);
  const [seed, setSeed] = useState(0),
    [size, setSize] = useState(12),
    [day, setDay] = useState(120),
    [duration, setDuration] = useState(730),
    [grazerCount, setGrazerCount] = useState(4),
    [grazerKey, setGrazerKey] = useState(""),
    [starvation, setStarvation] = useState(false),
    [protectTravel, setProtectTravel] = useState(false),
    [reproduction, setReproduction] = useState(false);
  useEffect(() => {
    const ws = new WebSocket("ws://" + location.host + "/ecosystem?format=f64");
    ws.binaryType = "arraybuffer";
    socket.current = ws;
    ws.onmessage = (e) => {
      const data = decodeFrame(e.data);
      pending.current = false;
      setBusy(false);
      if (data.error) {
        fail(data.error);
        play(false);
        return;
      }
      if (
        [data.active, data.control].some(
          (plot) =>
            !Array.isArray(plot?.grazers) ||
            !Array.isArray(plot?.deaths) ||
            !Array.isArray(plot?.births) ||
            !Array.isArray(plot?.population) ||
            plot.grazers.some(
              (grazer: Grazer) => !Array.isArray(grazer.history),
            ),
        )
      ) {
        fail(
          "This server is running an older version. Open Living Landscape.command to start the current version.",
        );
        play(false);
        return;
      }
      fail("");
      setFrame(data);
      if (data.note) setNote(data.note);
      if (data.note.startsWith("Saved "))
        setSave(data.note.slice("Saved ".length));
    };
    ws.onclose = () => {
      play(false);
      fail("Disconnected. Reload to reconnect.");
    };
    return () => ws.close();
  }, []);
  function send(op: string, params = {}) {
    if (pending.current || socket.current?.readyState !== 1) return;
    if (op === "reset") setGrazerKey("");
    pending.current = true;
    setBusy(true);
    setNote("");
    socket.current.send(JSON.stringify({ op, ...params }));
  }
  useEffect(() => {
    if (!run || busy) return;
    const id = setTimeout(() => send("advance", { days: speed }), 150);
    return () => clearTimeout(id);
  }, [run, busy, speed]);
  useEffect(() => {
    if (!note) return;
    const timer = setTimeout(() => setNote(""), 4500);
    return () => clearTimeout(timer);
  }, [note]);
  if (!f)
    return <div className="eco">{error || "Preparing paired landscapes…"}</div>;
  const a = f.active,
    c = f.control,
    n = f.n,
    index = Math.min(cell, n * n - 1),
    [title, unit, pal, limit] = layers[layer],
    max = limit || Math.max(...a.layers[layer], 1),
    locked = busy || run;
  const centre = Array.from(
    { length: 16 },
    (_, k) => (n / 2 - 2 + Math.floor(k / 4)) * n + n / 2 - 2 + (k % 4),
  );
  const activeCount = (p: Plot, key: string) =>
    centre.filter((i) => p.layers[key][i] > 0.01).length;
  const panels = [a, c],
    sum = (p: Plot, k: string) =>
      p.layers[k].reduce((v, b) => v + b, 0) / n / n;
  const stats: [string, string, (p: Plot) => number][] = [
    ["Shoot biomass", "g/m²", (p) => p.biomass],
    ["Fast grower", "g/m²", (p) => sum(p, "fast")],
    ["Saver", "g/m²", (p) => sum(p, "saver")],
    ["Cover > 0.01", "%", (p) => p.coverage],
    ["Soil water", "mm", (p) => p.moisture],
    ["Water uptake", "mm/d", (p) => p.uptake],
    ["Rain", "mm/d", (p) => p.rain],
  ];
  return (
    <div className="eco">
      <header>
        <div className="brand">
          <span>
            <Sprout />
          </span>
          Living Landscape
        </div>
        <div className="group">
          <a href="/" target="_blank" rel="noopener">
            All labs ↗
          </a>
          <button
            disabled={locked}
            onClick={() => {
              setSize(n);
              setSeed(f.seed);
              open(true);
            }}
          >
            <Plus />
            New world
          </button>
        </div>
      </header>
      <div className="eco-body">
        <div className="eco-line eco-heading">
          <div>
            <small>
              SEASONAL VALLEY · {n} × {n} · WEATHER {f.seed}
            </small>
            <h1>Ecosystem lab</h1>
          </div>
          <div>
            <b>{f.date}</b>
            <div>
              Day {f.day} · Paired at day {f.fork}
            </div>
          </div>
        </div>
        <section className="eco-line eco-transport">
          <div className="group">
            <button
              className="green"
              disabled={busy && !run}
              onClick={() => {
                setTool("Inspect");
                play(!run);
              }}
            >
              {run ? (
                <>
                  <Pause />
                  Pause
                </>
              ) : (
                <>
                  <Play />
                  Play
                </>
              )}
            </button>
            <select
              aria-label="Playback speed"
              value={speed}
              onChange={(e) => setSpeed(+e.target.value)}
            >
              {[1, 5, 15, 30].map((v) => (
                <option key={v} value={v}>
                  {v} d/step
                </option>
              ))}
            </select>
            {[1, 30, 365].map((days) => (
              <button
                key={days}
                disabled={locked}
                onClick={() => send("advance", { days })}
              >
                +{days}d
              </button>
            ))}
            <button
              disabled={locked}
              onClick={() =>
                send("advance", {
                  days: (180 - (f.day % 365) + 365) % 365 || 365,
                })
              }
            >
              Wet end
            </button>
          </div>
          <div className="group">
            <button disabled={locked} onClick={() => send("save")}>
              <Save />
              Save pair
            </button>
            <select
              aria-label="Checkpoint"
              value={save}
              onChange={(e) => setSave(e.target.value)}
            >
              <option value="">Checkpoints</option>
              {f.saves.map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
            <button
              disabled={!save || locked}
              onClick={() => {
                setTool("Inspect");
                send("load", { name: save });
              }}
            >
              Restore
            </button>
          </div>
        </section>
        {(note || error) && (
          <div role="status" className="eco-note">
            {error || note}
          </div>
        )}
        <div className="eco-grid">
          <section className="eco-maps">
            <div className="eco-line">
              <select
                aria-label="Map layer"
                value={layer}
                onChange={(e) => setLayer(e.target.value)}
              >
                {Object.entries(layers).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v[0]}
                  </option>
                ))}
              </select>
              <span>
                Row {Math.floor(index / n) + 1} · Column {(index % n) + 1}
              </span>
            </div>
            <div className="eco-pair">
              {panels.map((p, i) => (
                <WorldMap
                  key={i}
                  {...{
                    p,
                    n,
                    max,
                    layer,
                    send,
                    index,
                    inspect,
                    locked,
                    radius,
                    tool,
                  }}
                  selectedGrazer={
                    grazerKey.startsWith(i + ":") ? grazerKey.slice(2) : ""
                  }
                  selectGrazer={(name) => setGrazerKey(i + ":" + name)}
                  active={!i}
                />
              ))}
            </div>
            {layer === "soil" ? (
              <div className="eco-key">
                {soils.map((name, i) => (
                  <span key={name}>
                    <i style={{ background: pal[i] }} />
                    {name}
                  </span>
                ))}
              </div>
            ) : (
              <div className="eco-key">
                {layer === "composition" ? (
                  <>
                    <span>
                      <i style={{ background: "#dddcd6" }} />
                      Bare
                    </span>
                    Fast
                  </>
                ) : (
                  "0"
                )}
                <div
                  style={{
                    background:
                      "linear-gradient(to right," + pal.join(",") + ")",
                  }}
                />
                {layer === "composition"
                  ? "Saver"
                  : max.toFixed(limit ? 0 : 1) + "+ " + unit}
              </div>
            )}
            <div className="eco-hint">
              {tool === "Inspect"
                ? "Point to either map to compare " +
                  title.toLowerCase() +
                  " at the same cell. Click a gold grazer dot, or choose Inspect grazer, to follow one animal. Animals sharing a cell fan out so each dot stays selectable."
                : tool === "Clear"
                  ? "Drag on the experiment to transfer all living tissue to litter."
                  : "Drag a rectangle on the experiment to block arrivals inside it."}
            </div>
            {panels.map(
              (plot, side) =>
                plot.births.length > 0 && (
                  <details key={"births-" + side} open>
                    <summary>
                      {side ? "Control" : "Experiment"} births (
                      {plot.births.length})
                    </summary>
                    <ul>
                      {[...plot.births].reverse().map((birth) => (
                        <li key={birth.name}>
                          Day {birth.day} · {birth.name} from grazer{" "}
                          {birth.parent} · {birth.energy_mj.toFixed(2)} MJ
                          transferred
                        </li>
                      ))}
                    </ul>
                  </details>
                ),
            )}
            {panels.map(
              (plot, side) =>
                plot.population.length > 0 && (
                  <details key={"population-" + side}>
                    <summary>
                      {side ? "Control" : "Experiment"} herd size history
                    </summary>
                    <div className="eco-grazer-history">
                      <table>
                        <thead>
                          <tr>
                            <th scope="col">Day</th>
                            <th scope="col">Grazers</th>
                          </tr>
                        </thead>
                        <tbody>
                          {[...plot.population.slice(-14)]
                            .reverse()
                            .map(([day, size], i) => (
                              <tr key={i}>
                                <th scope="row">{day}</th>
                                <td>{size}</td>
                              </tr>
                            ))}
                        </tbody>
                      </table>
                    </div>
                  </details>
                ),
            )}
            {panels.map(
              (plot, side) =>
                plot.deaths.length > 0 && (
                  <details key={side} open>
                    <summary>
                      {side ? "Control" : "Experiment"} deaths (
                      {plot.deaths.length})
                    </summary>
                    <ul>
                      {[...plot.deaths].reverse().map((death) => (
                        <li key={death.name}>
                          Day {death.day} · Grazer {death.name} · {death.cause}
                        </li>
                      ))}
                    </ul>
                  </details>
                ),
            )}
            <GrazerInspector
              plots={panels}
              selected={grazerKey}
              select={setGrazerKey}
            />
          </section>
          <section className="eco-actions">
            <h2>Interventions</h2>
            <fieldset disabled={locked}>
              <small>EXPERIMENT ONLY</small>
              <label>
                Grazers to release{" "}
                <select
                  aria-label="Grazers to release"
                  value={grazerCount}
                  disabled={a.grazers.length > 0}
                  onChange={(e) => setGrazerCount(+e.target.value)}
                >
                  {Array.from({ length: 16 }, (_, i) => (
                    <option key={i + 1} value={i + 1}>
                      {i + 1}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={a.grazers.length ? f.starvation_enabled : starvation}
                  disabled={a.grazers.length > 0}
                  onChange={(event) => setStarvation(event.target.checked)}
                />{" "}
                Experimental starvation mortality (14 days)
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={
                    a.grazers.length ? f.travel_protected : protectTravel
                  }
                  disabled={a.grazers.length > 0}
                  onChange={(event) => setProtectTravel(event.target.checked)}
                />{" "}
                Protect travel energy
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={
                    a.grazers.length ? f.reproduction_enabled : reproduction
                  }
                  disabled={a.grazers.length > 0}
                  onChange={(event) => setReproduction(event.target.checked)}
                />
                Experimental reproduction
              </label>
              <button
                className="eco-wide"
                disabled={a.grazers.length > 0}
                onClick={() =>
                  send("release_grazers", {
                    count: grazerCount,
                    starvation,
                    protect_travel: protectTravel,
                    reproduction,
                  })
                }
              >
                Release grazers
              </button>
              <p>
                Starter: release four grazers, advance 30 days, inspect one
                animal, then save the pair. Starvation mortality and
                reproduction stay off unless you enable them. Those lifecycle
                rules remain experimental.
              </p>
              <div className="eco-buttons">
                {["Inspect", "Clear", "Barrier"].map((t, i) => (
                  <button
                    key={t}
                    aria-pressed={tool === t}
                    onClick={() => setTool(t)}
                  >
                    {[<Scan />, <Eraser />, <Fence />][i]}
                    {t}
                  </button>
                ))}
              </div>
              {tool === "Clear" && (
                <label>
                  Brush width{" "}
                  <select
                    aria-label="Brush width"
                    value={radius}
                    onChange={(e) => setRadius(+e.target.value)}
                  >
                    {[0, 1, 2].map((r) => (
                      <option value={r} key={r}>
                        {2 * r + 1} cells
                      </option>
                    ))}
                  </select>
                </label>
              )}
              <button
                className="eco-wide"
                onClick={() => {
                  setTool("Inspect");
                  inspect(centre[5]);
                  send("clear", { cells: centre });
                }}
              >
                <Eraser /> Clear central 4 × 4
              </button>
              {a.barrier && (
                <button onClick={() => send("barrier", { box: null })}>
                  Remove barrier
                </button>
              )}
              <label>
                Dispersal
                <select
                  aria-label="Dispersal"
                  value={a.movement}
                  onChange={(e) => send("movement", { mode: e.target.value })}
                >
                  {Object.entries(moves).map(([key, v]) => (
                    <option key={key} value={key}>
                      {v}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Rain exclusion
                <select
                  aria-label="Rain exclusion"
                  value={duration}
                  onChange={(e) => setDuration(+e.target.value)}
                >
                  {[30, 90, 180, 365, 730].map((d) => (
                    <option key={d} value={d}>
                      {d} days
                    </option>
                  ))}
                </select>
              </label>
              <button
                className="eco-wide"
                onClick={() => send("drought", { days: a.dry ? 0 : duration })}
              >
                <CloudOff />
                {a.dry ? "Resume rain" : "Start drought"}
              </button>
              <p>
                Seeds and runners use shoot biomass every 30 days during the
                first 180 days of each year. Barriers reject incoming plants.
                Donors still pay.
              </p>
              <button
                className="eco-wide"
                onClick={() => {
                  if (
                    confirm(
                      "Replace the control with an exact copy of the experiment, including all active interventions?",
                    )
                  )
                    send("branch");
                }}
              >
                <GitBranch />
                Replace control
              </button>
            </fieldset>
            <div className="eco-centre">
              <small>CENTRAL PATCH · ACTIVE CELLS</small>
              <table>
                <thead>
                  <tr>
                    <th>Of 16</th>
                    <th>Experiment</th>
                    <th>Control</th>
                  </tr>
                </thead>
                <tbody>
                  {["fast", "saver"].map((k) => (
                    <tr key={k}>
                      <td>{k === "fast" ? "Fast" : "Saver"}</td>
                      {panels.map((p, i) => (
                        <td key={i}>{activeCount(p, k)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
          <Trend f={f} />
          <section className="eco-stats">
            <table>
              <thead>
                <tr>
                  <th>Valley mean</th>
                  <th>Experiment</th>
                  <th>Control</th>
                </tr>
              </thead>
              <tbody>
                {stats.map(([name, u, get]) => (
                  <tr key={name}>
                    <td>
                      {name} <em>{u}</em>
                    </td>
                    {panels.map((p, i) => (
                      <td key={i}>{fmt(get(p))}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        </div>
        <p>
          Exploratory model · Cover counts cells above 0.01 g/m² of shoots.
          History shows up to 730 completed days. Map edits appear in history
          after the next step. Save before closing this tab.
        </p>
      </div>
      {modal && (
        <div className="eco-shade">
          <section role="dialog" aria-label="New ecosystem">
            <div className="eco-line">
              <b>New ecosystem</b>
              <button aria-label="Close" onClick={() => open(false)}>
                <X />
              </button>
            </div>
            <label>
              Weather seed
              <input
                type="number"
                min={0}
                max={999999}
                value={seed}
                onChange={(e) => setSeed(+e.target.value)}
              />
            </label>
            <label>
              Grid
              <select
                aria-label="Grid"
                value={size}
                onChange={(e) => setSize(+e.target.value)}
              >
                {[12, 24, 48].map((v) => (
                  <option key={v} value={v}>
                    {v} × {v}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Start
              <select
                aria-label="Start"
                value={day}
                onChange={(e) => setDay(+e.target.value)}
              >
                <option value={0}>Day 0</option>
                <option value={120}>Day 120</option>
                <option value={365}>Day 365</option>
              </select>
            </label>
            <p>
              Both worlds start together. Pre-growth uses no dispersal. This
              replaces the current pair.
            </p>
            <button
              className="green eco-wide"
              onClick={() => {
                send("reset", { seed, n: size, day });
                inspect(0);
                setTool("Inspect");
                open(false);
              }}
            >
              Create pair
            </button>
          </section>
        </div>
      )}
    </div>
  );
}
