import * as T from 'three';
import {OrbitControls} from './vendor/OrbitControls.js';
import {GLTFLoader} from './vendor/GLTFLoader.js';

const $ = id => document.getElementById(id);
const base = new URL('./', location.href);
const params = new URLSearchParams(location.search);
const canvasArea = $('viewport'), stage = canvasArea.closest('.stage');
const status = $('status');
const initialTheme = localStorage.getItem('pcb-theme') ?? (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
let renderer, scene, controls, camera, model, parts = [], masks = [], substrate = [], legend = [], selected = null, outline;
let ortho = false, radius = .1, home = 'iso';
let spinEnabled = false, spinResume;
const target = new T.Vector3();
const directions = {iso:[.95,1.05,1.25],top:[0,1,.0001],bottom:[0,-1,-.0001],front:[0,.06,1],side:[1,.06,0]};

function text(id, value) { $(id).textContent = value; }
function list(id, rows) {
  $(id).replaceChildren(...rows.flatMap(([key,value]) => {
    const dt = document.createElement('dt'), dd = document.createElement('dd');
    dt.textContent = key; dd.textContent = value; return [dt,dd];
  }));
}
function resize() {
  const width = canvasArea.clientWidth, height = canvasArea.clientHeight;
  renderer.setSize(width,height,false);
  const ar = width / height;
  if (camera.isPerspectiveCamera) camera.aspect = ar;
  else {
    const span = radius * 1.25 / Math.min(ar,1);
    Object.assign(camera,{left:-span*ar,right:span*ar,top:span,bottom:-span});
  }
  camera.updateProjectionMatrix();
}
function cameraMode() {
  const pos = camera?.position.clone();
  const oldTarget = controls?.target.clone();
  clearTimeout(spinResume);
  controls?.dispose();
  camera = ortho ? new T.OrthographicCamera(-1,1,1,-1,.0001,50) : new T.PerspectiveCamera(38,1,.0001,50);
  controls = new OrbitControls(camera,renderer.domElement);
  controls.autoRotate = spinEnabled;
  controls.autoRotateSpeed = 1.35;
  controls.addEventListener('start',()=>{
    clearTimeout(spinResume);
    controls.autoRotate=false;
  });
  controls.addEventListener('end',()=>{
    if (spinEnabled) spinResume=setTimeout(()=>{controls.autoRotate=spinEnabled;},1500);
  });
  controls.minDistance = radius*.35;
  controls.maxDistance = radius*12;
  if (pos) {
    camera.position.copy(pos);
    controls.target.copy(oldTarget);
  }
  resize();
  text('projection',ortho?'Perspective':'Orthographic');
}
function view(name) {
  home = name;
  const v = new T.Vector3(...directions[name]).normalize();
  camera.position.copy(target).addScaledVector(v,radius*3.15 / Math.min(canvasArea.clientWidth/canvasArea.clientHeight,1));
  camera.zoom = 1;
  camera.updateProjectionMatrix();
  controls.target.copy(target);
  controls.update();
}
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem('pcb-theme',theme);
  text('theme',theme==='dark'?'Light theme':'Dark theme');
  if (scene) scene.background = new T.Color(theme==='dark'?'#172535':'#d7e1e8');
}
function updateParts() {
  const shift = Number($('explode').value)*radius/160;
  for (const {object,position,side,group} of parts) {
    object.position.copy(position);
    object.position.y += (side==='Bottom'?-1:1)*shift*group;
    object.visible = $(side==='Bottom'?'bottom-components':'top').checked;
  }
  const inspectCopper = $('copper').checked;
  for (const mesh of masks) mesh.visible = $('mask').checked && !inspectCopper;
  for (const mesh of [...substrate,...legend]) mesh.visible = !inspectCopper;
  model?.updateMatrixWorld(true);
  if (outline && selected) {
    outline.visible = selected.object.visible;
    outline.box.setFromObject(selected.object);
  }
}
function select(ref) {
  selected = parts.find(p=>p.ref===ref) ?? null;
  $('component').value = selected?.ref ?? '';
  list('part-info',selected?[['Reference',selected.ref],['Part / value',selected.info.value],['Footprint',selected.info.footprint],['Side',selected.side]]:[['Selection','Click a component in the viewport.']]);
  if (outline) {scene.remove(outline);outline.geometry.dispose();outline.material.dispose();}
  outline = selected ? new T.Box3Helper(new T.Box3().setFromObject(selected.object),0x74f1c6) : null;
  if (outline) {scene.add(outline);updateParts();}
}
function option(text,value) { return new Option(text,value); }
async function launch() {
  const response = await fetch(new URL('./viewer/boards.json',base));
  if (!response.ok) throw Error('Board metadata could not be loaded');
  const boards = await response.json();
  const requestedBoard = params.get('board');
  const board = Object.hasOwn(boards, requestedBoard) ? requestedBoard : 'quadlink';
  const meta = boards[board];
  text('board-name',meta.name); text('description',meta.description); text('model-note',meta.note);
  list('specs',Object.entries(meta.specs));
  $('repo').href=meta.repo; $('cad').href=meta.cad;
  for (const a of document.querySelectorAll('[data-board]')) a.setAttribute('aria-current',String(a.dataset.board===board));
  for (const [name,url] of Object.entries(meta.drawings)) $('drawing').add(option(name,url));
  const updateDrawing=()=>{
    const url=new URL($('drawing').value,base).href;
    $('preview-link').href=url;
    $('preview').alt=$('drawing').selectedOptions[0].text;
    $('preview').src=url;
  };
  $('drawing').onchange=updateDrawing; updateDrawing();

  renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:params.has('capture')});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.65));
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.20;
  canvasArea.append(renderer.domElement);
  scene=new T.Scene();
  scene.add(new T.HemisphereLight(0xe7f1ff,0x647284,2.45));
  for (const [pos,intensity] of [[[.12,.24,.17],3.1],[[-.19,.09,-.13],1.9]]) {
    const light=new T.DirectionalLight(0xffffff,intensity);light.position.set(...pos);scene.add(light);
  }
  setTheme(initialTheme);
  $('theme').onclick=()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark');
  cameraMode();
  new ResizeObserver(resize).observe(canvasArea);
  const gltf=await new GLTFLoader().loadAsync(new URL(meta.model,base).href);
  model=gltf.scene;
  const box=new T.Box3().setFromObject(model);
  radius=box.getSize(new T.Vector3()).length()/2;
  model.position.sub(box.getCenter(new T.Vector3()));
  scene.add(model);model.updateMatrixWorld(true);
  const refs=new Set();
  model.traverse(o=>{
    const ref=o.name;
    const info=meta.components[ref];
    if(info && !refs.has(ref)) {
      refs.add(ref);
      parts.push({object:o,position:o.position.clone(),side:info.side,group:1+(parts.length%3)*.25,ref,info});
      o.userData.component=ref;
    }
    if(o.userData.layer==='Solder mask') {
      masks.push(o);
      o.traverse(mesh=>{
        if (!mesh.isMesh) return;
        mesh.material=mesh.material.clone();
        mesh.material.opacity=1;
        mesh.material.transparent=false;
        mesh.material.depthWrite=true;
      });
    }
    if(o.userData.layer==='Board substrate')substrate.push(o);
    if(o.userData.layer==='Silkscreen')legend.push(o);
  });
  parts.sort((a,b)=>a.ref.localeCompare(b.ref,undefined,{numeric:true}));
  for(const p of parts)$('component').add(option(p.ref+' · '+p.info.value,p.ref));
  $('bottom-row').hidden=!parts.some(p=>p.side==='Bottom'); $('mask-row').hidden=!masks.length;
  $('copper-row').hidden=!substrate.length;
  for (const id of ['top','bottom-components','mask','copper','explode']) $(id).oninput=updateParts;
  $('component').onchange=()=>select($('component').value);
  const ray=new T.Raycaster();
  let down;
  renderer.domElement.onpointerdown=e=>{down=[e.clientX,e.clientY];};
  renderer.domElement.onpointerup=e=>{
    if(!down || Math.hypot(e.clientX-down[0],e.clientY-down[1])>5 || e.button!==0)return;
    const rect=renderer.domElement.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1),camera);
    const visible=parts.filter(p=>p.object.visible).map(p=>p.object);
    let hit=ray.intersectObjects(visible,true)[0]?.object;
    while(hit && !hit.userData.component)hit=hit.parent;
    select(hit?.userData.component ?? '');
  };
  for(const button of document.querySelectorAll('[data-view]'))button.onclick=()=>view(button.dataset.view);
  $('projection').onclick=()=>{ortho=!ortho;cameraMode();};
  function setSpin(enabled) {
    clearTimeout(spinResume);
    spinEnabled=enabled;
    controls.autoRotate=enabled;
    $('spin').setAttribute('aria-pressed',String(enabled));
  }
  $('spin').onclick=()=>setSpin(!spinEnabled);
  $('reset').onclick=()=>{setSpin(false);$('copper').checked=false;$('explode').value=0;updateParts();view('iso');};
  $('full').onclick=async()=>{try{await (document.fullscreenElement?document.exitFullscreen():stage.requestFullscreen());}catch{status.hidden=false;text('status','Fullscreen is unavailable in this browser.');}};
  view(home);
  status.hidden=true;
  renderer.setAnimationLoop(()=>{controls.update();renderer.render(scene,camera);});
  if(params.has('capture')) {
    scene.background=new T.Color('#1b2937');
    window.captureFrame=(t)=>{
      const a=t*Math.PI*2+.55;
      camera.position.set(Math.sin(a)*radius*2.75,radius*2.15,Math.cos(a)*radius*2.75);
      controls.target.copy(target);controls.update();renderer.render(scene,camera);
    };
  }
  document.body.dataset.ready='true';
}
launch().catch(error=>{status.hidden=false;text('status','Could not open the 3D model. '+error.message);console.error(error);});
