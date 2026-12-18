import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {STLLoader} from 'three/examples/jsm/loaders/STLLoader.js'
const $=s=>document.getElementById(s),scene=new T.Scene(),camera=new T.PerspectiveCamera(33,1,.1,6000),renderer=new T.WebGLRenderer({antialias:true,alpha:true})
const panel=$('scene');panel.append(renderer.domElement);renderer.setPixelRatio(Math.min(2,devicePixelRatio))
camera.up.set(0,0,1)
const ctl=new OrbitControls(camera,renderer.domElement)
scene.add(new T.HemisphereLight(0xfffaf3,0xbfdbef,1.7))
for(let a of [[3,-4,5,2],[-2,4,3,1],[5,4,1,1.4]]){
 const l=new T.DirectionalLight(0xffffff,a[3]);l.position.set(...a);scene.add(l)
}
let meshes=[],focus='',angle=0,mode='explode',running=false
function home(){
 let d=Math.max(1,.86/camera.aspect)
 ctl.target.set(0,0,mode==='explode'?112:30)
 camera.position.set(280*d,-412*d,ctl.target.z+(mode==='explode'?220:375)*d)
 ctl.update()
}
new ResizeObserver(()=>{camera.aspect=panel.clientWidth/panel.clientHeight;camera.updateProjectionMatrix();renderer.setSize(panel.clientWidth,panel.clientHeight);home()}).observe(panel)
function choose(n){
 focus=n
 for(const m of meshes){
  m.material.emissive.set(m.name===n?0x465b29:0)
  m.visible=n?m.name===n:mode!=='inside'||!(m.name==='H02'||m.name.endsWith('U'))
  $(m.name).classList.toggle('sel',m.name===n)
 }
 $('info').textContent=n?$(n).textContent+'  •  '+Math.round(meshes.find(m=>m.name===n).userData.mm3)+' мм³':'10 компонентов  /  межосевое расстояние 72 мм'
 home()
 if(n){let m=meshes.find(m=>m.name===n);let box=new T.Box3().setFromObject(m);ctl.target.copy(box.getCenter(new T.Vector3()));camera.position.copy(ctl.target).addScaledVector(new T.Vector3(.5,-.88,.75),box.getSize(new T.Vector3()).length()*1.7*Math.max(1,1/camera.aspect));ctl.update()}
}
function spread(x){
 for(const m of meshes)m.position.z=m.userData.z*x
 $('pct').textContent=Math.round(x*100)+'%';$('range').value=x*100
}
function change(v){
 mode=v
 spread(v==='explode'?1:0)
 choose('')
 for(const id of ['explode','inside','assembled'])$(id).classList.toggle('sel',id===v)
}
async function main(){
 const arr=await new Response(new Blob([Uint8Array.from(atob(window.payload),x=>x.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 for(const a of arr){
  const geom=new STLLoader().parse(Uint8Array.from(atob(a.bytes),x=>x.charCodeAt(0)).buffer)
  const m=new T.Mesh(geom,new T.MeshStandardMaterial({color:a.color,metalness:.31,roughness:.43}))
  delete a.bytes;m.userData=a;m.name=a.id;meshes.push(m);scene.add(m)
  if(a.x){geom.translate(-a.x,0,0);m.position.x=a.x}
  const b=document.createElement('button');b.textContent=a.id+'  ·  '+a.label;b.id=a.id;b.onclick=()=>choose(focus===a.id?'':a.id);$('parts').append(b)
 }
 for(const v of ['explode','inside','assembled'])$(v).onclick=()=>change(v)
 $('range').oninput=e=>{if(focus||mode!=='explode'){mode='explode';choose('');for(const id of ['explode','inside','assembled'])$(id).classList.toggle('sel',id===mode)}spread(+e.target.value/100)}
 $('rotate').onclick=()=>{running=!running;$('rotate').textContent=running?'Пауза':'Вращать';if(running)change('inside')}
 $('reset').onclick=()=>{running=false;angle=0;$('rotate').textContent='Вращать';change('explode')}
 let start
 renderer.domElement.onpointerdown=e=>start=[e.clientX,e.clientY]
 renderer.domElement.onpointerup=e=>{
 if(!start||Math.hypot(start[0]-e.clientX,start[1]-e.clientY)>5)return
 const r=panel.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera)
 const n=ray.intersectObjects(meshes.filter(m=>m.visible))[0]?.object.name
 choose(n===focus?'':n||'')}
 change('explode')
 let last=0
 renderer.setAnimationLoop(time=>{
 if(running)angle+=Math.min(.05,(time-last)/1000)*.62
 last=time
 for(const m of meshes)if(m.userData.x)m.rotation.z=angle*(m.name==='G1'?1:-.5)
 renderer.render(scene,camera)})
}
main()
