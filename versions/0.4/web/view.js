"use strict";
const Scene3 = (() => {
  const { normalize, clamp } = Data3;
  const cross = (a, b) => [
    a[1] * b[2] - a[2] * b[1],
    a[2] * b[0] - a[0] * b[2],
    a[0] * b[1] - a[1] * b[0],
  ];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const sub = (a, b) => a.map((x, i) => x - b[i]);
  const sum = (a, b, k = 1) => a.map((x, i) => x + k * b[i]);
  function mult(a, b) {
    const out = new Float32Array(16);
    for (let i = 0; i < 16; i += 4)
      for (let j = 0; j < 4; j++) {
        out[i + j] = a[j] * b[i] + a[4 + j] * b[i + 1] + a[8 + j] * b[i + 2] + a[12 + j] * b[i + 3];
      }
    return out;
  }
  function look(origin, target, up = [0, 1, 0]) {
    const z = normalize(sub(origin, target)),
      x = normalize(cross(up, z)),
      y = cross(z, x);
    return [
      x[0],
      y[0],
      z[0],
      0,
      x[1],
      y[1],
      z[1],
      0,
      x[2],
      y[2],
      z[2],
      0,
      -dot(x, origin),
      -dot(y, origin),
      -dot(z, origin),
      1,
    ];
  }
  function rigid(p, q) {
    const [x, y, z, w] = q;
    return [
      1 - 2 * (y * y + z * z),
      2 * (x * y + z * w),
      2 * (x * z - y * w),
      0,
      2 * (x * y - z * w),
      1 - 2 * (x * x + z * z),
      2 * (y * z + x * w),
      0,
      2 * (x * z + y * w),
      2 * (y * z - x * w),
      1 - 2 * (x * x + y * y),
      0,
      p[0],
      p[1],
      p[2],
      1,
    ];
  }
  function pers(fov, aspect, n = 0.069, f = 450) {
    const a = 1 / Math.tan(fov * 0.5);
    return [
      a / aspect,
      0,
      0,
      0,
      0,
      a,
      0,
      0,
      0,
      0,
      -(f + n) / (f - n),
      -1,
      0,
      0,
      (-2 * n * f) / (f - n),
      0,
    ];
  }
  function orth(w, h, n = 0.1, f = 160) {
    return [2 / w, 0, 0, 0, 0, 2 / h, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1];
  }
  function project(m, p, W, H) {
    const a = (i) => m[i] * p[0] + m[i + 4] * p[1] + m[i + 8] * p[2] + m[i + 12];
    const w = a(3);
    return {
      x: (0.5 + (0.5 * a(0)) / w) * W,
      y: (0.5 - (0.5 * a(1)) / w) * H,
      z: a(2) / w,
      front: w > 0,
    };
  }
  function shader(gl, type, src) {
    const h = gl.createShader(type);
    gl.shaderSource(h, "#version 300 es\n" + src);
    gl.compileShader(h);
    if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h));
    return h;
  }
  function program(gl, vert, frag) {
    const p = gl.createProgram();
    gl.attachShader(p, shader(gl, gl.VERTEX_SHADER, vert));
    gl.attachShader(p, shader(gl, gl.FRAGMENT_SHADER, frag));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
    const u = {};
    function set(name, value) {
      if (!(name in u)) u[name] = gl.getUniformLocation(p, name);
      const a = u[name];
      if (!a) return;
      if (typeof value === "number") gl.uniform1f(a, value);
      else if (value.length === 16) gl.uniformMatrix4fv(a, false, value);
      else if (value.length === 3) gl.uniform3fv(a, value);
      else if (value.length === 2) gl.uniform2fv(a, value);
    }
    return {
      use() {
        gl.useProgram(p);
      },
      set,
    };
  }
  const shadowVert = `
precision highp float;
layout(location=0) in vec3 xyz;
uniform mat4 obj;
uniform mat4 pv;
void main(){gl_Position=pv*obj*vec4(xyz,1.0);}
`;
  const shadeCode = `
uniform highp sampler2DShadow depthMap;
uniform mat4 sun;
uniform vec3 light;
uniform float softness;
float visibility(vec3 p,vec3 n){
 vec4 lp=sun*vec4(p+n*.012,1.);
 vec3 q=lp.xyz/lp.w*.5+.5;
 if(any(lessThan(q,vec3(.004)))||any(greaterThan(q,vec3(.996))))return 1.;
 float k=1.-max(dot(n,light),0.);
 q.z-=.000085+.00031*k;
 vec2 d=vec2(softness)/vec2(textureSize(depthMap,0));
 float v=.0;
 v+=texture(depthMap,q);
 v+=texture(depthMap,q+vec3(d*vec2(-.351,.791),0.));
 v+=texture(depthMap,q+vec3(d*vec2(.761,.378),0.));
 v+=texture(depthMap,q+vec3(d*vec2(-.810,-.337),0.));
 v+=texture(depthMap,q+vec3(d*vec2(.335,-.703),0.));
 return v*.2;
}
float hash(vec2 p){
 vec3 a=fract(p.xyx*vec3(.1031,.1099,.0973));
 a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);
}
`;
  const woodVert = `
precision highp float;
layout(location=0) in vec3 xyz;
layout(location=1) in vec3 normal;
layout(location=2) in vec4 ink;
out vec3 p,n,c,local;
uniform mat4 obj;
uniform mat4 pv;
void main(){
  p=(obj*vec4(xyz,1.)).xyz;n=mat3(obj)*normal;
  c=ink.rgb;local=xyz;
  gl_Position=pv*vec4(p,1.);
}
`;
  const woodFrag =
    `
precision highp float;
in vec3 p,n,c,local;
out vec4 pixel;
uniform vec3 eye;
uniform vec3 tint;
uniform float mixin;
uniform float chosen;
uniform float water;
uniform float fade;
uniform float shade;
` +
    shadeCode +
    `
vec3 srgb(vec3 t){return max(vec3(.0),1.055*pow(max(vec3(.0),t),vec3(.416667))-.055);}
void main(){
 vec3 N=normalize(n);
 vec3 V=normalize(eye-p);
 if(dot(N,V)<0.)N=-N;
 vec3 H=normalize(light+V);
 float face=dot(N,V);
 float rim=pow(max(0.,1.-face),3.);
 float sh=visibility(p,N);
 float key=max(0.,dot(N,light));
 float shadeMix=smoothstep(-.7,.83,N.y);
 vec3 ambient=mix(vec3(.327,.221,.155),vec3(.63,.723,.80),shadeMix);
 float f=1.-.23*(1.-smoothstep(-.18,.9,p.y));
 float edge=clamp(dot(N,normalize(vec3(.16,.47,-.89))),0.,1.);
 vec3 lit=ambient*f+vec3(1.47,1.21,.891)*key*sh+edge*vec3(.30,.26,.23);
 float glint=pow(max(0.,dot(N,H)),32.)*(.073+.18*rim)*sh;
 float v=sin(3.04*local.x+local.z*.49+local.y*20.2+sin(local.x*1.68));
 float streak=sin(local.z*80.+local.y*94.+v*2.9)*sin(local.y*44.+v*2.11+local.z*27.);
 float textureK=1.+.030*streak+.025*v;
 float b=clamp(sqrt(dot(c,vec3(.299,.587,.114)))*1.49,.31,1.22);
 vec3 base=mix(c,tint*b,mixin)*textureK;
 vec3 col=base*lit*shade+vec3(glint)+rim*vec3(.102,.096,.077);
 col*=1.06;
 col=mix(col,col*vec3(.41,.65,.62)+vec3(.009,.068,.066),water*(1.-smoothstep(-.71,.06,p.y)));
 col=mix(col,vec3(.93,.496,.156),chosen*(.18+.51*rim));
 vec3 result=srgb(col/(1.+.31*col));
 result=mix(result,vec3(.212,.299,.267),fade);
 pixel=vec4(result+(hash(gl_FragCoord.xy)-.5)*.007,1.);
}
`;
  const pickFrag = `
precision highp float;uniform float id;
out vec4 color;
void main(){color=vec4(id/255.,.0,.0,1.);}
`;
  const empty = `precision highp float;void main(){}`;
  const quad = `
precision highp float;
out vec2 uv;
void main(){
 vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;
 gl_Position=vec4(p*2.-1.,0.,1.);
}
`;
  const ground =
    `
precision highp float;
in vec2 uv;out vec4 pix;
uniform vec3 eye;
uniform vec3 ray,side,axis;
uniform float elevation;
uniform float water;
uniform float gridOn;
` +
    shadeCode +
    `
float lines(vec2 p){
 vec2 a=fwidth(p);
 vec2 d=abs(fract(p-.5)-.5)/max(a,vec2(.0001));
 float l=1.-min(min(d.x,d.y),1.);
 return (1.-smoothstep(.21,.72,max(a.x,a.y)))*l;
}
void main(){
 vec2 ndc=uv*2.-1.;
 vec3 dir=normalize(ray+side*ndc.x+axis*ndc.y);
 float t=(elevation-eye.y)/dir.y;
 vec2 vign=(uv-vec2(.46,.55))*vec2(1.1,.97);
 float vignette=dot(vign,vign);
 vec3 bg=mix(vec3(.052,.110,.107),vec3(.192,.277,.245),clamp(.88-vignette,0.,1.));
 vec3 p=eye+dir*max(.0,t);
 vec2 xy=p.xz;
 float g=lines(xy),G=lines(xy*.2);

 if(t>0.&&dir.y<-.018){
  float w=(1.-smoothstep(44.,140.,t))*smoothstep(.02,.44,-dir.y);
  float chan=water*(1.-smoothstep(8.1,8.7,abs(p.x)));
  vec3 grid=vec3(.073,.078,.071)*(g*.41+G*.63);
  vec3 surf=bg+vec3(.0,.032,.026)*chan+grid*gridOn;
  float cover=1.-visibility(p,vec3(0.,1.,0.));
  float occl=exp(-max(0.,abs(xy.x)-8.)*.45-max(0.,abs(xy.y)-4.2)*.48);
  surf*=1.-.34*cover-.13*occl;
  bg=mix(bg,surf,w);
 }
 pix=vec4(bg+(hash(gl_FragCoord.xy)-.5)*.012,1.);
}
`;

  // Direct light and 5-tap filtered shadow map, one indexed draw per part.
  function renderer(canvas) {
    const gl = canvas.getContext("webgl2", {
      alpha: false,
      antialias: true,
      powerPreference: "low-power",
    });
    if (!gl) throw Error("浏览器未提供 WebGL 2");
    const wood = program(gl, woodVert, woodFrag),
      depth = program(gl, shadowVert, empty);
    const floor = program(gl, quad, ground),
      select = program(gl, shadowVert, pickFrag);
    const shadow = gl.createFramebuffer(),
      tex = gl.createTexture();
    const size = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), innerWidth < 640 ? 1536 : 2048);
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(
      gl.TEXTURE_2D,
      0,
      gl.DEPTH_COMPONENT24,
      size,
      size,
      0,
      gl.DEPTH_COMPONENT,
      gl.UNSIGNED_INT,
      null,
    );
    for (const [p, val] of [
      [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
      [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
      [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
      [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
      [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE],
      [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL],
    ]) {
      gl.texParameteri(gl.TEXTURE_2D, p, val);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, shadow);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, tex, 0);
    gl.drawBuffers([gl.NONE]);
    gl.readBuffer(gl.NONE);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE)
      throw Error("无法创建深度贴图");
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const scene = new Map();
    function write(data, slot, dynamic = false) {
      const buf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferData(gl.ARRAY_BUFFER, data, dynamic ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW);
      gl.enableVertexAttribArray(slot);
      if (slot == 2) gl.vertexAttribPointer(2, 4, gl.UNSIGNED_SHORT, true, 0, 0);
      else gl.vertexAttribPointer(slot, 3, gl.FLOAT, false, 0, 0);
      return buf;
    }
    function prepare(model) {
      const m = {};
      gl.bindVertexArray((m.vao = gl.createVertexArray()));
      m.update = model.current.map((d, i) => write(d, i, !!model.morph));
      m.colors = write(model.color, 2);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, model.indices, gl.STATIC_DRAW);
      m.kind = model.indices.BYTES_PER_ELEMENT === 4 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT;
      gl.bindVertexArray(null);
      scene.set(model.id, m);
    }
    function draw(m) {
      const b = scene.get(m.id);
      gl.bindVertexArray(b.vao);
      gl.drawElements(gl.TRIANGLES, m.indices.length, b.kind, 0);
    }
    const light = normalize([-0.54, 0.77, 0.41]);
    let projection, cacheKey, last;
    function bind(prog, model) {
      prog.set("obj", model.matrix);
      draw(model);
    }
    function common(prog, E, S, settings, spread = 1.24) {
      prog.use();
      prog.set("sun", S);
      prog.set("light", light);
      prog.set("eye", E);
      prog.set("water", settings.mode === "pass" ? 1 : 0);
      prog.set("softness", spread);
    }
    function paint(models, state) {
      const { focus, angle, pitch, distance, grid, mode, ortho, t, choice, colors } = state;
      const W = canvas.width,
        H = canvas.height,
        aspect = W / H;
      const frame = [
        Math.sin(angle) * Math.cos(pitch),
        Math.sin(pitch),
        Math.cos(angle) * Math.cos(pitch),
      ];
      const E = sum(focus, frame, distance);
      const lens = state.lens || 0.571;
      const fov =
        2 * Math.atan(Math.tan(lens / 2) / Math.min(1, aspect / (mode === "ship" ? 1.32 : 1.5)));
      const cheight = Math.tan(fov / 2) * distance * 2;
      const sideways = normalize(cross([0, 1, 0], frame)),
        vertical = cross(frame, sideways);
      const front = ortho ? orth(cheight * aspect, cheight, 0.05, 240) : pers(fov, aspect);
      const pv = mult(front, look(E, focus));
      projection = pv;
      const whole = mode === "pass" ? rigid(state.pose.pos, state.pose.rot) : null;
      for (const m of models) {
        if (!scene.has(m.id)) prepare(m);
        const b = scene.get(m.id);
        Data3.update(m, m.tag === "Weave" && mode === "pass" ? 0 : t);
        if (m.dirty) {
          for (let j = 0; j < 2; j++) {
            gl.bindBuffer(gl.ARRAY_BUFFER, b.update[j]);
            gl.bufferSubData(gl.ARRAY_BUFFER, 0, m.current[j]);
          }
          m.dirty = false;
        }
        m.matrix = rigid(m.pos, m.rot);
        if (whole && m.tag === "Barge") m.matrix = mult(whole, m.matrix);
      }
      const center = mode === "pass" ? [0, 3, clamp(state.pose.pos[2] / 2, -6, 13)] : [0, 4, 0];
      const field = mode === "bridge" ? 42 : mode === "pass" ? 60 : 28;
      const sun = mult(orth(field, field), look(sum(center, light, 68), center));
      const key = mode + "/" + t + "/" + models.map((m) => m.id).join("_");
      gl.disable(gl.BLEND);
      gl.enable(gl.DEPTH_TEST);
      gl.depthFunc(gl.LEQUAL);
      if (cacheKey !== key) {
        cacheKey = key;
        gl.bindTexture(gl.TEXTURE_2D, null);
        gl.bindFramebuffer(gl.FRAMEBUFFER, shadow);
        gl.viewport(0, 0, size, size);
        gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.enable(gl.POLYGON_OFFSET_FILL);
        gl.polygonOffset(1.2, 2.4);
        depth.use();
        depth.set("pv", sun);
        for (const m of models) bind(depth, m);
        gl.disable(gl.POLYGON_OFFSET_FILL);
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      }
      gl.viewport(0, 0, W, H);
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.clearColor(0.082, 0.112, 0.097, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.disable(gl.DEPTH_TEST);
      gl.bindVertexArray(null);
      common(floor, E, sun, state, 2.46);
      floor.set(
        "ray",
        frame.map((v) => -v),
      );
      floor.set(
        "axis",
        vertical.map((v) => v * Math.tan(fov / 2)),
      );
      floor.set(
        "side",
        sideways.map((v) => v * aspect * Math.tan(fov / 2)),
      );
      floor.set("elevation", mode === "bridge" ? -0.43 : mode === "ship" ? -1.43 : 0);
      floor.set("gridOn", grid && !ortho ? 1 : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.enable(gl.DEPTH_TEST);
      common(wood, E, sun, state);
      wood.set("pv", pv);
      for (const m of models) {
        const active = choice === m.id,
          layer = state.tint[m.group];
        wood.set("chosen", active ? 1 : 0);
        wood.set("mixin", colors && layer ? 0.832 : 0);
        wood.set("tint", layer || [0, 0, 0]);
        wood.set("fade", choice && !active ? 0.23 : 0);
        wood.set("shade", 1);
        bind(wood, m);
      }
      gl.bindVertexArray(null);
      last = models;
      return { right: sideways, up: vertical, units: cheight / canvas.clientHeight };
    }
    // Single-sample IDs. A resolved MSAA edge can otherwise interpolate
    // two part numbers into a valid but unrelated index.
    const hits=gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER,hits);
    function attachment(format,location) {
      const r=gl.createRenderbuffer();
      gl.bindRenderbuffer(gl.RENDERBUFFER,r);
      gl.renderbufferStorage(gl.RENDERBUFFER,format,5,5);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER,location,gl.RENDERBUFFER,r)
    }
    attachment(gl.RGBA8,gl.COLOR_ATTACHMENT0);
    attachment(gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error("无法创建点选画布");
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    const sampleOrder=Array.from({length:25},(_,i)=>i).sort((a,b)=>{
      const d=i=>(i%5-2)**2+(Math.floor(i/5)-2)**2;
      return d(a)-d(b)
    });
    function pick(ax, ay) {
      if (!last) return;
      const rect=canvas.getBoundingClientRect();
      const x=Math.floor(ax*canvas.width/rect.width),y=canvas.height-Math.floor(ay*canvas.height/rect.height)-1;
      gl.bindFramebuffer(gl.FRAMEBUFFER,hits);
      gl.viewport(2-x,2-y,canvas.width,canvas.height);
      gl.disable(gl.DITHER);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      select.use();
      select.set("pv", projection);
      for (const m of last) {
        select.set("id", m.id);
        bind(select, m);
      }
      const b=new Uint8Array(100);
      gl.readPixels(0,0,5,5,gl.RGBA,gl.UNSIGNED_BYTE,b);
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      gl.viewport(0,0,canvas.width,canvas.height);
      gl.enable(gl.DITHER);gl.bindVertexArray(null);
      const idx=sampleOrder.find(i=>b[4*i+3]===255);
      return idx===undefined ? null:last.find(m=>m.id===b[4*idx]);
    }
    return {
      paint,
      pick,
      project: (p) => project(projection, p, canvas.clientWidth, canvas.clientHeight),
      error: () => gl.getError(),
    };
  }
  return { renderer, look, mult, rigid, sum, sub, cross, pers };
})();
