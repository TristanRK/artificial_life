export type Frame = {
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
  ["Landscape", "g/m²", 26, land],
  ["Biomass", "g/m²", 26, ["fcf2d2", "afd060", "348959", "113d36"]],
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
];
export function values(f: Frame, i: number, control = false) {
  const c = f.cfg,
    N = c.n ** 2,
    offset = control ? 3 * N : 0,
    a = f.fields;
  const out = new Float32Array(N);
  for (let j = 0; j < N; j++) {
    const o = a[offset + j],
      w = a[offset + N + j],
      p = a[offset + 2 * N + j];
    out[j] =
      i < 2
        ? p
        : i === 2
          ? w
          : i === 3
            ? o
            : i === 4
              ? o *
                (c.feedback
                  ? (c.alpha * (p + c.k2 * c.bare)) / (p + c.k2)
                  : 1 / 9)
              : i === 5
                ? (c.conversion * c.uptake * p * w) / (c.k1 + w)
                : i === 6
                  ? c.mortality * p
                  : p - a[5 * N + j];
  }
  return out;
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
  return (f: Frame, layer: number) => {
    const n = f.cfg.n,
      vals = values(f, layer),
      [, , max, palette] = layers[layer];
    const rgb = palette.map((c) => c.match(/../g)!.map((v) => parseInt(v, 16)));
    const img = new ImageData(n, n);
    for (let j = 0; j < vals.length; j++) {
      let v = layer === 7 ? 0.5 + (0.5 * vals[j]) / max : vals[j] / max;
      if (layer === 0) v = Math.sqrt(v);
      const t = Math.max(0, Math.min(0.999999, v)) * (rgb.length - 1),
        k = Math.floor(t);
      const light =
        layer === 0
          ? 1 + 0.04 * Math.tanh(vals[(j + n) % vals.length] - vals[j])
          : 1;
      for (let b = 0; b < 3; b++)
        img.data[4 * j + b] =
          light * (rgb[k][b] + (t - k) * (rgb[k + 1][b] - rgb[k][b]));
      img.data[4 * j + 3] = 255;
    }
    if (gl) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    } else canvas.getContext("2d")!.putImageData(img, 0, 0);
  };
}
