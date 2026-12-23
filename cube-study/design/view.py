"""Two square mechanical layouts. Generate viewer using neighboring Rev F template."""
from cube import *
import base64
out=Path(__file__).resolve().parents[1]
orig=out.parent/'rev-f'
p=(orig/'design/viewer.template.html').read_text(encoding='utf8')
def rep(a,b):
    global p
    assert a in p,a
    p=p.replace(a,b)
def js(s):return json.dumps(s,separators=(',',':'))
normal=cube(60)
small=cube(58)
lk={js(m):i for i,m in enumerate(normal)}
packed=[lk.get(js(m),m) for m in small]
rep('Reported R20 · Rev F','R20 · Cube study')
rep('· Rev F','· Cube study')
rep('  <nav aria-label="Device views">','''  <nav aria-label="Cube size" style="margin-bottom:10px">
  <button id="large">60 mm cube</button><button id="small">58 mm cube</button><button id="inside">Open case</button>
  </nav><nav aria-label="Device views" hidden>''')
rep('const meshes=__MINI_MESH__;','''const is58=new URLSearchParams(location.search).get("side")==="58";
const master='''+js(normal)+''';
const meshes=is58?('''+js(packed)+''').map(m=>typeof m==='number'?master[m]:m):master;''')
rep('let noGL=false;', '''let noGL=false;
document.title=is58?"R20 · 58 mm cube":"R20 · 60 mm cube";
$("size").innerHTML=is58?"<b>2.28″ each side</b><span>2.68″ through boot</span><span>CAD study</span>":"<b>2.36″ each side</b><span>2.76″ through boot</span><span>CAD study</span>";
$("large").setAttribute("aria-pressed",String(!is58));$("small").setAttribute("aria-pressed",String(is58));
for(const key of ["large","small"])$(key).onclick=()=>{
  const url=new URL(location.href);
  url.searchParams.set("side",key==="small"?58:60);
  url.hash=$("hide").checked?"inside":"model";location.href=url.href
};''')
rep('  <section class="plate" id="led" hidden><img alt="Front and rear LED circuits" src="__LED_IMAGE__"></section>','  <section id="led" hidden></section>')
i=p.index('  <section class="plate" id="power"')
j=p.index('  <footer',i)
p=p[:i]+'''  <section class="plate" id="power" hidden>
  <div class="pins">WebGL is unavailable. Use the supplied still images to review the assembly.</div></section>
  <section class="info"><strong>One rear power lead</strong> · Red +12 V and black return. The camera, processor, IR and radios stay inside. Cable and mounting clearance are extra.</section>
  <section class="info"><strong>Open case</strong> shows the 50 × 38 mm carrier behind the optics, the diagonal LTE antenna below, GPS above and Wi-Fi at the top of the board.</section>
''' + p[j:]
rep('</style>','''.info{font-size:14px;line-height:1.55;margin:12px 2px 4px;color:#325063}
.info strong{color:#006e63}
@media(max-width:540px){.stage{height:clamp(300px,43dvh,420px)}.info{font-size:13px}}
</style>''')
rep('  <noscript>Enable JavaScript to rotate the model.<img width="100%" src="__WIRE_IMAGE__" alt="Front sensor, internal antennas and sealed two-wire tail"></noscript>','  <noscript>Enable JavaScript to rotate the model.</noscript>')
rep('Hide the shell to see the GPS antenna in blue and the LTE antenna in orange. Wi-Fi and BLE share the gold antenna at the rear. Only the two power wires leave the enclosure. The cable is shown shortened and cut back.','The blue GPS antenna faces upward. The orange LTE antenna lies diagonally across the floor. A metal insert in the rear cover carries heat from the processor. The case, wiring and board are nominal space reservations.')
rep('["01","02","25","42"]','["01","02","25","42","05","09"]')
rep('  if(matchMedia("(max-width:860px)")','''  function sync(){
    $("inside").textContent=$("hide").checked?"Close case":"Open case";
    $("inside").setAttribute("aria-pressed",String($("hide").checked));
  }
  $("inside").onclick=()=>{ $("hide").click(); if($("hide").checked){view("rear");yaw=2.34;pitch=.38;refresh()}else view("hero");sync() };
  for(const key of ["reset","pcb","hide","all","parts"])$(key).addEventListener("click",()=>requestAnimationFrame(sync));
  if(location.hash==="#inside")$("inside").click();
  if(matchMedia("(max-width:860px)")''')
rep('hero:[0.85,0.58]','hero:[0.65,0.36]')
assert not "__WIRE_IMAGE__" in p
(out/'viewer.html').write_text(p,encoding='utf8')
