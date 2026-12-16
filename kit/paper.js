// Paper Shaders (https://shaders.paper.design, Apache-2.0: vendor/paper-shaders keeps its LICENSE and NOTICE) mounted
// from plain JS. This copy carries only the two shaders the hero uses (grain-gradient and god-rays) and their presets,
// so the page doesn't download the other 28. Each shader starts from one of its presets and takes overrides:
//
//   const rays = await paper(el, 'god-rays', { colorBack: '#00000000', intensity: 0.8 }, { preset: 'Linear' });
//   rays.set({ intensity: 0.4 });   // any params, live
import { ShaderMount } from './vendor/paper-shaders/dist/shader-mount.js';
import { ShaderFitOptions } from './vendor/paper-shaders/dist/shader-sizing.js';
import { getShaderColorFromString } from './vendor/paper-shaders/dist/get-shader-color-from-string.js';
import { getShaderNoiseTexture } from './vendor/paper-shaders/dist/get-shader-noise-texture.js';
import { GrainGradientShapes, grainGradientFragmentShader } from './vendor/paper-shaders/dist/shaders/grain-gradient.js';
import { godRaysFragmentShader } from './vendor/paper-shaders/dist/shaders/god-rays.js';
import { reducedMotion } from './hero.js';

const PRESETS = {
  'grain-gradient': {
    Default: { fit: 'contain', scale: 1, rotation: 0, offsetX: 0, offsetY: 0, originX: 0.5, originY: 0.5, worldWidth: 0,
      worldHeight: 0, speed: 1, frame: 0, colorBack: '#000000', colors: ['#7300ff', '#eba8ff', '#00bfff', '#2a00ff'],
      softness: 0.5, intensity: 0.5, noise: 0.25, shape: 'corners' },
  },
  'god-rays': {
    Linear: { fit: 'contain', scale: 1, rotation: 0, offsetX: 0.2, offsetY: -0.8, originX: 0.5, originY: 0.5, worldWidth: 0,
      worldHeight: 0, colorBack: '#000000', colorBloom: '#eeeeee', colors: ['#ffffff1f', '#ffffff3d', '#ffffff29'],
      density: 0.41, spotty: 0.25, midSize: 0.1, midIntensity: 0.75, intensity: 0.79, bloom: 1, speed: 0.5, frame: 0 },
  },
};

const FRAG = { 'grain-gradient': grainGradientFragmentShader, 'god-rays': godRaysFragmentShader };
const ENUM = { 'grain-gradient': { shape: GrainGradientShapes } };
const SKIP = new Set(['speed', 'frame']);
// the vertex shader's uniforms place the pattern (fit, scale, rotation, origin, offset, world size)
const VERTEX = new Set(['u_fit', 'u_imageAspectRatio', 'u_offsetX', 'u_offsetY', 'u_originX', 'u_originY', 'u_rotation',
  'u_scale', 'u_worldHeight', 'u_worldWidth']);

const noise = getShaderNoiseTexture();

async function uniforms(name, p) {
  const u = {};
  const frag = FRAG[name];
  for (const [k, v] of Object.entries(p)) {
    if (SKIP.has(k)) continue;
    const key = 'u_' + k;
    if (k === 'fit') u.u_fit = ShaderFitOptions[v];
    else if (ENUM[name] && ENUM[name][k]) u[key] = ENUM[name][k][v];
    else if (k === 'colors') {
      u.u_colors = v.map(getShaderColorFromString);
      u.u_colorsCount = v.length;
    } else if (typeof v === 'string' && /^color/.test(k)) u[key] = getShaderColorFromString(v);
    else u[key] = v;
  }
  if (frag.includes('u_noiseTexture')) {
    await noise.decode().catch(() => {});
    u.u_noiseTexture = noise;
  }
  // a uniform the shader doesn't declare makes ShaderMount warn on every set: keep only the ones it has
  for (const k of Object.keys(u)) if (!new RegExp(`\\b${k}\\b`).test(frag) && !VERTEX.has(k)) delete u[k];
  return u;
}

export async function paper(el, name, params = {}, opts = {}) {
  if (!FRAG[name]) throw new Error(`paper.js: no shader "${name}" in this trimmed copy`);
  const base = PRESETS[name][opts.preset || Object.keys(PRESETS[name])[0]];
  const p = { ...base, ...params };
  // with reduced motion every shader holds still on its first frame
  const mount = new ShaderMount(el, FRAG[name], await uniforms(name, p), opts.gl, reducedMotion ? 0 : p.speed ?? 0, p.frame ?? 0,
    opts.minPixelRatio ?? 2, opts.maxPixelCount ?? 2880 * 1920);
  return {
    el, mount, params: p,
    async set(q) {
      Object.assign(p, q);
      if ('speed' in q && !reducedMotion) mount.setSpeed(q.speed);
      mount.setUniforms(await uniforms(name, p));
    },
  };
}
