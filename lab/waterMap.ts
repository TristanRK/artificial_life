export const N = 128,
  cells = N * N;
export type WaterFrame = {
  planted: boolean;
  controlShoots: number | null;
  nextDate: string;
  hasFile: boolean;
  dryDays: number;
  nextYearRain: number;
  controlRain: number | null;
  forecast: [number, number, number | null, number][];
  day: number;
  seed: number;
  kind: string;
  settings: {
    annual: number;
    events: number;
    wet_days: number;
    climate_seed: number;
    temperature: number;
    amplitude: number;
    base_demand: number;
    rain: number;
    weather: string;
    stage: number;
    boundary: string;
    demand: number;
    share: number;
  };
  ledger: Record<string, number>;
  residual: number;
  history: Record<string, number>[];
  fork: number | null;
  control: number | null;
  storage: number;
  nextRain: number;
  saves: string[];
  note: string;
  error: boolean;
  fields: Float32Array;
};
export const soils = ["Loamy sand", "Silt", "Silty clay"];
const blue = ["f1e7c7", "9fd4cf", "488fb6", "123966"];
const green = ["f2dfb6", "afc869", "549848", "10553c"];
export const maps: [string, string, string[], string][] = [
  [
    "Catchment",
    "mm",
    ["a9e3ed", "4db5dc", "267ea7", "10345d"],
    "Terrain with blue water overlay · use Surface water for exact colours",
  ],
  [
    "Elevation",
    "m",
    ["334e3f", "72936a", "c8c88e", "ddbc88", "916544", "f7e9cf"],
    "Elevation above the model datum",
  ],
  [
    "Soil profile",
    "",
    ["e1bd81", "a5b88a", "aa6350"],
    "Soil types · click a profile brush to repaint",
  ],
  ["Surface water", "mm", blue, "Current depth of standing water"],
  ["Shallow water", "mm", blue, "Available water in the upper 20 cm"],
  ["Deep water", "mm", blue, "Available water from 20 cm to 1 m"],
  [
    "Flow paths",
    "mm/day",
    ["f7efd3", "86cab8", "168196", "252650"],
    "Total outgoing water per cell during the last day",
  ],
  ["Infiltration", "mm/day", blue, "Water entering the soil on the last day"],
  [
    "Deep recharge",
    "mm/day",
    blue,
    "Transfer from shallow to deep soil on the last day",
  ],
  ["Drainage", "mm/day", blue, "Water leaving the deep store on the last day"],
  [
    "Surface vs control",
    "mm",
    ["a35232", "f2edda", "1c80a7"],
    "Orange is drier · blue is wetter than the control",
  ],
  [
    "Live shoots",
    "g/m²",
    green,
    "Green shows live shoot mass across both groups",
  ],
  [
    "Shallow-rooted shoots",
    "g/m²",
    green,
    "85% of water requested from shallow soil",
  ],
  [
    "Deep-rooted shoots",
    "g/m²",
    green,
    "65% of water requested from deep soil",
  ],
  [
    "Root reserves",
    "g/m²",
    ["f8eaca", "d28d42", "6a3822"],
    "Stored mass available for regrowth and maintenance",
  ],
  [
    "Dormant tissue",
    "g/m²",
    ["f1e7c7", "a195c8", "462970"],
    "Viable buds capable of regrowth with reserves",
  ],
  [
    "Plant litter",
    "g/m²",
    ["f8eaca", "d28d42", "6a3822"],
    "Accumulated dead tissue",
  ],
  [
    "Shoots vs control",
    "g/m²",
    ["b45126", "f5f0d7", "176633"],
    "Orange shows fewer live shoots and green shows more than the control",
  ],
];
export const fieldIds = [
  2, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
];
export function plane(f: WaterFrame, id: number) {
  return f.fields.subarray(cells * id, cells * (id + 1));
}
export function average(a: Float32Array) {
  return a.reduce((x, y) => x + y, 0) / a.length;
}
export function paint(canvas: HTMLCanvasElement, f: WaterFrame, layer: number) {
  const ctx = canvas.getContext("2d")!,
    z = plane(f, 0),
    v = plane(f, fieldIds[layer]);
  const image = ctx.createImageData(N, N);
  const palette = (p: string[]) =>
    p.map((c) => c.match(/../g)!.map((x) => parseInt(x, 16)));
  const colors = palette(maps[layer][2]),
    earth = palette(maps[1][2]);
  const low = Math.min(...z),
    high = Math.max(...z),
    dz = Math.max(0.001, high - low);
  const min = layer === 1 ? low : layer === 10 || layer === 17 ? -100 : 0;
  const max =
    layer === 1
      ? high
      : [
          300, 0, 2, 300, 34, 136, 500, 25, 25, 25, 100, 200, 150, 150, 100, 10,
          500, 100,
        ][layer];
  let clipped = 0;
  for (let j = 0; j < cells; j++) {
    const a = v[j];
    if (a < min || a > max) clipped++;
    const t =
      Math.max(0, Math.min(0.999999, (a - min) / (max - min || 1))) *
      (colors.length - 1);
    const k = Math.floor(t);
    const u = Math.min(0.999999, (z[j] - low) / dz) * (earth.length - 1),
      q = Math.floor(u);
    const x = j % N,
      y = Math.floor(j / N);
    const dx = z[x > 0 ? j - 1 : j] - z[x < N - 1 ? j + 1 : j];
    const dy = z[y > 0 ? j - N : j] - z[y < N - 1 ? j + N : j];
    const shade = 1 + 0.22 * Math.tanh((dx + dy) * 2);
    const opacity = layer === 0 ? Math.min(1, Math.sqrt(a / 55)) : 1;
    for (let b = 0; b < 3; b++) {
      const ground =
        shade * (earth[q][b] + (earth[q + 1][b] - earth[q][b]) * (u - q));
      const colour = colors[k][b] + (colors[k + 1][b] - colors[k][b]) * (t - k);
      image.data[4 * j + b] = ground * (1 - opacity) + opacity * colour;
    }
    image.data[4 * j + 3] = 255;
  }
  ctx.putImageData(image, 0, 0);
  return { min, max, clipped };
}
