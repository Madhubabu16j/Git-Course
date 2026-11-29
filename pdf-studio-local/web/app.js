"use strict";
// PDF Studio front-end. Talks to the local Python engine over 127.0.0.1.
// No external network use.

const state = { page: 0, pages: 0, zoom: 1.3, tool: "select", name: "" };
const $ = (id) => document.getElementById(id);
const img = $("pageImg"), textLayer = $("textLayer"), shell = $("pageShell");

function toast(m){const t=$("toast");t.textContent=m;t.classList.add("show");
  clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("show"),2600);}
function setStatus(m){$("status").textContent=m;}

async function api(path, opts){const r=await fetch(path,opts);
  if(!r.ok){let e="error";try{e=(await r.json()).error||e;}catch(_){}throw new Error(e);}return r;}

async function openFile(file){
  const buf=await file.arrayBuffer();
  const r=await api("/api/open",{method:"POST",headers:{"X-Filename":file.name},body:buf});
  const info=await r.json();
  state.pages=info.pages;state.page=0;state.name=file.name;
  $("fileBadge").textContent=file.name;
  $("empty").hidden=true;shell.hidden=false;
  setStatus("Opened "+file.name+" — private, nothing uploaded.");
  await render();
}

async function render(){
  if(state.pages===0)return;
  img.src="/api/render?page="+state.page+"&zoom="+state.zoom+"&t="+Date.now();
  await img.decode().catch(()=>{});
  shell.style.width=img.naturalWidth+"px";shell.style.height=img.naturalHeight+"px";
  await buildTextLayer();
  $("pageLabel").textContent="Page "+(state.page+1)+" / "+state.pages;
  $("zoomLabel").textContent=Math.round(state.zoom/1.3*100)+"%";
}

async function buildTextLayer(){
  textLayer.innerHTML="";
  const r=await api("/api/spans?page="+state.page);
  const {spans}=await r.json();
  for(const s of spans){
    const d=document.createElement("div");
    d.className="tl-item";d.textContent=s.text;
    const [x0,y0,x1,y1]=s.bbox;
    d.style.left=(x0*state.zoom)+"px";
    d.style.top=(y0*state.zoom)+"px";
    d.style.height=((y1-y0)*state.zoom)+"px";
    d.style.fontSize=(s.size*state.zoom*0.92)+"px";
    d.dataset.id=s.id;d.dataset.orig=s.text;
    d.addEventListener("click",(e)=>{if(state.tool==="edit"){e.stopPropagation();startEdit(d);}});
    textLayer.appendChild(d);
  }
}

function startEdit(d){
  d.classList.add("editing");d.contentEditable="true";d.focus();
  const r=document.createRange();r.selectNodeContents(d);
  const sel=getSelection();sel.removeAllRanges();sel.addRange(r);
  setStatus("Editing — type, Backspace to delete, Enter to apply, Esc to cancel.");
  const finish=async(commit)=>{
    d.removeEventListener("blur",onBlur);
    d.contentEditable="false";d.classList.remove("editing");
    const val=d.textContent;
    if(commit && val!==d.dataset.orig){
      try{
        await api("/api/edit",{method:"POST",headers:{"Content-Type":"application/json"},
          body:JSON.stringify({page:state.page,id:Number(d.dataset.id),text:val})});
        await render();toast("Text updated (kept original font & colour).");
      }catch(err){toast("Edit failed: "+err.message);await render();}
    } else { d.textContent=d.dataset.orig; }
    setStatus("Local & private — nothing is uploaded.");
  };
  const onBlur=()=>finish(true);
  d.addEventListener("blur",onBlur);
  d.addEventListener("keydown",(e)=>{
    if(e.key==="Enter"){e.preventDefault();d.blur();}
    if(e.key==="Escape"){e.preventDefault();finish(false);}
  });
}

