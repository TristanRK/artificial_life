export type Frame = {
  refDay: number;
  hasDelta: boolean;
  drought: number;
  last: Record<string, number> | null;
  day: number;
  seed: number;
  cfg: Record<string, number>;
  fork: number | null;
  history: number[][];
  baseline: number[];
  external: number[];
  saves: string[];
  note: string;
  error: boolean;
  fields: Float32Array;
};
export function decode(b: ArrayBuffer): Frame {
  const len = new DataView(b).getUint32(0, true);
  return {
    ...JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, len))),
    fields: new Float32Array(b.slice(4 + len)),
  };
}
const land = ["e1bb82", "ecd59a", "adba61", "66883f", "345d35", "133f30"];
const water = ["f5e7c0", "a1d8cd", "499cab", "1c536f", "112e51"];
export const layers: [string, string, number, string[]][] = [
  ["Landscape", "g/m²", 100, land],
  ["Biomass", "g/m²", 100, ["fcf2d2", "afd060", "348959", "113d36"]],
  ["Soil water", "mm", 7, water],
  ["Surface water", "mm", 12, water],
  ["Infiltration", "mm/d", 2, water],
  ["Growth", "g/m²/d", 7, land],
  ["Mortality", "g/m²/d", 7, ["fff2c7", "e4a448", "9c3529"]],
  [
    "Biomass change vs control",
    "g/m²",
    12,
    ["9f442c", "e79f65", "f8f4da", "6cad96", "085840"],
  ],
  [
    "Change since reference",
    "g/m²",
    30,
    ["9f442c", "e79f65", "f8f4da", "6cad96", "085840"],
  ],
  [
    "Last day · net change",
    "g/m²/d",
    3,
    ["9f442c", "e79f65", "f8f4da", "6cad96", "085840"],
  ],
  [
    "Water limitation",
    "%",
    100,
    ["184e67", "81c6bf", "f7efcc", "de8d46", "9b3722"],
  ],
  ["Biomass classes", "g/m²", 1, ["e5bf8c", "e9d88c", "87ae4c", "194d36"]],
  ["Local variation", "g/m²", 5, ["faf4d7", "8cbac0", "414979"]],
];
export const captions = [
  "Sand to dark green · sparse to dense biomass",
  "Cream to dark green · low to high biomass",
  "Sand to blue · dry to wet root zone",
  "Sand to blue · less to more surface water",
  "Sand to blue · slow to fast water entry",
  "Sand to green · low to high production",
  "Cream to red · low to high loss",
  "Orange below control · cream equal · green above",
  "Orange loss · cream unchanged · green gain",
  "Orange loss · cream unchanged · green gain",
  "Blue to red · fraction of potential uptake limited by soil water",
  "Biomass per cell · thresholds are descriptive",
  "Pale to purple · biomass SD in a 3 × 3 neighbourhood",
];
export function values(f: Frame, i: number) {
  const c = f.cfg,
    n = c.n,
    N = n * n,
    a = f.fields,
    ref = f.fork === null ? 3 * N : 6 * N;
  const out = new Float32Array(N);
  for (let j = 0; j < N; j++) {
    const o = a[j],
      w = a[N + j],
      p = a[2 * N + j];
    switch (i) {
      case 2:
        out[j] = w;
        break;
      case 3:
        out[j] = o;
        break;
      case 4:
        out[j] =
          o *
          (c.feedback ? (c.alpha * (p + c.k2 * c.bare)) / (p + c.k2) : 1 / 9);
        break;
      case 5:
        out[j] = (c.conversion * c.uptake * p * w) / (c.k1 + w);
        break;
      case 6:
        out[j] = c.mortality * p;
        break;
      case 7:
        out[j] = p - a[5 * N + j];
        break;
      case 8:
        out[j] = p - a[ref + j];
        break;
      case 9:
        out[j] = a[ref + N + j];
        break;
      case 10:
        out[j] = (100 * c.k1) / (c.k1 + w);
        break;
      case 12: {
        const x = j % n,
          y = Math.floor(j / n);
        let sum = 0,
          sq = 0;
        for (let dy = -1; dy <= 1; dy++)
          for (let dx = -1; dx <= 1; dx++) {
            const d =
              a[2 * N + ((y + n + dy) % n) * n + ((x + n + dx) % n)] - p;
            sum += d;
            sq += d * d;
          }
        out[j] = Math.sqrt(Math.max(0, sq / 9 - (sum / 9) ** 2));
        break;
      }
      default:
        out[j] = p;
    }
  }
  return out;
}

