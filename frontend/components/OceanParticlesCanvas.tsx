"use client";

import React, { useEffect, useRef } from "react";

export interface OceanPreset {
  /** Overall swell amplitude (0.5 = calm, 1.5 = towering swells) */
  amplitude: number;
  /** Secondary cross-wave choppiness / marolas */
  chop: number;
  /** Wave travel speed multiplier */
  speed: number;
  /** Crest sharpness / steepness */
  steepness: number;
  /** Specular sun-path horizontal angle */
  lightX: number;
  /** Subtle horizon elevation offset */
  horizonLift: number;
}

interface OceanParticlesCanvasProps {
  preset: OceanPreset;
  className?: string;
}

/**
 * Shared ocean physics & organic procedural noise used by BOTH passes:
 * - Pass 1 (OCEAN): Solid dark liquid water mesh with Z-buffer occlusion, wet Fresnel sheen & horizon melt
 * - Pass 2 (FOAM): Advected organic foam ribbons + breaking crest glitter + sunlit specular droplets
 */
const SHARED_OCEAN_GLSL = /* glsl */ `
  uniform float uTime;
  uniform float uAmplitude;
  uniform float uChop;
  uniform float uSteepness;
  uniform float uHorizonLift;

  // Fast 2D value noise + FBM for organic foam streaks & non-repetitive ocean modulation
  float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }

  float noise2D(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
  }

  float fbmFoam(vec2 p) {
    float v = 0.0;
    float a = 0.55;
    mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
    for (int i = 0; i < 3; i++) {
      v += a * noise2D(p);
      p = rot * p * 2.05 + vec2(1.7, 3.1);
      a *= 0.5;
    }
    return v;
  }

  vec3 evalWave(vec2 p, vec2 dir, float freq, float amp, float phase) {
    float d = dot(p, dir) * freq + phase;
    float s = sin(d);
    float c = cos(d);
    float shaped = s + uSteepness * 0.17 * (s * s - 0.5);
    float dShaped = c * (1.0 + uSteepness * 0.34 * s);
    return vec3(
      shaped * amp,
      dShaped * amp * freq * dir.x,
      dShaped * amp * freq * dir.y
    );
  }

  void computeOcean(vec2 p, out vec3 displacedPos, out vec3 normal, out float height, out float crestFactor) {
    float t = uTime;

    // Gentle domain warp so wave trains curve naturally instead of looking rigid/periodic
    vec2 warp = vec2(
      sin(p.y * 0.07 + t * 0.28) * 1.4,
      cos(p.x * 0.06 - t * 0.24) * 1.2
    );
    vec2 pw = p + warp;

    // ~30% broad, sleek rolling ocean swells (smooth wide horizon foundation)
    vec3 s1 = evalWave(pw, normalize(vec2( 0.22,  0.97)), 0.135, 0.50 * uAmplitude, t * 0.90);
    vec3 s2 = evalWave(pw, normalize(vec2(-0.34,  0.94)), 0.210, 0.31 * uAmplitude, t * 1.15 + 1.4);
    vec3 s3 = evalWave(p,  normalize(vec2( 0.78,  0.62)), 0.165, 0.19 * uAmplitude, t * 0.76 + 2.6);

    // ~70% lively fine ripples / "marolas" (intricate sunlit water facets)
    vec3 m1 = evalWave(p, normalize(vec2( 0.42,  0.91)), 0.55, 0.18 * uChop, t * 1.62 + 0.8);
    vec3 m2 = evalWave(p, normalize(vec2(-0.58,  0.81)), 0.86, 0.125 * uChop, t * 2.08 + 2.3);
    vec3 m3 = evalWave(p, normalize(vec2( 0.18,  0.98)), 1.34, 0.082 * uChop, t * 2.62 + 4.1);
    vec3 m4 = evalWave(p, normalize(vec2(-0.74,  0.67)), 2.02, 0.050 * uChop, t * 3.22 + 1.7);
    vec3 m5 = evalWave(p, normalize(vec2( 0.32,  0.95)), 3.00, 0.028 * uChop, t * 3.85 + 5.2);

    height = s1.x + s2.x + s3.x + m1.x + m2.x + m3.x + m4.x + m5.x;
    float dhdx = s1.y + s2.y + s3.y + m1.y + m2.y + m3.y + m4.y + m5.y;
    float dhdz = s1.z + s2.z + s3.z + m1.z + m2.z + m3.z + m4.z + m5.z;

    // Horizontal Gerstner compression onto wave crests
    displacedPos = vec3(
      p.x - dhdx * 0.15 * uSteepness,
      height + uHorizonLift,
      p.y - dhdz * 0.15 * uSteepness
    );
    normal = normalize(vec3(-dhdx, 1.0, -dhdz));

    // Normalized crest + slope steepness (drives breaking foam density)
    float slopeMag = length(vec2(dhdx, dhdz));
    float elev = smoothstep(-0.08 * uAmplitude, 0.85 * uAmplitude, height);
    crestFactor = clamp(elev * 0.72 + smoothstep(0.18, 0.65, slopeMag) * 0.42 * elev, 0.0, 1.25);
  }
`;

