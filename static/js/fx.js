const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
// Words appear one by one as you scroll through the hero
document.querySelectorAll('.words').forEach(el=>el.innerHTML=el.textContent.trim().split(/\s+/).map(w=>`<span>${w}</span>`).join(' '));
const spans=[...document.querySelectorAll('.words span')],form=document.querySelector('#searchForm'),hero=document.querySelector('#hero');
let prog=0;
function onScroll(){
  prog=still?1:Math.min(1,Math.max(0,scrollY/(hero.offsetHeight-innerHeight)));
  spans.forEach((s,i)=>s.classList.toggle('on',prog>=i/spans.length*.8));
  form.classList.toggle('off',prog<.8);
  document.querySelector('.cue').hidden=prog>.1;
}
addEventListener('scroll',onScroll,{passive:true});onScroll();
// Cards and headings rise in as they enter the screen
const seen=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');seen.unobserve(e.target)}}),{rootMargin:'0px 0px -12% 0px'});
const watch=()=>document.querySelectorAll('main h2,.card,.chat').forEach(el=>{if(!el.classList.contains('pop')){el.classList.add('pop');seen.observe(el)}});
new MutationObserver(watch).observe(document.querySelector('main'),{childList:true,subtree:true});watch();

// Full-body 3D robot
(function(){
  const box=document.querySelector('#bot');if(!window.THREE)return;
  let r;try{r=new THREE.WebGLRenderer({antialias:true,alpha:true})}catch(e){return}
  box.innerHTML='';box.append(r.domElement);
  r.setPixelRatio(Math.min(devicePixelRatio,2));r.shadowMap.enabled=true;r.outputEncoding=THREE.sRGBEncoding;
  const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(32,1,.1,100);cam.position.set(0,.4,12);
  scene.add(new THREE.HemisphereLight(0xffffff,0x35207a,.8));
  [[0xffffff,.9,4,6,6],[0xff4fa0,.9,-6,2,-2],[0x35d6ff,.8,6,0,-3]].forEach(([c,i,x,y,z],n)=>{const l=new THREE.DirectionalLight(c,i);l.position.set(x,y,z);l.castShadow=!n;scene.add(l)});
  const mat=(color,o={})=>new THREE.MeshPhysicalMaterial({color,metalness:.35,roughness:.25,clearcoat:1,clearcoatRoughness:.1,...o});
  const white=mat(0xf4f6ff),blue=mat(0x3567ff),pink=mat(0xff3d86),gold=mat(0xffb000,{metalness:.8}),dark=mat(0x0b0d22,{metalness:.7}),glow=new THREE.MeshBasicMaterial({color:0x4dfcff});
  function add(p,g,m,x=0,y=0,z=0,s){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);if(s)o.scale.set(...s);o.castShadow=o.receiveShadow=true;p.add(o);return o}
  const ball=n=>new THREE.SphereGeometry(n,40,32),tube=(a,b,h)=>new THREE.CylinderGeometry(a,b,h,32),ring=(a,b)=>new THREE.TorusGeometry(a,b,16,48);
  const group=(p,x,y,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
  const bot=group(scene,0,0);
  // torso and hips
  add(bot,ball(1),white,0,.25,0,[.95,1.05,.7]);add(bot,ball(.6),blue,0,-.65,0,[1.1,.7,.8]);
  add(bot,ring(.32,.07),gold,0,.4,.69);add(bot,ball(.24),glow,0,.4,.65,[1,1,.5]);
  add(bot,tube(.22,.28,.35),dark,0,1.35);
  // head
  const head=group(bot,0,2.15);
  add(head,ball(.85),white,0,0,0,[1.1,.92,.95]);add(head,ball(.7),dark,0,-.02,.25,[1.08,.72,.9]);
  const eyes=[-.27,.27].map(x=>add(head,ball(.12),glow,x,.05,.87,[1,1.2,.5]));
  add(head,new THREE.TorusGeometry(.18,.03,8,32,Math.PI),glow,0,-.17,.87).rotation.z=Math.PI;
  [-.95,.95].forEach(x=>add(head,tube(.28,.28,.18),pink,x).rotation.z=Math.PI/2);
  add(head,tube(.03,.03,.45),gold,0,.95);add(head,ball(.13),pink,0,1.22);
  // limbs: shoulder/hip -> joint -> elbow/knee -> hand/foot
  function limb(x,y,leg){
    const a=group(bot,x,y);
    add(a,ball(leg?.25:.32),leg?dark:pink);add(a,tube(.2,.17,.75),white,0,-.48);
    const b=group(a,0,-.92);
    add(b,ball(.19),gold);add(b,tube(.22,.15,.75),blue,0,-.45);
    if(leg)add(b,ball(.35),pink,0,-.95,.15,[.95,.55,1.45]);
    else{add(b,ball(.23),dark,0,-.98);[-.12,0,.12].forEach(f=>add(b,tube(.05,.04,.3),white,f,-1.23))}
    return[a,b];
  }
  const left=limb(-1.12,.8),right=limb(1.12,.8);limb(-.42,-1,true);limb(.42,-1,true);
  left[0].rotation.z=-.22;
  const floor=add(scene,new THREE.CircleGeometry(2,48),mat(0x7b4dff),0,-3.25);floor.rotation.x=-Math.PI/2;
  const halo=add(scene,ring(2.1,.05),glow,0,-3.22);halo.rotation.x=Math.PI/2;
  let mx=0,my=0;addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5});
  function size(){const w=box.clientWidth,h=box.clientHeight;if(!w||!h)return;r.setSize(w,h);cam.aspect=w/h;cam.position.z=Math.max(12,8/cam.aspect);cam.updateProjectionMatrix()}
  new ResizeObserver(size).observe(box);size();
  (function tick(t=0){
    const s=still?0:t/1000;
    right[0].rotation.z=2.2;right[1].rotation.z=.6+Math.sin(s*5)*.35;
    head.rotation.set(my*.4,mx*.8,0);bot.rotation.y=mx*.3+Math.sin(prog*Math.PI*2)*.5;
    bot.position.y=Math.sin(s*2)*.05;
    eyes.forEach(e=>e.scale.y=s%4>3.85?.1:1.2);
    r.render(scene,cam);requestAnimationFrame(tick);
  })();
})();