export type Scale = { mode: string; lo: number; hi: number };
export function range(i: number) {
  return {
    mode: i === 0 ? "Logarithmic" : "Fixed",
    lo: i >= 7 && i <= 9 ? -layers[i][2] : 0,
    hi: layers[i][2],
  };
}
export function prepare(
  f: Frame,
  i: number,
  setting: Scale,
  threshold: number,
) {
  const vals = values(f, i),
    signed = i >= 7 && i <= 9;
  let min = Infinity,
    max = -Infinity;
  for (const v of vals) {
    min = Math.min(min, v);
    max = Math.max(max, v);
  }
  let { lo, hi, mode } = setting;
  if (mode === "Automatic") {
    if (signed) {
      hi = Math.max(0.001, -min, max);
      lo = -hi;
    } else if (max - min < Math.max(1e-5, max * 1e-5)) {
      lo = 0;
      hi = Math.max(max, range(i).hi);
    } else {
      lo = min;
      hi = max;
    }
  }
  const log = mode === "Logarithmic";
  const transform = (v: number) =>
    log ? Math.sign(v) * Math.log1p(Math.abs(v)) : v;
  const start = transform(lo),
    span = transform(hi) - start;
  const ticks = Array.from({ length: 5 }, (_, j) => {
    const t = start + (span * j) / 4;
    return log ? Math.sign(t) * Math.expm1(Math.abs(t)) : t;
  });
  const breaks = [threshold, threshold * 5, threshold * 15];
  const fractions = new Float32Array(vals.length);
  let clipped = 0;
  for (let j = 0; j < vals.length; j++) {
    const v = vals[j];
    if (i === 11) {
      fractions[j] =
        (v < breaks[0] ? 0 : v < breaks[1] ? 1 : v < breaks[2] ? 2 : 3) / 3;
      continue;
    }
    if (v < lo || v > hi) clipped++;
    fractions[j] = (transform(v) - start) / span;
  }
  return { vals, fractions, lo, hi, ticks, breaks, clipped, min, max };
}
export function renderer(canvas: HTMLCanvasElement) {
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true });
  if (gl) {
    const program = gl.createProgram()!;
    function shader(type: number, src: string) {
      const s = gl!.createShader(type)!;
      gl!.shaderSource(s, "#version 300 es\n" + src);
      gl!.compileShader(s);
      gl!.attachShader(program, s);
    }
    shader(
      gl.VERTEX_SHADER,
      "out vec2 uv;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0.,1.);}",
    );
    shader(
      gl.FRAGMENT_SHADER,
      "precision highp float;in vec2 uv;uniform sampler2D tex;out vec4 color;void main(){color=texture(tex,uv);}",
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS))
      throw Error(gl.getProgramInfoLog(program)!);
    gl.useProgram(program);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  }
  return (f: Frame, layer: number, fractions: Float32Array) => {
    const n = f.cfg.n,
      [, , , palette] = layers[layer];
    const rgb = palette.map((c) => c.match(/../g)!.map((v) => parseInt(v, 16)));
    const img = new ImageData(n, n);
    for (let j = 0; j < fractions.length; j++) {
      const v = fractions[j];
      const t = Math.max(0, Math.min(0.999999, v)) * (rgb.length - 1),
        k = Math.floor(t);
      for (let b = 0; b < 3; b++)
        img.data[4 * j + b] = rgb[k][b] + (t - k) * (rgb[k + 1][b] - rgb[k][b]);
      img.data[4 * j + 3] = 255;
    }
    if (gl) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    } else canvas.getContext("2d")!.putImageData(img, 0, 0);
  };
}