// ============================================================================
// PASS 1 — OCEAN: Solid dark liquid water surface (real Z-buffer occlusion,
// wet dark-glass Fresnel sheen, and soft horizon melt into obsidian sky)
// ============================================================================
const OCEAN_VERTEX_SHADER = /* glsl */ `
  precision highp float;

  attribute vec3 aPosition;

  uniform mat4 uProjection;
  uniform mat4 uView;
  uniform vec3 uCameraPos;
  uniform vec3 uLightDir;

  ${SHARED_OCEAN_GLSL}

  varying float vLiquidSheen;
  varying float vHorizonRim;
  varying float vFoamUnder;
  varying float vFarFade;

  void main() {
    vec3 pos;
    vec3 N;
    float h;
    float crest;
    computeOcean(aPosition.xz, pos, N, h, crest);

    vec3 V = normalize(uCameraPos - pos);
    vec3 L = normalize(uLightDir);
    vec3 H = normalize(L + V);

    float fresnel = pow(1.0 - max(dot(N, V), 0.0), 3.4);
    float spec = pow(max(dot(N, H), 0.0), 11.0);
    float corridor = smoothstep(-22.0, 16.0, pos.x - pos.z * 0.26);

    // Subtle advected foam under-glow on the water skin itself
    vec2 foamUV = pos.xz * vec2(0.16, 0.22) - vec2(0.06, 0.28) * uTime;
    float foamPatch = smoothstep(0.46, 0.78, fbmFoam(foamUV));

    vLiquidSheen = spec * (0.28 + 0.72 * corridor) * (0.30 + 0.70 * crest);
    vHorizonRim = fresnel * crest * (0.35 + 0.65 * (1.0 - smoothstep(-52.0, -4.0, pos.z)));
    vFoamUnder = foamPatch * crest * (0.35 + 0.65 * corridor);
    vFarFade = smoothstep(-64.0, -44.0, pos.z);

    gl_Position = uProjection * uView * vec4(pos, 1.0);
  }
`;

const OCEAN_FRAGMENT_SHADER = /* glsl */ `
  precision highp float;

  varying float vLiquidSheen;
  varying float vHorizonRim;
  varying float vFoamUnder;
  varying float vFarFade;

  void main() {
    // Deep obsidian liquid body (#060608)
    vec3 deepWater = vec3(0.024, 0.024, 0.031);

    // Subtle dark crimson-ruby horizon & wave-rim reflection on the water skin
    vec3 rimTint = vec3(0.18, 0.045, 0.048) * vHorizonRim * 0.78;

    // Wet dark-silver liquid sheen along sunlit marolas
    vec3 wetSheen = vec3(0.15, 0.125, 0.13) * vLiquidSheen * 0.72;

    // Faint subsurface foam glow sitting directly on the water surface beneath the particles
    vec3 foamBase = vec3(0.14, 0.11, 0.11) * vFoamUnder * 0.42;

    vec3 col = deepWater + (rimTint + wetSheen + foamBase) * vFarFade;
    gl_FragColor = vec4(col, 1.0);
  }
`;

