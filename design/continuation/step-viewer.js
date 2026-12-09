(() => {
  'use strict';
  const D = window.continuationSteps;
  const diagrams = [...document.querySelectorAll('figure[data-diagram]')];
  if (!diagrams.length) return;
  const originalColors = new Set();
  let openFigure;
  let redraw = () => {};
  for (const figure of diagrams) {
    const image = figure.querySelector('img[data-original-src]');
    if (!image) continue;
    const caption = figure.querySelector('figcaption');
    const highlightedSrc = image.getAttribute('src');
    const highlightedCaption = caption.textContent;
    const colorToggle = document.createElement('button');
    colorToggle.type = 'button';
    colorToggle.className = 'diagram-toggle';
    colorToggle.dataset.colorToggle = '';
    colorToggle.textContent = 'Original colors';
    colorToggle.setAttribute('aria-pressed', 'false');
    colorToggle.onclick = () => {
      const useOriginal = !originalColors.delete(figure);
      if (useOriginal) originalColors.add(figure);
      colorToggle.setAttribute('aria-pressed', String(useOriginal));
      image.src = useOriginal ? image.dataset.originalSrc : highlightedSrc;
      caption.textContent = useOriginal ? 'Parts shown in their modeled colors.' : highlightedCaption;
      if (figure === openFigure) redraw();
    };
    image.before(colorToggle);
  }
  if (!D) return;

  // One WebGL context per chapter, even when every cumulative diagram is open.
  const panel = document.createElement('div');
  panel.className = 'step-viewer';
  panel.innerHTML = `
    <div class="step-viewer-stage">
      <canvas tabindex="0" aria-describedby="step-viewer-help"></canvas>
      <svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true"></svg>
    </div>
    <div class="step-viewer-controls">
      <button type="button" data-zoom="1.22">Zoom in</button>
      <button type="button" data-zoom="0.819672">Zoom out</button>
      <button type="button" data-reset>Reset view</button>
      <label><input type="checkbox" checked> Show callouts</label>
    </div>
    <small id="step-viewer-help">Drag or use arrow keys to rotate. Use + and − to zoom.</small>`;
  const canvas = panel.querySelector('canvas');
  const svg = panel.querySelector('svg');
  const callouts = panel.querySelector('input');
  let show;
  const buttons = new Map();
  const setOpen = (figure, open) => {
    figure.classList.toggle('diagram-open', open);
    const button = buttons.get(figure);
    button.setAttribute('aria-expanded', String(open));
    button.textContent = open ? 'Show drawing' : 'Rotate in 3D';
  };
  function activate(figure, focus = false) {
    if (openFigure) setOpen(openFigure, false);
    if (openFigure === figure) {
      panel.remove();
      openFigure = null;
      return;
    }
    openFigure = figure;
    const image = figure.querySelector('img');
    canvas.setAttribute('aria-label', image.alt + ' in 3D');
    image.after(panel);
    setOpen(figure, true);
    show(D.diagrams[figure.dataset.diagram]);
    if (focus) canvas.focus({preventScroll: true});
  }

  try {
    show = createRenderer();
  } catch (error) {
    console.warn('Assembly diagrams are available as drawings.', error);
    return;
  }
  for (const figure of diagrams) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'diagram-toggle';
    button.dataset.viewToggle = '';
    button.onclick = () => activate(figure, true);
    figure.prepend(button);
    buttons.set(figure, button);
    setOpen(figure, false);
  }
  activate(diagrams[0]);
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    panel.remove();
    for (const [figure, button] of buttons) {
      setOpen(figure, false);
      button.remove();
    }
  });

  function createRenderer() {
    const gl=canvas.getContext('webgl',{antialias:true,alpha:false,preserveDrawingBuffer:true});
if(!gl){throw Error('WebGL unavailable');}
function shader(type,text){const s=gl.createShader(type);gl.shaderSource(s,text);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
const vs=shader(gl.VERTEX_SHADER,`attribute vec3 position;attribute vec3 normal;attribute vec3 color;uniform mat4 vp;uniform mat4 model;uniform vec3 partColor; uniform vec4 tint;varying vec3 vColor;varying vec3 vNormal;void main(){gl_Position=vp*model*vec4(position,1.0);vNormal=mat3(model)*normal;vColor=mix(color.r<0.0?partColor:color,tint.rgb,tint.a);}`);
const fs=shader(gl.FRAGMENT_SHADER,`precision mediump float;varying vec3 vColor;varying vec3 vNormal;void main(){float shade=.57+.43*abs(dot(normalize(vNormal),normalize(vec3(.3,-.4,.866))));gl_FragColor=vec4(vColor*shade,1.0);}`);
const program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program);
const uniforms={};for(const n of ['vp','model','partColor','tint'])uniforms[n]=gl.getUniformLocation(program,n);
const attrs={};for(const n of ['position','normal','color'])attrs[n]=gl.getAttribLocation(program,n);
function unpack(s){const b=atob(s);const a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new Float32Array(a.buffer);}
const buffers={};for(const [name,g] of Object.entries(D.geometries)){buffers[name]={count:g.count};for(const [attr,key] of [['position','v'],['normal','n'],['color','c']]){let b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,unpack(g[key]),gl.STATIC_DRAW);buffers[name][attr]=b;}}
function multiply(a,b){let o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o;}
function norm(a){let n=Math.hypot(...a);return a.map(v=>v/n);}function cross(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}function dot(a,b){return a.reduce((s,v,i)=>s+v*b[i],0);}

    const matrices = {};
    const bounds = {};
    for (const [id, part] of Object.entries(D.parts)) {
      const [a, b, c] = part.rotation;
      matrices[id] = new Float32Array([
        a[0], b[0], c[0], 0, a[1], b[1], c[1], 0,
        a[2], b[2], c[2], 0, ...part.position, 1,
      ]);
      const {lo, hi} = D.geometries[part.file];
      bounds[id] = [];
      for (const x of [lo[0], hi[0]]) for (const y of [lo[1], hi[1]]) for (const z of [lo[2], hi[2]]) {
        bounds[id].push(part.rotation.map((row, i) => dot(row, [x, y, z]) + part.position[i]));
      }
    }
    let visible, fresh, view, marks, centre, radius, yaw, pitch, zoom;
    let frame = 0;
    function scheduleDraw() {
      if (!frame) frame = requestAnimationFrame(() => {
        frame = 0;
        draw();
      });
    }
    redraw = scheduleDraw;
    function draw() {
      const w = canvas.clientWidth, h = canvas.clientHeight;
      if (!w || !h || !visible) return;
      const ratio = Math.min(devicePixelRatio || 1, 2);
      const width = Math.round(w * ratio), height = Math.round(h * ratio);
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
      }
      gl.viewport(0, 0, width, height);
      gl.enable(gl.DEPTH_TEST);
      gl.clearColor(.969, .98, .988, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const forward = [Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch)];
      const right = norm(cross([0, 0, 1], forward));
      const up = cross(forward, right);
      const halfHeight = radius * Math.max(1, h / w) / zoom;
      const halfWidth = halfHeight * w / h;
      const axes = [right, up, forward];
      const scales = [1 / halfWidth, 1 / halfHeight, -1 / radius];
      const vp = new Float32Array([
        ...[0, 1, 2].flatMap(i => [...axes.map((axis, j) => axis[i] * scales[j]), 0]),
        ...axes.map((axis, i) => -dot(axis, centre) * scales[i]), 1,
      ]);
      gl.uniformMatrix4fv(uniforms.vp, false, vp);
      const useOriginal = originalColors.has(openFigure);
      for (const id of visible) {
        const part = D.parts[id];
        const mesh = buffers[part.file];
        gl.uniformMatrix4fv(uniforms.model, false, matrices[id]);
        gl.uniform3fv(uniforms.partColor, D.palette[part.color]);
        const tint = useOriginal || !fresh.size ? [0, 0, 0, 0]
          : fresh.has(id) ? [.20, .66, .95, .55] : [.92, .94, .96, .72];
        gl.uniform4fv(uniforms.tint, tint);
        for (const attr of ['position', 'normal', 'color']) {
          gl.bindBuffer(gl.ARRAY_BUFFER, mesh[attr]);
          gl.enableVertexAttribArray(attrs[attr]);
          gl.vertexAttribPointer(attrs[attr], 3, gl.FLOAT, false, 0, 0);
        }
        gl.drawArrays(gl.TRIANGLES, 0, mesh.count);
      }
      svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
      svg.replaceChildren();
      if (callouts.checked) for (const [x, y, z, label] of marks) {
        const relative = [x, y, z].map((v, i) => v - centre[i]);
        const px = w / 2 + dot(right, relative) * w / (2 * halfWidth);
        const py = h / 2 - dot(up, relative) * h / (2 * halfHeight);
        if (px < 0 || px > w || py < 0 || py > h) continue;
        const box = Math.max(20, String(label).length * 8 + 8);
        const tx = Math.max(box / 2, Math.min(w - box / 2, px));
        const ty = Math.max(12, py - 25);
        svg.insertAdjacentHTML('beforeend', `<g>
          <line x1="${px}" y1="${py}" x2="${tx}" y2="${ty}"/>
          <circle cx="${px}" cy="${py}" r="3"/>
          <rect x="${tx - box / 2}" y="${ty - 10}" width="${box}" height="20" rx="4"/>
          <text x="${tx}" y="${ty + 4}"></text></g>`);
        svg.lastElementChild.lastElementChild.textContent = label;
      }
      Object.assign(canvas.dataset, {
        diagram: openFigure.dataset.diagram, parts: visible.length, glError: gl.getError(), yaw, pitch, zoom,
        colors: useOriginal || !fresh.size ? 'original' : 'highlighted',
      });
    }
    function reset() {
      [pitch, yaw] = view.map(angle => angle * Math.PI / 180);
      zoom = 1;
      scheduleDraw();
    }
    function rotate(dx, dy) {
      yaw += dx;
      pitch = Math.max(-1.5, Math.min(1.5, pitch + dy));
      scheduleDraw();
    }
    function changeZoom(factor) {
      zoom = Math.max(.35, Math.min(6, zoom * factor));
      scheduleDraw();
    }
    let drag;
    canvas.onpointerdown = event => {
      if (!event.isPrimary || event.button !== 0) return;
      canvas.setPointerCapture(event.pointerId);
      drag = [event.clientX, event.clientY];
    };
    canvas.onpointermove = event => {
      if (!event.isPrimary || !drag) return;
      rotate((drag[0] - event.clientX) * .009, (event.clientY - drag[1]) * .009);
      drag = [event.clientX, event.clientY];
    };
    canvas.onlostpointercapture = () => { drag = null; };
    canvas.addEventListener('wheel', event => {
      if (document.activeElement !== canvas && !event.shiftKey) return;
      event.preventDefault();
      changeZoom(Math.exp(-event.deltaY * .001));
    }, {passive: false});
    canvas.onkeydown = event => {
      const controls = {
        ArrowLeft: () => rotate(.15, 0), ArrowRight: () => rotate(-.15, 0),
        ArrowUp: () => rotate(0, .15), ArrowDown: () => rotate(0, -.15),
        '+': () => changeZoom(1.22), '=': () => changeZoom(1.22), '-': () => changeZoom(1 / 1.22),
      };
      if (!Object.hasOwn(controls, event.key)) return;
      event.preventDefault();
      controls[event.key]();
    };
    panel.querySelector('[data-reset]').onclick = reset;
    for (const button of panel.querySelectorAll('[data-zoom]')) {
      button.onclick = () => changeZoom(Number(button.dataset.zoom));
    }
    callouts.onchange = scheduleDraw;
    new ResizeObserver(scheduleDraw).observe(canvas);
    return ([ids, added, angle, labels]) => {
      visible = ids;
      fresh = new Set(added);
      view = angle;
      marks = labels;
      callouts.parentElement.hidden = !marks.length;
      const points = ids.flatMap(id => bounds[id]);
      const spans = [0, 1, 2].map(i => {
        const values = points.map(p => p[i]);
        return [Math.min(...values), Math.max(...values)];
      });
      centre = spans.map(([low, high]) => (low + high) / 2);
      radius = Math.max(8, Math.hypot(...spans.map(([low, high]) => high - low)) * .59);
      reset();
    };
  }
})();
