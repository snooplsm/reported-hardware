"""Combine both designs in a single offline viewer. Uses original Rev F files, unmodified."""
from pathlib import Path
import base64,json,re
from stack import mini
from compare import draw
out=Path(__file__).resolve().parents[1]
orig=out.parent/'rev-f'
def uri(svg):return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode('utf8')).decode()
def encode(o):return json.dumps(o,separators=(',',':'))
page=(orig/'design/viewer.template.html').read_text(encoding='utf8')
old=(orig/'viewer.html').read_text(encoding='utf8')
original=json.loads(old.split('const meshes=',1)[1].split(';\nconst $=',1)[0])
revision=mini()
# Reuse unchanged meshes, so an offline file can show both versions efficiently.
lookup={encode(mesh):i for i,mesh in enumerate(original)}
changes=[lookup.get(encode(mesh),mesh) for mesh in revision]
def put(a,b):
    global page
    assert a in page,a
    page=page.replace(a,b)
put('__LED_IMAGE__',uri((orig/'ring.svg').read_text(encoding='utf8')))
put('__WIRE_IMAGE__',uri((orig/'design/connections.svg').read_text(encoding='utf8')))
put('</style>','''#layout {display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px;}
#layout a{border-radius:8px;padding:8px 13px;font-weight:620;font-size:13px;background:#dce7eb;color:#173848;text-decoration:none}
#layout a.on{color:white;background:#00796c}
#layout a:hover{box-shadow:0 0 0 2px #46988d}
#compare figure{margin:0}
#compare img{max-height:72vh}
#compare .pins{max-width:850px;margin:auto;text-align:center}
@media(max-width:650px){#layout a{padding:8px 3px;text-align:center;flex:1;font-size:12px}#layout{margin-bottom:8px}nav button{font-size:12px}header{height:56px}}
</style>''')
put('  <nav aria-label="Device views">','''  <div id="layout" aria-label="Layout selection"><a id="original" href="?rev=F#model">Original · 5.55″</a><a id="shorter" href="?rev=stack#inside">Stacked · 4.96″</a><a id="comparison" href="?rev=stack#compare">Compare</a></div>
  <nav aria-label="Device views">''')
put('  <section class="plate" id="led"',f'''  <section class="plate" id="compare" hidden>
   <figure><img alt="Side views of both CAD layouts on the same scale. The orange capacitor is now above the memory, saving 15 mm of overall length." src="{uri(draw())}"></figure>
   <div class="pins">The orange capacitor rests on two insulating bridges. The lens, IR ring, three circuit boards and two-wire power connection stay in one unit. Tap <strong>Stacked</strong> to rotate the internals.</div>
  </section>
  <section class="plate" id="led"''')
put('const meshes=__MINI_MESH__;','''const stackMode=new URLSearchParams(location.search).get("rev")!=="F";
const base='''+encode(original)+''';
const meshes=stackMode?('''+encode(changes)+''').map(m=>typeof m==="number"?base[m]:m):base;''')
put('let noGL=false;', '''let noGL=false;
const focusKey=location.hash.slice(1);
if(stackMode){
    document.title="R20 · Stacked study";
    document.querySelector("h1 span").textContent="· Stacked study";
    $("size").innerHTML="<b>Ø 1.48″</b><span>4.69″ to collar</span><span>4.96″ with boot</span><span>Two-wire 12 V input</span>";
    document.querySelector(".note").textContent="The orange capacitor sits on two insulating bridges above the memory. The model shows optical, mechanical and wiring envelopes. Final PCB routing, RF, vibration, temperature and sealing tests are pending.";
    document.querySelector("#power img").src="'''+uri((out/'design/wiring.svg').read_text(encoding='utf8'))+'''";
    document.querySelector("#power img").alt="Stacked assembly and rear power wire cross-section.";
    document.querySelector("#power .pins:last-child").innerHTML="<strong>Inside the plastic sleeve</strong><br>GPS faces up in blue. LTE runs along the bottom in amber. Wi-Fi and Bluetooth LE share the gold antenna at the rear. The side view shows the projection of the power wires.";
}
''')
put('function panel(id){','''function panel(id){
  $("compare").hidden=id!=="compare";
  for (const key of ["comparison","original","shorter"])$(key).classList.toggle("on",key===(id==="compare"?"comparison":stackMode?"shorter":"original"));
  if (id==="compare")$("size").innerHTML="<b>Ø 1.48″</b><span>15 mm shorter</span><span>10.6% reduction</span><span>Two-wire 12 V input</span>";
  else $("size").innerHTML=stackMode?"<b>Ø 1.48″</b><span>4.69″ to collar</span><span>4.96″ with boot</span><span>Two-wire 12 V input</span>":"<b>Ø 1.48″</b><span>5.28″ to collar</span><span>5.55″ with boot</span><span>Two-wire 12 V input</span>";''')
put('["power","led"].includes', '["power","led","compare"].includes')
put('noGL=true; panel("power");','noGL=true; panel(stackMode?"compare":"power");')
put('  if(matchMedia("(max-width:860px)")','''  function showStack(){
    $("all").onclick();
    $("hide").checked=true;
    $("hide").onchange();
    for(const key of ["05","35","36","09","17","18","37"])visible(key,false);
    view("side");
    pitch=.20; yaw=1.37;
    refresh();
  }
  if(focusKey==="inside")showStack();
  $("hide").addEventListener("change",()=>{if(!$("hide").checked)for(const key of ["05","35","36","09","17","18","37"])visible(key,true)});
  window.addEventListener("hashchange",()=>{if(location.hash==="#inside")showStack()});
  $("shorter").addEventListener("click",()=>{if(stackMode)showStack()});
  if(matchMedia("(max-width:860px)")''')

put('panel(key);history.replaceState','if(key==="model"&&stackMode&&$("compare").hidden===false&&!noGL)$("reset").click();panel(key);history.replaceState')
(out/'viewer.html').write_text(page,encoding='utf8')