// ============================================================================
// PASS 2 — FOAM & GLITTER: Organic advected foam ribbons, breaking crest caps
// & shimmering pearl-white water reflections riding cleanly on top of Pass 1
// ============================================================================
const FOAM_VERTEX_SHADER = /* glsl */ `
  precision highp float;

  attribute vec3 aPosition;
  attribute vec3 aRandom;

  uniform mat4 uProjection;
  uniform mat4 uView;
  uniform vec3 uCameraPos;
  uniform vec3 uLightDir;
  uniform float uPixelRatio;

  ${SHARED_OCEAN_GLSL}

  varying float vFoamEnergy;
  varying float vWhiteCore;
  varying float vDepthFade;

  void main() {
    vec2 baseXZ = aPosition.xz;
    baseXZ.x += (aRandom.x - 0.5) * 0.40;
    baseXZ.y += (aRandom.y - 0.5) * 0.40;

    vec3 pos;
    vec3 N;
    float h;
    float crest;
    computeOcean(baseXZ, pos, N, h, crest);

    // Ride right on top of the solid liquid water skin (Z-buffer clips occluded waves behind!)
    pos.y += 0.05;

    vec3 V = normalize(uCameraPos - pos);
    vec3 L = normalize(uLightDir);
    vec3 H = normalize(L + V);

    // 1) Organic advected foam veins & lacy patches flowing with the sea
    vec2 foamUV1 = baseXZ * vec2(0.15, 0.24) - vec2(0.05, 0.26) * uTime;
    vec2 foamUV2 = baseXZ * vec2(0.32, 0.44) - vec2(-0.08, 0.36) * uTime;
    float foamVeins = fbmFoam(foamUV1) * 0.65 + fbmFoam(foamUV2) * 0.35;
    float foamCluster = smoothstep(0.38, 0.76, foamVeins);

    // 2) Breaking crest foam (dense lacy white/red foam right along wave lips & marola peaks)
    float breakingCap = smoothstep(0.42, 1.05, crest) * (0.45 + 0.75 * foamCluster);

    // 3) Sunlit specular water glints dancing across the 70% marolas
    float ndoth = max(dot(N, H), 0.0);
    float broadSpec = pow(ndoth, 5.2);
    float sharpSpec = pow(ndoth, 18.0);
    float frontSlope = smoothstep(-0.04, 0.54, N.z * 0.78 + N.x * 0.28 + 0.14);

    // 4) Distant horizon crest ribbon
    float distFactor = 1.0 - smoothstep(-50.0, -6.0, pos.z);
    float horizonRibbon = crest * (0.55 + 0.90 * distFactor) * (0.42 + 0.58 * frontSlope);

    // 5) Diagonal reflection & foam shimmer corridor sweeping from horizon to bottom-right
    float corridor = smoothstep(-20.0, 14.0, pos.x - pos.z * 0.28);
    float waterGlitter = (broadSpec * 1.15 + sharpSpec * 2.65) * (0.36 + 1.08 * corridor) * (0.28 + 0.90 * crest);

    // Living droplet scintillation
    float twinkle = 0.58 + 0.42 * sin(uTime * (2.9 + aRandom.z * 4.5) + aRandom.x * 62.83 + aRandom.y * 41.2);

    // Combine lacy foam streaks + breaking crest caps + specular water glitter + horizon ribbon
    float energy = (
      horizonRibbon * 0.78 +
      waterGlitter * 1.18 +
      breakingCap * 0.95 +
      foamCluster * crest * frontSlope * 0.72
    ) * twinkle;

    // Gentle readability softening only behind the upper-left headline
    float leftMask = 1.0 - smoothstep(-28.0, -4.0, pos.x);
    float midZMask = smoothstep(-38.0, -14.0, pos.z);
    float headlineSoften = 1.0 - 0.18 * leftMask * midZMask;

    vFoamEnergy = clamp(energy * headlineSoften, 0.0, 1.65);

    // Pearl-white foam core: strongest on breaking crest foam + foreground specular water glints
    float nearBoost = smoothstep(-34.0, 11.0, pos.z);
    float whiteRaw = (
      sharpSpec * 1.85 +
      breakingCap * 0.92 +
      broadSpec * 0.68
    ) * (0.48 + 0.72 * nearBoost) * (0.45 + 0.75 * corridor) * twinkle;
    vWhiteCore = clamp(whiteRaw, 0.0, 1.4);

    float farFade = smoothstep(-64.0, -45.0, pos.z);
    float nearFade = 1.0 - smoothstep(12.8, 16.2, pos.z);
    vDepthFade = farFade * nearFade;

    vec4 mvPosition = uView * vec4(pos, 1.0);
    gl_Position = uProjection * mvPosition;

    // Ultra-fine foam droplets & sparkles (slightly crisper on dense breaking foam)
    float sizeFactor = clamp(vFoamEnergy, 0.0, 1.0);
    float baseSize = mix(0.95, 2.45, sizeFactor) * (0.70 + 0.58 * aRandom.z);
    gl_PointSize = clamp(baseSize * uPixelRatio * (24.0 / max(-mvPosition.z, 1.0)), 1.05, 3.3);
  }
`;