// ----- stage interactions for add-text / white-out / image -----
function imgPoint(ev){
  const rect=img.getBoundingClientRect();
  return {x:(ev.clientX-rect.left)/state.zoom, y:(ev.clientY-rect.top)/state.zoom};
}
img.addEventListener("click",async(ev)=>{
  if(state.tool==="text"){
    const txt=prompt("Text to add:");if(!txt)return;
    const p=imgPoint(ev);
    await api("/api/addtext",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({page:state.page,x:p.x,y:p.y+ (10), text:txt,size:12})});
    await render();toast("Text added.");
  } else if(state.tool==="image"){
    window._imgPt=imgPoint(ev);$("imgInput").click();
  }
});
// white-out rubber-band
let dragStart=null;const rubber=$("rubber");
img.addEventListener("mousedown",(ev)=>{if(state.tool!=="white")return;dragStart=imgPoint(ev);
  const rect=img.getBoundingClientRect();rubber._ox=rect.left;rubber._oy=rect.top;rubber.hidden=false;});
window.addEventListener("mousemove",(ev)=>{if(!dragStart)return;
  const x=(ev.clientX-rubber._ox),y=(ev.clientY-rubber._oy),sx=dragStart.x*state.zoom,sy=dragStart.y*state.zoom;
  rubber.style.left=Math.min(x,sx)+"px";rubber.style.top=Math.min(y,sy)+"px";
  rubber.style.width=Math.abs(x-sx)+"px";rubber.style.height=Math.abs(y-sy)+"px";});
window.addEventListener("mouseup",async(ev)=>{if(!dragStart)return;
  const end=imgPoint(ev);const s=dragStart;dragStart=null;rubber.hidden=true;
  if(Math.abs(end.x-s.x)>2&&Math.abs(end.y-s.y)>2){
    await api("/api/whiteout",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({page:state.page,x0:s.x,y0:s.y,x1:end.x,y1:end.y})});
    await render();toast("Covered with white.");}});

$("imgInput").addEventListener("change",async(e)=>{const f=e.target.files[0];if(!f||!window._imgPt)return;
  const buf=await f.arrayBuffer();const p=window._imgPt;
  await api("/api/image?page="+state.page+"&x="+p.x+"&y="+p.y+"&w=130",{method:"POST",body:buf});
  await render();toast("Image inserted.");e.target.value="";});

// ----- tools / toolbar -----
function setTool(t){state.tool=t;document.body.className="tool-"+t;
  document.querySelectorAll(".tool[data-tool]").forEach(b=>b.classList.toggle("active",b.dataset.tool===t));
  const tips={select:"Select — look around.",edit:"Edit text — click a line to type over it.",
    text:"Add text — click where the text should go.",white:"White-out — drag a box to cover something.",
    image:"Add image — click where to place it, then choose the picture."};
  $("hint").textContent=tips[t]||"";}
document.querySelectorAll(".tool[data-tool]").forEach(b=>b.addEventListener("click",()=>setTool(b.dataset.tool)));

$("openBtn").addEventListener("click",()=>$("fileInput").click());
$("openBtn2").addEventListener("click",()=>$("fileInput").click());
$("fileInput").addEventListener("change",(e)=>{const f=e.target.files[0];if(f)openFile(f);});
$("saveBtn").addEventListener("click",()=>{if(state.pages===0){toast("Open a PDF first.");return;}
  window.location="/api/save";toast("Saving a copy to your Downloads…");});
$("zoomIn").addEventListener("click",()=>{state.zoom=Math.min(3.5,state.zoom*1.2);render();});
$("zoomOut").addEventListener("click",()=>{state.zoom=Math.max(.5,state.zoom/1.2);render();});
$("prev").addEventListener("click",()=>{if(state.page>0){state.page--;render();}});
$("next").addEventListener("click",()=>{if(state.page<state.pages-1){state.page++;render();}});
async function act(path,extra){if(state.pages===0)return;
  const r=await api(path,{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify(Object.assign({page:state.page},extra||{}))});
  const info=await r.json();if(info.pages){state.pages=info.pages;if(state.page>=state.pages)state.page=state.pages-1;}
  await render();}
$("rotateBtn").addEventListener("click",()=>act("/api/rotate").then(()=>toast("Rotated 90°")));
$("deleteBtn").addEventListener("click",()=>{if(confirm("Delete this page?"))act("/api/delete").then(()=>toast("Page deleted."));});
$("undoBtn").addEventListener("click",()=>act("/api/undo").then(()=>toast("Undid last change.")));
document.addEventListener("keydown",(e)=>{if(e.target.isContentEditable)return;
  const m={v:"select",e:"edit",t:"text",w:"white",i:"image"}[e.key.toLowerCase()];if(m)setTool(m);});
setTool("select");
