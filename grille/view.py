"""Build a self-contained WebGL viewer from the grille CAD export."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / 'rev-f' / 'design' / 'viewer.template.html'


def renderer():
    """Reuse the Rev F shaders, orthographic fit, buffer loading and orbit controls."""
    source = TEMPLATE.read_text(encoding='utf8')

    def take(start, end):
        i = source.index(start)
        return source[i:source.index(end, i)]

    gl = take("const dot=", "  function visible(")
    gl = gl.replace("hero:[0.85,0.58]", "hero:[0.40,0.25]")
    # Use the rear face of the grille at Z=0. The sample ribs extend forward to Z=-20.
    gl = gl.replace("p[i+2]-84", "p[i+2]").replace("position-vec3(0.,0.,84.)", "position")
    gl = gl.replace('prefix==="03"?Math.min(.22,part.opacity??1):part.opacity??1', "part.opacity??1")
    gl = gl.replace("meshes.filter(p=>groups.get(p.id).visible)",
                    "meshes.filter(p=>matches(p)&&groups.get(p.id).visible)")
    gl = gl.replace("const length=[.025,.05,.1,.25,.5,1,2,4,8].map(x=>25.4*x)",
                    "const length=[1,2,5,10,20,25,50,100]")
    gl = gl.replace('(length/25.4).toFixed(length<1?3:2)+" in"', 'length+" mm"')
    gl = gl.replace("function view(key){", "function view(key){stop();views.hero=angle(explode);")
    gl = gl.replace("    part.tri=new Float32Array(part.tri);\n", "")
    gl = gl.replace("frame(parts,basis,explode,w,h)", "frame(parts,basis,explode,w*.96,h*.91)")
    gl = gl.replace("    pending=false;", "    pending=false;\n    if(spinning)tick();")
    inputs = take("  function magnify(", '  if(matchMedia("(max-width:860px)")')
    inputs = inputs.replace("function rotate(dx,dy){", "function rotate(dx,dy){stop();")
    inputs = inputs.replace("canvas.onpointerdown=e=>{", "canvas.onpointerdown=e=>{stop();")
    return gl + CONTROLS + inputs + source[source.index('  if("ResizeObserver" in window)'):]


HEAD = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f8faf9">
<meta name="description" content="Compare two R20 grille bracket concepts in 3D. Rotate and separate the clamp, pads, cradle and camera. Download the full-size fit gauge.">
<title>R20 grille mount · Reported Hardware</title>
<style>
:root{color-scheme:light;--ink:#122f39;--muted:#516770;--sea:#006e61;--paper:#f8faf9;--line:#d1dede;--pale:#e6f4ef}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1580px;margin:auto;padding:0 clamp(16px,3vw,54px) 22px}
button,input{font:inherit;color:inherit;accent-color:var(--sea)}
button,a,summary,label,input{cursor:pointer;touch-action:manipulation}
a{color:var(--sea);text-underline-offset:3px;text-decoration-thickness:1px}
button,.links a{display:inline-flex;align-items:center;justify-content:center;gap:7px;border:0;background:none;padding:0 12px;min-height:40px;font-size:14px;line-height:1.25;font-weight:600;border-radius:7px;text-decoration:none}
button:hover,.links a:hover, .part:hover{background:var(--pale)}
button[aria-pressed=true]{background:var(--ink);color:white}
:focus-visible{outline:3px solid #258b80;outline-offset:2px}
svg{fill:none;stroke:currentColor;stroke-width:1.7;stroke-linejoin:round;stroke-linecap:round;width:19px;height:19px;flex:none}
[hidden]{display:none!important}
header,.title,.links,.views,.modes,.slider,.tools,.foot,summary,.inspect,.part,.zoom{display:flex;align-items:center}
header,.foot,.tools,summary,.inspect{justify-content:space-between}
header{min-height:100px;gap:14px}
.title{gap:16px}
h1{margin:0;font-size:clamp(23px,2.2vw,34px);font-weight:620;letter-spacing:-.046em;line-height:1.2}
h1 span{color:var(--sea);font-weight:730}
.status{font-size:13px;color:var(--muted);margin:5px 0 0}
.links{gap:8px}
.links a{border:1px solid #abc1c0;padding-inline:16px}
.links a:last-child{background:var(--sea);color:#fff;border-color:var(--sea)}
.links a:last-child:hover{background:#00594f}
.workspace{display:grid;grid-template-columns:minmax(0,1fr) 300px;grid-template-rows:auto minmax(0,1fr) auto;grid-template-areas:"inspect modes" "stage parts" "tools parts";border:1px solid var(--line);border-radius:14px;background:white;overflow:hidden}
.inspect{grid-area:inspect;padding:10px 15px;gap:8px}
.views{gap:2px}
#spin{color:var(--sea)}
#spin[aria-pressed=true]{background:var(--pale)}
.stage{grid-area:stage;position:relative;min-height:420px;background:radial-gradient(circle,#8aaca930 .85px,transparent 1px) center/24px 24px,radial-gradient(ellipse at center,#fff 0%,#f0f5f4 95%);border-block:1px solid var(--line)}
canvas{display:block;position:absolute;inset:0;height:100%;width:100%;touch-action:none;cursor:grab}
canvas:active{cursor:grabbing}
canvas:focus-visible{outline-offset:-3px}
.scale,.empty,.stageNote{position:absolute;pointer-events:none;color:var(--muted)}
.scale{bottom:14px;left:18px;white-space:nowrap;text-align:center;font:12px ui-monospace,monospace;background:#f8faf9d9}
.scale:after{content:"";display:block;border:solid currentColor;border-width:0 1px 1px;height:5px;margin-top:3px}
.stageNote{left:18px;top:14px;font-size:13px;background:#f8faf9d9}
.empty{inset:46% 0 auto;text-align:center}
.zoom{position:absolute;right:13px;bottom:10px;background:#fffffff2;border-radius:8px;border:1px solid var(--line);padding:2px}
.zoom button{padding:0;min-width:36px;min-height:36px}
#zoom{font:12px ui-monospace,monospace;min-width:45px;text-align:center}
#fit{border-radius:0 6px 6px 0;border-left:1px solid var(--line)}
.tools{grid-area:tools;padding:12px 16px;gap:16px}
.slider{gap:12px;flex:1;max-width:525px}
.slider input{margin:0;min-width:55px;flex:1;height:40px;touch-action:pan-y}
#expand{background:var(--pale);color:var(--sea);min-width:100px}
#expand:hover{background:#cdebe2}
output{min-width:36px;text-align:right;font:13px ui-monospace,monospace;color:var(--sea)}
#hide{margin:0;width:18px;height:18px}
.hide{display:flex;align-items:center;gap:8px;min-height:40px;font-size:14px;font-weight:570}
#reset{color:var(--muted)}
.modes{grid-area:modes;align-items:stretch;padding:16px 16px 0;gap:8px;flex-direction:column;border-left:1px solid var(--line)}
.modes button{justify-content:flex-start;border:1px solid var(--line);text-align:left;min-height:66px;flex:1;gap:14px;font-size:15px}
.modes button[aria-pressed=true]{border-color:var(--ink)}
.modes svg{width:36px;height:38px;color:var(--sea)}
.modes [aria-pressed=true] svg{color:#8ce4d2}
.modes small{font-weight:400;font-size:13px;display:block;margin-top:4px;color:var(--muted)}
.modes [aria-pressed=true] small{color:#e5f1ee}
.parts{grid-area:parts;padding:0 16px 12px;border-left:1px solid var(--line);min-height:0;overflow:auto}
#usage{font-size:14px;margin:14px 0 16px;line-height:1.5}
details{border-top:1px solid var(--line)}
summary{font-weight:610;list-style:none;height:49px}
summary::-webkit-details-marker{display:none}
summary:after{content:"+";font-size:21px;font-weight:400}
details[open] summary:after{content:"−"}
.part{padding:8px 3px;gap:9px;min-height:39px;border-bottom:1px solid #e9eded;font-size:14px}
.part i{border-radius:3px;box-shadow:inset 0 0 0 1px #0002;flex:none;width:12px;height:12px}
.part input{margin:0 0 0 auto;flex:none;width:17px;height:17px}
.part:has(input:not(:checked)) span{color:var(--muted)}
#all{margin-top:4px;padding-inline:3px;color:var(--sea)}
.foot{font-size:13px;margin-top:13px;gap:8px 24px;color:var(--muted);flex-wrap:wrap}
.foot span{display:flex;flex-wrap:wrap;gap:8px 16px}
#fallback{text-align:center}
#fallback img{display:block;max-height:70dvh;max-width:100%;margin:auto;border-radius:12px}
#fallback p{color:var(--muted)}
@media(min-width:951px){
 .workspace{height:clamp(625px,calc(100dvh - 157px),1040px)}
 .modes{grid-row:1/3;align-self:start;height:156px}
 .parts{grid-row:1/4;margin-top:156px;scrollbar-width:thin}
 .part{min-height:clamp(30px,calc((100dvh - 505px)/11),44px);padding:4px 3px}
 #usage{margin:12px 0}
 #all{min-height:34px;margin-top:3px}
 summary{height:43px}
}
@media(max-width:950px){
 header{min-height:90px}
 .workspace{grid-template-columns:1fr;grid-template-rows:auto auto auto auto auto;grid-template-areas:"modes" "inspect" "stage" "tools" "parts"}
 .modes{flex-direction:row;border:none;padding:10px 10px 0}
 .modes button{justify-content:center;min-height:58px}
 .parts{border:0;border-top:1px solid var(--line);padding:0 16px}
 #parts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:24px}
 .part{min-height:44px}
 .stage{min-height:0;height:clamp(300px,48dvh,645px)}
}
@media(max-width:630px){
 main{padding:0 10px 16px}
 header{padding:13px 4px 10px;gap:10px;align-items:stretch;flex-direction:column}
 h1{font-size:24px}
 .status{font-size:12px;margin-top:3px}
 .links a{flex:1;font-size:13px;padding-inline:5px;min-height:37px}
 .modes{gap:6px;padding:8px 8px 0}
 .modes button{font-size:14px;padding:3px;gap:7px;min-height:54px}
 .modes svg{width:25px;height:30px}
 .modes small{font-size:12px;margin-top:2px}
 .inspect{padding:5px 6px;gap:1px}
 .views{gap:0}
 .views button,#spin{min-height:37px;font-size:13px;padding:0 clamp(6px,2vw,11px)}
 #spin{gap:4px}
 .stage{height:clamp(245px,40dvh,430px)}
 .scale{left:10px;bottom:9px;font-size:11px}
 .zoom{right:8px;bottom:6px}
 .zoom button{min-width:33px;min-height:33px}
 .stageNote{left:11px;top:9px;font-size:12px}
 .tools{padding:7px 12px 3px;gap:0 14px;flex-wrap:wrap}
 .slider{flex:1 0 100%;gap:10px;max-width:none}
 .slider button{font-size:13px}
 #expand{min-width:88px}
 #reset{padding-inline:2px}
 #usage{font-size:13px;margin:11px 0}
 .parts{padding:0 12px}
 #parts{grid-template-columns:1fr}
 .foot{font-size:12px}
}
@media(max-width:359px){
 .modes svg,#spin svg{display:none}
 .views button,#spin{padding-inline:6px}
 .links a{font-size:12px}
}
</style>
</head>
<body>
<main>
 <header>
  <div>
   <h1><span>R20</span> grille mount</h1>
   <p class="status">Concept study · Sample grille · Vehicle fit unverified</p>
  </div>
  <div class="links">
   <a href="./R20-exploded.mp4"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4z" fill="currentColor"/></svg>Assembly video</a>
   <a href="./R20-fit-gauge.pdf"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6zM17 11.5h1"/></svg>Print fit gauge</a>
  </div>
 </header>
 <div class="workspace" id="board" hidden>
  <div class="modes" role="group" aria-label="Clamp options">
   <button id="A" aria-pressed="true">
    <svg viewBox="0 0 36 38" aria-hidden="true"><rect x="5" y="3" width="9" height="32" rx="1"/><rect x="22" y="3" width="9" height="32" rx="1"/><path d="M9.5 8v6m0 10v6m17-22v6m0 10v6"/></svg>
    <span>A · Slat bars<small>25.4 × 64 mm</small></span>
   </button>
   <button id="B" aria-pressed="false">
    <svg viewBox="0 0 36 38" aria-hidden="true"><path d="M3 4h13v13H3zM20 4h13v13H20zM3 21h13v13H3zM20 21h13v13H20z"/><circle cx="9.5" cy="10.5" r="2.1"/><circle cx="26.5" cy="10.5" r="2.1"/><circle cx="9.5" cy="27.5" r="2.1"/><circle cx="26.5" cy="27.5" r="2.1"/></svg>
    <span>B · Mesh tabs<small>25.4 mm square</small></span>
   </button>
  </div>
  <div class="inspect">
   <div class="views" role="group" aria-label="Viewing angle">
    <button data-view="hero" aria-pressed="true">¾ view</button><button data-view="front">Front</button>
    <button data-view="side">Side</button><button data-view="rear">Rear</button>
   </div>
   <button id="spin" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 17C-4 14 0 6 12 6c13 0 15 12 1 12H9m4-4-4 4 4 4"/></svg><span>Spin</span></button>
  </div>
  <div class="stage">
   <canvas id="model" tabindex="0" aria-label="3D grille mount. Drag or press arrow keys to turn. Plus or minus to zoom. Home to reset."></canvas>
   <span class="stageNote" id="note">Drag to rotate · Pinch or scroll to zoom</span>
   <div id="scale" class="scale"></div>
   <div class="empty" id="empty" hidden>Choose a part or reset the view.</div>
   <div class="zoom" role="group" aria-label="Zoom">
    <button id="minus" aria-label="Zoom out"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg></button>
    <span id="zoom">100%</span>
    <button id="plus" aria-label="Zoom in"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg></button>
    <button id="fit" aria-label="Fit to window" title="Fit to window"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/></svg></button>
   </div>
  </div>
  <div class="tools">
   <div class="slider">
    <button id="expand">Explode</button>
    <input type="range" id="explode" min="0" max="100" value="0" aria-label="Exploded spacing">
    <output id="spacing" for="explode">0%</output>
   </div>
   <label class="hide"><input type="checkbox" id="hide"> Hide grille</label>
   <button id="reset"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 3v6h6M4 9a8.5 8.5 0 1 1 .8 8"/></svg>Reset</button>
  </div>
  <aside class="parts">
   <p id="usage" aria-live="polite"></p>
   <details id="legend" open>
    <summary>Components</summary>
    <div id="parts"></div>
    <button id="all">Show all parts</button>
   </details>
  </aside>
 </div>
 <section id="fallback">
  <p>Interactive rotation requires WebGL and JavaScript. <a href="./R20-exploded.mp4">Watch the assembly video</a>.</p>
  <img loading="lazy" src="./R20-grille.jpg" alt="R20 camera and clamp on a sample grille">
 </section>
 <footer class="foot">
  <div>122 × 70 mm face · Check 102 mm behind the grille. The 25 mm cable allowance is provisional.</div>
  <span><a href="./R20-camera.mp4">Camera video</a><a href="../">Cube viewer</a><a href="https://github.com/snooplsm/reported-hardware/tree/main/grille">Fit study and CAD</a></span>
 </footer>
</main>
<script>
"use strict";
const $=id=>document.getElementById(id), canvas=$("model");
function fallback(){
  $("board").hidden=true;
  $("fallback").hidden=false;
}
'''

CONTROLS = r'''
  const params=new URLSearchParams(location.search);
  let variant,spinning=false,previousTime=0;
  const matches=p=>p.variant===variant||p.variant==="both";
  function tick(){
    const t=performance.now();
    yaw+=Math.min(t-previousTime,50)*Math.PI/8000;
    previousTime=t;
    refresh();
  }
  function spin(enable){
    spinning=enable;
    previousTime=performance.now();
    $("spin").setAttribute("aria-pressed",String(enable));
    $("spin").querySelector("span").textContent=enable?"Pause":"Spin";
    if(enable)mark("");
    refresh();
  }
  function stop(){if(spinning)spin(false)}
  $("spin").onclick=()=>spin(!spinning);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
  function visible(id,value){
    const group=groups.get(id);
    group.visible=group.box.checked=value;
    if(id==="01")$("hide").checked=!value;
    fit();
  }
  for(const [id,g] of [...groups].sort(([a],[b])=>a.localeCompare(b))){
    const label=document.createElement("label");label.className="part";
    g.chip=document.createElement("i");
    g.text=document.createElement("span");
    g.box=document.createElement("input");g.box.type="checkbox";g.box.checked=true;
    g.box.onchange=()=>visible(id,g.box.checked);
    label.append(g.chip,g.text,g.box);
    $("parts").append(label);
  }
  function select(key){
    variant=key;
    for(const id of ["A","B"])$(id).setAttribute("aria-pressed",String(id===key));
    for(const [id,g] of groups){
      const item=meshes.find(p=>p.id===id&&matches(p));
      g.text.textContent=item.name.slice(3);
      g.chip.style.background=item.color;
    }
    $("usage").textContent=key==="A"?
      "Two slotted bars spread the clamp force across fixed ribs. Check for continuous support under each bar.":
      "Four independent tabs rest on separate sections of mesh. Check for firm support under every tab.";
    fit();
  }
  for(const id of ["A","B"])$(id).onclick=()=>{
    select(id);
    if(location.protocol.startsWith("http")){
      const url=new URL(location.href);
      url.searchParams.set("variant",id);
      history.replaceState(null,"",url);
    }
  };
  $("hide").onchange=()=>visible("01",!$("hide").checked);
  $("all").onclick=()=>{for(const id of groups.keys())visible(id,true)};
  function angle(amount){return [.40+.60*amount,.25+.19*amount]}
  function separate(value){
    const atHero=document.querySelector('[data-view="hero"]').getAttribute("aria-pressed")==="true";
    explode=value/100;
    $("explode").value=value;
    $("expand").textContent=explode?"Assemble":"Explode";
    if(atHero||(explode&&Math.abs(Math.sin(yaw))<.06&&Math.abs(pitch)<.06))view("hero");
    fit();
  }
  $("explode").oninput=()=>separate(Number($("explode").value));
  $("expand").onclick=()=>separate(explode?0:100);
  $("fit").onclick=fit;
  $("reset").onclick=()=>{$("all").onclick();separate(0);view("hero")};
  if(matchMedia("(max-width:950px)").matches)$("legend").open=false;
  $("fallback").hidden=true;
  $("board").hidden=false;
  select((params.get("variant")||"").toUpperCase()==="B"?"B":"A");
  if(params.get("grille")==="off")visible("01",false);
  separate(clamp(Number(params.get("explode"))||0,0,100));
'''


def geometry():
    """Index repeated XYZ triples per solid, preserving CAD triangle order and normals."""
    parts = json.loads((HERE/'meshes.json').read_text(encoding='utf8'))
    for part in parts:
        src = part.pop('tri')
        part.pop('original',None)
        assert len(src) % 9 == 0 and part['variant'] in ('A','B','both')
        lookup = {}
        it = iter(src)
        part['indices'] = [lookup.setdefault(xyz,len(lookup)) for xyz in zip(it,it,it)]
        part['points'] = [v for point in lookup for v in point]
    data = json.dumps(parts,separators=(',',':'),allow_nan=False)
    return "const meshes=" + data + r''';
for(const p of meshes){
  const xyz=p.points,ids=p.indices;
  p.tri=new Float32Array(ids.length*3);
  for(let j=0;j<ids.length;j++){
    const i=ids[j]*3;
    p.tri[3*j]=xyz[i];p.tri[3*j+1]=xyz[i+1];p.tri[3*j+2]=xyz[i+2];
  }
  delete p.points;delete p.indices;
}
'''


if __name__ == '__main__':
    (HERE/'index.html').write_text(HEAD + geometry() + renderer(),encoding='utf8',newline='\n')