const FOAM_FRAGMENT_SHADER = /* glsl */ `
  precision highp float;

  uniform vec3 uDeepRed;
  uniform vec3 uCrestRed;
  uniform vec3 uFoamWhite;

  varying float vFoamEnergy;
  varying float vWhiteCore;
  varying float vDepthFade;

  void main() {
    vec2 uv = gl_PointCoord - vec2(0.5);
    float dist = length(uv);
    if (dist > 0.5) discard;

    float dotMask = 1.0 - smoothstep(0.06, 0.5, dist);

    float visible = smoothstep(0.09, 0.68, vFoamEnergy);
    if (visible <= 0.004) discard;

    // Refined crimson tint along outer foam edges & distant horizon -> crisp pearl-white foam & water glint core
    vec3 redHalo = mix(uDeepRed, uCrestRed, smoothstep(0.14, 0.58, vFoamEnergy));
    float whiteMix = smoothstep(0.15, 0.68, vWhiteCore);
    vec3 col = mix(redHalo, uFoamWhite, whiteMix * 0.90);

    float alpha = visible * dotMask * vDepthFade * 0.96;
    gl_FragColor = vec4(col, alpha);
  }
`;

function createPerspectiveMatrix(
  fovDeg: number,
  aspect: number,
  near: number,
  far: number
): Float32Array {
  const f = 1.0 / Math.tan((fovDeg * Math.PI) / 360);
  const nf = 1 / (near - far);
  return new Float32Array([
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far + near) * nf, -1,
    0, 0, 2 * far * near * nf, 0,
  ]);
}

function createLookAtMatrix(
  eye: [number, number, number],
  center: [number, number, number],
  up: [number, number, number]
): Float32Array {
  let zx = eye[0] - center[0];
  let zy = eye[1] - center[1];
  let zz = eye[2] - center[2];
  let len = Math.hypot(zx, zy, zz) || 1;
  zx /= len;
  zy /= len;
  zz /= len;

  let xx = up[1] * zz - up[2] * zy;
  let xy = up[2] * zx - up[0] * zz;
  let xz = up[0] * zy - up[1] * zx;
  len = Math.hypot(xx, xy, xz) || 1;
  xx /= len;
  xy /= len;
  xz /= len;

  const yx = zy * xz - zz * xy;
  const yy = zz * xx - zx * xz;
  const yz = zx * xy - zy * xx;

  return new Float32Array([
    xx, yx, zx, 0,
    xy, yy, zy, 0,
    xz, yz, zz, 0,
    -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
    -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
    -(zx * eye[0] + zy * eye[1] + zz * eye[2]),
    1,
  ]);
}

function createProgram(
  gl: WebGLRenderingContext,
  vertSource: string,
  fragSource: string
): { program: WebGLProgram; vert: WebGLShader; frag: WebGLShader } | null {
  const vert = gl.createShader(gl.VERTEX_SHADER);
  const frag = gl.createShader(gl.FRAGMENT_SHADER);
  if (!vert || !frag) return null;

  gl.shaderSource(vert, vertSource);
  gl.compileShader(vert);
  if (!gl.getShaderParameter(vert, gl.COMPILE_STATUS)) {
    console.error("Ocean vertex shader error:", gl.getShaderInfoLog(vert));
    gl.deleteShader(vert);
    gl.deleteShader(frag);
    return null;
  }

  gl.shaderSource(frag, fragSource);
  gl.compileShader(frag);
  if (!gl.getShaderParameter(frag, gl.COMPILE_STATUS)) {
    console.error("Ocean fragment shader error:", gl.getShaderInfoLog(frag));
    gl.deleteShader(vert);
    gl.deleteShader(frag);
    return null;
  }

  const program = gl.createProgram();
  if (!program) return null;
  gl.attachShader(program, vert);
  gl.attachShader(program, frag);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    console.error("Ocean program link error:", gl.getProgramInfoLog(program));
    gl.deleteProgram(program);
    gl.deleteShader(vert);
    gl.deleteShader(frag);
    return null;
  }

  return { program, vert, frag };
}

export default function OceanParticlesCanvas({
  preset,
  className = "",
}: OceanParticlesCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const targetPresetRef = useRef<OceanPreset>(preset);

  useEffect(() => {
    targetPresetRef.current = preset;
  }, [preset]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const prefersReducedMotion =
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const gl = canvas.getContext("webgl", {
      antialias: false,
      alpha: false,
      depth: true,
      powerPreference: "high-performance",
    });
    if (!gl) return;

    const oceanProgObj = createProgram(gl, OCEAN_VERTEX_SHADER, OCEAN_FRAGMENT_SHADER);
    const foamProgObj = createProgram(gl, FOAM_VERTEX_SHADER, FOAM_FRAGMENT_SHADER);
    if (!oceanProgObj || !foamProgObj) return;

    const oceanProg = oceanProgObj.program;
    const foamProg = foamProgObj.program;

    const width = 104;
    const depth = 79;
    const zMin = -63;

    // ------------------------------------------------------------------------
    // GEOMETRY 1 (OCEAN): Solid Dark Water Mesh (180x140 = 25,200 verts < 65,535)
    // ------------------------------------------------------------------------
    const isNarrow = canvas.clientWidth < 768;
    const mCols = isNarrow ? 110 : 180;
    const mRows = isNarrow ? 90 : 140;
    const mPositions = new Float32Array(mCols * mRows * 3);

    let mIdx = 0;
    for (let r = 0; r < mRows; r++) {
      const v = r / (mRows - 1);
      const z = zMin + Math.pow(v, 0.86) * depth;
      const frustumScale = 0.62 + (1.0 - v) * 0.78;
      const rowWidth = width * frustumScale;
      for (let c = 0; c < mCols; c++) {
        const u = c / (mCols - 1) - 0.5;
        mPositions[mIdx * 3] = u * rowWidth;
        mPositions[mIdx * 3 + 1] = 0;
        mPositions[mIdx * 3 + 2] = z;
        mIdx++;
      }
    }

    const triCount = (mCols - 1) * (mRows - 1) * 6;
    const mIndices = new Uint16Array(triCount);
    let iPtr = 0;
    for (let r = 0; r < mRows - 1; r++) {
      for (let c = 0; c < mCols - 1; c++) {
        const i0 = r * mCols + c;
        const i1 = i0 + 1;
        const i2 = i0 + mCols;
        const i3 = i2 + 1;
        mIndices[iPtr++] = i0;
        mIndices[iPtr++] = i2;
        mIndices[iPtr++] = i1;
        mIndices[iPtr++] = i1;
        mIndices[iPtr++] = i2;
        mIndices[iPtr++] = i3;
      }
    }

    const oceanPosBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, oceanPosBuf);
    gl.bufferData(gl.ARRAY_BUFFER, mPositions, gl.STATIC_DRAW);

    const oceanIdxBuf = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, oceanIdxBuf);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, mIndices, gl.STATIC_DRAW);

    // ------------------------------------------------------------------------
    // GEOMETRY 2 (FOAM): High-density Foam & Glitter Field (360x270 desktop)
    // ------------------------------------------------------------------------
    const pCols = isNarrow ? 210 : 360;
    const pRows = isNarrow ? 175 : 270;
    const pCount = pCols * pRows;

    const pPositions = new Float32Array(pCount * 3);
    const pRandoms = new Float32Array(pCount * 3);

    let pIdx = 0;
    for (let r = 0; r < pRows; r++) {
      const v = r / (pRows - 1);
      const z = zMin + Math.pow(v, 0.86) * depth;
      const frustumScale = 0.62 + (1.0 - v) * 0.78;
      const rowWidth = width * frustumScale;
      for (let c = 0; c < pCols; c++) {
        const u = c / (pCols - 1) - 0.5;
        pPositions[pIdx * 3] = u * rowWidth;
        pPositions[pIdx * 3 + 1] = 0;
        pPositions[pIdx * 3 + 2] = z;

        pRandoms[pIdx * 3] = Math.random();
        pRandoms[pIdx * 3 + 1] = Math.random();
        pRandoms[pIdx * 3 + 2] = Math.random();
        pIdx++;
      }
    }

    const foamPosBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, foamPosBuf);
    gl.bufferData(gl.ARRAY_BUFFER, pPositions, gl.STATIC_DRAW);

    const foamRandBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, foamRandBuf);
    gl.bufferData(gl.ARRAY_BUFFER, pRandoms, gl.STATIC_DRAW);

    const oLoc = {
      aPos: gl.getAttribLocation(oceanProg, "aPosition"),
      uProj: gl.getUniformLocation(oceanProg, "uProjection"),
      uView: gl.getUniformLocation(oceanProg, "uView"),
      uCam: gl.getUniformLocation(oceanProg, "uCameraPos"),
      uTime: gl.getUniformLocation(oceanProg, "uTime"),
      uAmp: gl.getUniformLocation(oceanProg, "uAmplitude"),
      uChop: gl.getUniformLocation(oceanProg, "uChop"),
      uSteep: gl.getUniformLocation(oceanProg, "uSteepness"),
      uLift: gl.getUniformLocation(oceanProg, "uHorizonLift"),
      uLight: gl.getUniformLocation(oceanProg, "uLightDir"),
    };

    const fLoc = {
      aPos: gl.getAttribLocation(foamProg, "aPosition"),
      aRand: gl.getAttribLocation(foamProg, "aRandom"),
      uProj: gl.getUniformLocation(foamProg, "uProjection"),
      uView: gl.getUniformLocation(foamProg, "uView"),
      uCam: gl.getUniformLocation(foamProg, "uCameraPos"),
      uTime: gl.getUniformLocation(foamProg, "uTime"),
      uAmp: gl.getUniformLocation(foamProg, "uAmplitude"),
      uChop: gl.getUniformLocation(foamProg, "uChop"),
      uSteep: gl.getUniformLocation(foamProg, "uSteepness"),
      uLift: gl.getUniformLocation(foamProg, "uHorizonLift"),
      uLight: gl.getUniformLocation(foamProg, "uLightDir"),
      uDpr: gl.getUniformLocation(foamProg, "uPixelRatio"),
      uDeepRed: gl.getUniformLocation(foamProg, "uDeepRed"),
      uCrestRed: gl.getUniformLocation(foamProg, "uCrestRed"),
      uFoamWhite: gl.getUniformLocation(foamProg, "uFoamWhite"),
    };

    const cameraPos: [number, number, number] = [0, 5.2, 16.0];
    const viewMatrix = createLookAtMatrix(cameraPos, [0, -3.2, -26], [0, 1, 0]);

    gl.useProgram(oceanProg);
    gl.uniformMatrix4fv(oLoc.uView, false, viewMatrix);
    gl.uniform3f(oLoc.uCam, cameraPos[0], cameraPos[1], cameraPos[2]);

    gl.useProgram(foamProg);
    gl.uniformMatrix4fv(fLoc.uView, false, viewMatrix);
    gl.uniform3f(fLoc.uCam, cameraPos[0], cameraPos[1], cameraPos[2]);
    // Refined Prospect-On crimson halo + crisp pearl-white foam & water glint core
    gl.uniform3f(fLoc.uDeepRed, 0.7, 0.12, 0.13);
    gl.uniform3f(fLoc.uCrestRed, 0.94, 0.26, 0.25);
    gl.uniform3f(fLoc.uFoamWhite, 1.0, 0.97, 0.96);

    gl.clearColor(0.0275, 0.0275, 0.0353, 1.0);
    gl.depthFunc(gl.LEQUAL);

    let dpr = Math.min(window.devicePixelRatio || 1, 2);

    const handleResize = () => {
      if (!canvas) return;
      const w = canvas.clientWidth;
      const h = Math.max(canvas.clientHeight, 1);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
      gl.viewport(0, 0, canvas.width, canvas.height);
      const proj = createPerspectiveMatrix(42, w / h, 0.5, 140);

      gl.useProgram(oceanProg);
      gl.uniformMatrix4fv(oLoc.uProj, false, proj);

      gl.useProgram(foamProg);
      gl.uniformMatrix4fv(fLoc.uProj, false, proj);
      gl.uniform1f(fLoc.uDpr, dpr);
    };

    handleResize();
    const resizeObserver = new ResizeObserver(handleResize);
    resizeObserver.observe(canvas);

    const current: OceanPreset = { ...targetPresetRef.current };
    let rafId = 0;
    let lastTime = performance.now();
    let elapsed = 0;

    const animate = (now: number) => {
      const dt = Math.min((now - lastTime) / 1000, 0.05);
      lastTime = now;

      const target = targetPresetRef.current;
      const lerp = 1 - Math.exp(-dt * 2.6);

      current.amplitude += (target.amplitude - current.amplitude) * lerp;
      current.chop += (target.chop - current.chop) * lerp;
      current.speed += (target.speed - current.speed) * lerp;
      current.steepness += (target.steepness - current.steepness) * lerp;
      current.lightX += (target.lightX - current.lightX) * lerp;
      current.horizonLift += (target.horizonLift - current.horizonLift) * lerp;

      if (!prefersReducedMotion) {
        elapsed += dt * current.speed;
      }

      const lx = current.lightX;
      const ly = 0.28;
      const lz = -0.9;
      const lLen = Math.hypot(lx, ly, lz) || 1;
      const lnx = lx / lLen;
      const lny = ly / lLen;
      const lnz = lz / lLen;

      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

      // PASS 1 — OCEAN: Solid liquid water surface + Z-buffer occlusion
      gl.useProgram(oceanProg);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.disable(gl.BLEND);

      gl.uniform1f(oLoc.uTime, elapsed);
      gl.uniform1f(oLoc.uAmp, current.amplitude);
      gl.uniform1f(oLoc.uChop, current.chop);
      gl.uniform1f(oLoc.uSteep, current.steepness);
      gl.uniform1f(oLoc.uLift, current.horizonLift);
      gl.uniform3f(oLoc.uLight, lnx, lny, lnz);

      gl.bindBuffer(gl.ARRAY_BUFFER, oceanPosBuf);
      gl.enableVertexAttribArray(oLoc.aPos);
      gl.vertexAttribPointer(oLoc.aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, oceanIdxBuf);
      gl.drawElements(gl.TRIANGLES, triCount, gl.UNSIGNED_SHORT, 0);

      // PASS 2 — FOAM & GLITTER: Organic advected foam ribbons & crest sparkles
      gl.useProgram(foamProg);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(false);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE);

      gl.uniform1f(fLoc.uTime, elapsed);
      gl.uniform1f(fLoc.uAmp, current.amplitude);
      gl.uniform1f(fLoc.uChop, current.chop);
      gl.uniform1f(fLoc.uSteep, current.steepness);
      gl.uniform1f(fLoc.uLift, current.horizonLift);
      gl.uniform3f(fLoc.uLight, lnx, lny, lnz);

      gl.bindBuffer(gl.ARRAY_BUFFER, foamPosBuf);
      gl.enableVertexAttribArray(fLoc.aPos);
      gl.vertexAttribPointer(fLoc.aPos, 3, gl.FLOAT, false, 0, 0);

      gl.bindBuffer(gl.ARRAY_BUFFER, foamRandBuf);
      gl.enableVertexAttribArray(fLoc.aRand);
      gl.vertexAttribPointer(fLoc.aRand, 3, gl.FLOAT, false, 0, 0);

      gl.drawArrays(gl.POINTS, 0, pCount);

      gl.depthMask(true);

      if (!prefersReducedMotion) {
        rafId = window.requestAnimationFrame(animate);
      }
    };

    rafId = window.requestAnimationFrame(animate);

    return () => {
      window.cancelAnimationFrame(rafId);
      resizeObserver.disconnect();
      gl.deleteBuffer(oceanPosBuf);
      gl.deleteBuffer(oceanIdxBuf);
      gl.deleteBuffer(foamPosBuf);
      gl.deleteBuffer(foamRandBuf);
      gl.deleteProgram(oceanProg);
      gl.deleteShader(oceanProgObj.vert);
      gl.deleteShader(oceanProgObj.frag);
      gl.deleteProgram(foamProg);
      gl.deleteShader(foamProgObj.vert);
      gl.deleteShader(foamProgObj.frag);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none select-none block w-full h-full ${className}`}
    />
  );
}
