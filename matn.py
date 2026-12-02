
from pathlib import Path
import re, subprocess, json, os, textwrap

path = Path("/mnt/data/SRT_plus_million_design.html")
html = path.read_text(encoding="utf-8")

# Add a workspace entry to the main navigation.
html = html.replace(
    '<a href="#profile">پروفایل</a>',
    '<a href="#profile">پروفایل</a><a href="#workspace">میزکار</a>'
)

workspace = r'''
<section class="section" id="workspace">
 <div class="heading">
  <span class="tag">SRT++ PERSONAL WORKSPACE</span>
  <h2>🧠 میزکار حرفه‌ای تو</h2>
  <p>یادداشت‌ها، برنامه روزانه، تایمر تمرکز و قطعه‌کدهای موردعلاقه‌ات؛ همه در یک‌جا و روی همین دستگاه.</p>
 </div>
 <div class="workspace-grid">
  <article class="workspace-card focus-card">
   <div class="workspace-card-head"><div><span class="workspace-icon">⏱️</span><h3>اتاق تمرکز</h3></div><span class="live-pill">FOCUS MODE</span></div>
   <p class="workspace-muted">یک بازه کوتاه انتخاب کن و با تمرکز روی یک کار پیش برو.</p>
   <div class="timer-display" id="focusDisplay" aria-live="polite">25:00</div>
   <div class="timer-presets">
    <button type="button" class="preset active" onclick="setFocusMinutes(25,this)">۲۵ دقیقه</button>
    <button type="button" class="preset" onclick="setFocusMinutes(15,this)">۱۵ دقیقه</button>
    <button type="button" class="preset" onclick="setFocusMinutes(5,this)">۵ دقیقه</button>
   </div>
   <div class="timer-actions">
    <button class="btn" type="button" id="focusStart" onclick="toggleFocusTimer()">شروع تمرکز</button>
    <button class="btn secondary" type="button" onclick="resetFocusTimer()">بازنشانی</button>
   </div>
   <p class="workspace-muted" id="focusStatus">آماده‌ای؟ یک هدف کوچک انتخاب کن.</p>
  </article>
  <article class="workspace-card task-card">
   <div class="workspace-card-head"><div><span class="workspace-icon">☑️</span><h3>برنامه کارها</h3></div><span class="live-pill">MY TASKS</span></div>
   <p class="workspace-muted">کارهای کوچک امروزت را بنویس و یکی‌یکی انجام بده.</p>
   <form class="task-form" onsubmit="addWorkspaceTask(event)">
    <input id="taskInput" maxlength="90" placeholder="مثلاً ساخت صفحه ورود..." aria-label="عنوان کار جدید">
    <button class="btn" type="submit">افزودن +</button>
   </form>
   <div class="task-progress"><div><span id="taskProgressText">۰ از ۰ انجام‌شده</span><b id="taskProgressPercent">۰٪</b></div><div class="task-track"><i id="taskProgressBar"></i></div></div>
   <div id="taskList" class="task-list"><p class="workspace-empty">هنوز کاری اضافه نکرده‌ای.</p></div>
  </article>
  <article class="workspace-card notes-card">
   <div class="workspace-card-head"><div><span class="workspace-icon">📝</span><h3>دفترچه یادداشت</h3></div><span class="live-pill">AUTO SAVE</span></div>
   <p class="workspace-muted">ایده‌ها، نکته‌های کلاس و چیزهایی که نباید فراموش کنی.</p>
   <textarea id="workspaceNotes" class="workspace-notes" maxlength="6000" placeholder="اینجا یادداشت کن..."></textarea>
   <div class="notes-footer"><span id="notesStatus">ذخیره خودکار در همین مرورگر</span><span id="notesCount">۰ / ۶۰۰۰</span></div>
  </article>
  <article class="workspace-card snippets-card">
   <div class="workspace-card-head"><div><span class="workspace-icon">⌨️</span><h3>کتابخانه قطعه‌کد</h3></div><span class="live-pill">SNIPPETS</span></div>
   <p class="workspace-muted">قطعه‌کدهای کاربردی‌ات را ذخیره کن و هر وقت لازم شد به ادیتور بفرست.</p>
   <input id="snippetTitle" maxlength="50" placeholder="نام قطعه‌کد">
   <textarea id="snippetCode" class="snippet-code" maxlength="5000" placeholder="کد خود را اینجا بنویس..." spellcheck="false"></textarea>
   <button class="btn" type="button" onclick="saveSnippet()">ذخیره قطعه‌کد</button>
   <div id="snippetList" class="snippet-list"></div>
  </article>
  <article class="workspace-card settings-card">
   <div class="workspace-card-head"><div><span class="workspace-icon">🎛️</span><h3>شخصی‌سازی محیط</h3></div><span class="live-pill">APPEARANCE</span></div>
   <p class="workspace-muted">رنگ تأکیدی و اندازه نوشته‌ها را مطابق سلیقه‌ات تنظیم کن.</p>
   <div class="setting-row"><div><b>رنگ محیط</b><small>رنگ اصلی دکمه‌ها و جزئیات</small></div>
    <div class="accent-options">
     <button type="button" class="accent-swatch violet" aria-label="بنفش" onclick="setAccent('violet')"></button>
     <button type="button" class="accent-swatch cyan" aria-label="فیروزه‌ای" onclick="setAccent('cyan')"></button>
     <button type="button" class="accent-swatch rose" aria-label="صورتی" onclick="setAccent('rose')"></button>
     <button type="button" class="accent-swatch amber" aria-label="طلایی" onclick="setAccent('amber')"></button>
    </div>
   </div>
   <div class="setting-row"><div><b>اندازه نوشته‌ها</b><small>برای خوانایی بهتر</small></div>
    <div class="text-size-options"><button type="button" onclick="setTextScale('normal')">A</button><button type="button" onclick="setTextScale('large')">A+</button></div>
   </div>
   <div class="setting-row"><div><b>حالت کاهش حرکت</b><small>انیمیشن‌های محیط را کمتر کن</small></div><label class="switch"><input id="reduceMotionToggle" type="checkbox" onchange="setReduceMotion(this.checked)"><span></span></label></div>
   <button class="btn secondary" type="button" onclick="resetAppearance()">بازگردانی ظاهر پیش‌فرض</button>
  </article>
  <article class="workspace-card export-card">
   <div class="workspace-card-head"><div><span class="workspace-icon">📦</span><h3>پشتیبان‌گیری</h3></div><span class="live-pill">YOUR DATA</span></div>
   <p class="workspace-muted">اطلاعات محلی‌ات را به فایل JSON خروجی بگیر تا بتوانی نگه‌شان داری.</p>
   <div class="backup-stats"><div><b id="backupTasks">۰</b><small>کار</small></div><div><b id="backupSnippets">۰</b><small>قطعه‌کد</small></div><div><b id="backupNotes">۰</b><small>کاراکتر یادداشت</small></div></div>
   <button class="btn" type="button" onclick="exportData()">دانلود پشتیبان کامل ⤓</button>
   <p class="workspace-muted tiny-note">اطلاعات این نسخه فقط در حافظه مرورگر همین دستگاه ذخیره می‌شود؛ همگام‌سازی ابری فعال نیست.</p>
  </article>
 </div>
</section>
'''

html = html.replace('<section class="section" id="teacher">', workspace + '\n<section class="section" id="teacher">', 1)

css = r'''
/* ===== Expanded personal workspace ===== */
.workspace-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:stretch}
.workspace-card{min-width:0;padding:23px;border:1px solid #ffffff15;border-radius:20px;background:linear-gradient(145deg,#151e33f5,#0e1627f5);box-shadow:0 15px 40px #0002;position:relative;overflow:hidden}
.workspace-card:before{content:"";position:absolute;inset:0 0 auto;height:1px;background:linear-gradient(90deg,transparent,var(--accent,#a58aff),transparent);opacity:.65}
.workspace-card-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px}
.workspace-card-head>div{display:flex;align-items:center;gap:10px}
.workspace-card h3{margin:0;font-size:17px}
.workspace-icon{width:39px;height:39px;display:grid;place-items:center;border-radius:12px;background:#a58aff1b;font-size:19px}
.live-pill{font:800 8px ui-monospace,monospace;letter-spacing:1px;color:#8ce4d0;background:#58e2bd12;border:1px solid #58e2bd26;border-radius:20px;padding:6px 9px}
.workspace-muted{font-size:11px;line-height:1.9;color:#91a0ba;margin:8px 0 15px}
.timer-display{font:700 clamp(46px,7vw,68px) ui-monospace,monospace;letter-spacing:2px;text-align:center;padding:15px 0 10px;color:#d9ceff;text-shadow:0 0 32px #9b7bff55;direction:ltr}
.timer-presets,.timer-actions{display:flex;justify-content:center;flex-wrap:wrap;gap:8px}
.preset,.text-size-options button{padding:8px 13px;border-radius:10px;border:1px solid #ffffff18;background:#ffffff08;color:#b9c5dc;font-size:10px}
.preset.active,.preset:hover{background:#9b7bff24;border-color:#a58aff;color:white}
.timer-actions{margin-top:13px}
.timer-actions .btn{min-width:125px}
#focusStatus{text-align:center;margin:13px 0 0}
.task-form{display:flex;gap:8px}
.task-form input{min-width:0;flex:1}
.task-form .btn{white-space:nowrap;padding:10px 15px}
.task-progress{margin:16px 0 10px}
.task-progress>div:first-child{display:flex;justify-content:space-between;font-size:10px;color:#9eabc3;margin-bottom:8px}
.task-progress b{color:#bfaaff}
.task-track{height:6px;border-radius:9px;background:#ffffff12;overflow:hidden}
.task-track i{display:block;width:0;height:100%;background:linear-gradient(90deg,#9b7bff,#58e2bd);border-radius:9px;transition:width .25s}
.task-list{display:grid;gap:7px;max-height:220px;overflow:auto}
.task-item{display:flex;align-items:center;gap:9px;padding:10px 11px;background:#ffffff07;border:1px solid #ffffff0e;border-radius:11px}
.task-item input{width:16px;height:16px;accent-color:#9b7bff}
.task-item span{flex:1;font-size:11px;overflow-wrap:anywhere}
.task-item.done span{text-decoration:line-through;color:#75839c}
.task-delete{border:0;background:transparent;color:#9a789e;font-size:17px;padding:2px 6px}
.workspace-empty{font-size:11px;color:#71809a;text-align:center;padding:14px}
.workspace-notes,.snippet-code{width:100%;min-height:180px;resize:vertical;line-height:1.9}
.notes-footer{display:flex;justify-content:space-between;gap:10px;color:#8291aa;font-size:9px;margin-top:8px}
#notesStatus.saved{color:#69d9b8}
.snippets-card>input{width:100%;margin-bottom:9px}
.snippet-code{direction:ltr;text-align:left;font:12px/1.7 ui-monospace,monospace;min-height:120px}
.snippets-card>.btn{margin-top:8px}
.snippet-list{display:grid;gap:7px;margin-top:13px;max-height:190px;overflow:auto}
.snippet-row{display:flex;align-items:center;gap:8px;padding:9px;background:#ffffff07;border:1px solid #ffffff12;border-radius:10px}
.snippet-row strong{font-size:10px;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.snippet-row button{font-size:9px;padding:6px 8px;border-radius:8px;border:1px solid #ffffff18;background:#ffffff0b;color:#d6dced}
.setting-row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid #ffffff10}
.setting-row>div:first-child{display:grid;gap:4px}
.setting-row b{font-size:11px}
.setting-row small{font-size:9px;color:#8492ac}
.accent-options,.text-size-options{display:flex;gap:7px}
.accent-swatch{width:23px;height:23px;border-radius:50%;border:2px solid #ffffff50;box-shadow:0 0 0 2px transparent}
.accent-swatch.violet{background:#9b7bff}.accent-swatch.cyan{background:#43cfe0}.accent-swatch.rose{background:#fa72b9}.accent-swatch.amber{background:#e8b65f}
.accent-swatch.selected{box-shadow:0 0 0 2px #fff}
.switch{position:relative;width:40px;height:22px;display:inline-block}
.switch input{opacity:0;width:0;height:0}
.switch span{position:absolute;inset:0;background:#ffffff20;border-radius:20px;cursor:pointer;transition:.2s}
.switch span:before{content:"";position:absolute;width:16px;height:16px;right:3px;top:3px;background:#fff;border-radius:50%;transition:.2s}
.switch input:checked+span{background:#8c70e8}
.switch input:checked+span:before{transform:translateX(-18px)}
.settings-card>.btn{margin-top:15px}
.backup-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:17px 0}
.backup-stats>div{padding:13px 7px;text-align:center;background:#ffffff07;border:1px solid #ffffff10;border-radius:12px;display:grid;gap:4px}
.backup-stats b{font-size:20px;color:#c5b3ff}
.backup-stats small{font-size:9px;color:#8998b2}
.export-card>.btn{width:100%}
.tiny-note{font-size:9px;margin-top:12px}
body.large-text{font-size:17px}
body.large-text p,body.large-text a,body.large-text button,body.large-text input,body.large-text textarea,body.large-text label{font-size:1.08em}
:root[data-accent="cyan"]{--purple:#43cfe0;--pink:#53d9c8;--accent:#43cfe0}
:root[data-accent="rose"]{--purple:#fa72b9;--pink:#ff9b9b;--accent:#fa72b9}
:root[data-accent="amber"]{--purple:#e8b65f;--pink:#f5d17b;--accent:#e8b65f}
:root[data-accent="violet"]{--purple:#9b7bff;--pink:#ff68c5;--accent:#9b7bff}
:root[data-accent="cyan"] .btn:not(.secondary){background:linear-gradient(110deg,#26b9d1,#4bd7bb)}
:root[data-accent="rose"] .btn:not(.secondary){background:linear-gradient(110deg,#e95ca9,#fa927f)}
:root[data-accent="amber"] .btn:not(.secondary){background:linear-gradient(110deg,#c28a36,#e7bd68);color:#17111a}
@media(max-width:850px){.workspace-grid{grid-template-columns:1fr}}
@media(max-width:520px){.workspace-card{padding:17px}.workspace-card-head{align-items:flex-start}.live-pill{font-size:7px}.task-form{flex-direction:column}.task-form .btn{width:100%}.timer-actions .btn{flex:1}}
'''
html = html.replace('</style>', css + '\n</style>', 1)

js = r'''
// ===== SRT++ Workspace: tasks, notes, snippets, focus timer and appearance =====
let focusRemaining=25*60,focusInterval=null,focusRunning=false;
function setFocusMinutes(minutes,button){
 if(focusRunning)toggleFocusTimer();
 focusRemaining=minutes*60;
 document.querySelectorAll(".preset").forEach(el=>el.classList.toggle("active",el===button));
 updateFocusDisplay();
 document.getElementById("focusStatus").textContent="زمان تمرکز تنظیم شد؛ هر وقت آماده‌ای شروع کن.";
}
function updateFocusDisplay(){
 const m=Math.floor(focusRemaining/60),s=focusRemaining%60;
 document.getElementById("focusDisplay").textContent=String(m).padStart(2,"0")+":"+String(s).padStart(2,"0");
}
function toggleFocusTimer(){
 const button=document.getElementById("focusStart");
 if(focusRunning){
  clearInterval(focusInterval);focusInterval=null;focusRunning=false;
  button.textContent="ادامه تمرکز";document.getElementById("focusStatus").textContent="تایمر مکث کرده است.";
  return;
 }
 if(focusRemaining<=0)focusRemaining=25*60;
 focusRunning=true;button.textContent="توقف موقت";
 document.getElementById("focusStatus").textContent="روی یک کار تمرکز کن؛ می‌توانی هر زمان مکث کنی.";
 focusInterval=setInterval(()=>{
  focusRemaining--;updateFocusDisplay();
  if(focusRemaining<=0){
   clearInterval(focusInterval);focusInterval=null;focusRunning=false;
   button.textContent="شروع دوباره";
   document.getElementById("focusStatus").textContent="بازه تمرکز تمام شد؛ استراحت کوتاهی داشته باش. 🌿";
   toast("آفرین! بازه تمرکزت به پایان رسید.");
  }
 },1000);
}
function resetFocusTimer(){
 if(focusInterval)clearInterval(focusInterval);
 focusInterval=null;focusRunning=false;focusRemaining=25*60;
 document.getElementById("focusStart").textContent="شروع تمرکز";
 document.getElementById("focusStatus").textContent="تایمر به ۲۵ دقیقه بازنشانی شد.";
 document.querySelectorAll(".preset").forEach((el,i)=>el.classList.toggle("active",i===0));
 updateFocusDisplay();
}
function getWorkspaceTasks(){try{return JSON.parse(localStorage.getItem("srtWorkspaceTasks")||"[]")}catch{return []}}
function saveWorkspaceTasks(tasks){safeLocalStorageSet("srtWorkspaceTasks",JSON.stringify(tasks));renderWorkspaceTasks()}
function addWorkspaceTask(event){
 event.preventDefault();
 const input=document.getElementById("taskInput"),title=input.value.trim();
 if(!title)return;
 const tasks=getWorkspaceTasks();tasks.unshift({id:Date.now(),title,done:false});
 saveWorkspaceTasks(tasks);input.value="";input.focus();
}
function toggleWorkspaceTask(id){
 const tasks=getWorkspaceTasks().map(task=>task.id===id?{...task,done:!task.done}:task);
 saveWorkspaceTasks(tasks);
}
function deleteWorkspaceTask(id){saveWorkspaceTasks(getWorkspaceTasks().filter(task=>task.id!==id))}
function renderWorkspaceTasks(){
 const tasks=getWorkspaceTasks(),done=tasks.filter(t=>t.done).length,total=tasks.length;
 document.getElementById("taskList").innerHTML=tasks.length?tasks.map(task=>
  `<div class="task-item ${task.done?"done":""}"><input type="checkbox" ${task.done?"checked":""} aria-label="تغییر وضعیت کار" onchange="toggleWorkspaceTask(${Number(task.id)})"><span>${escapeHTML(task.title)}</span><button class="task-delete" type="button" aria-label="حذف کار" onclick="deleteWorkspaceTask(${Number(task.id)})">×</button></div>`
 ).join(""):'<p class="workspace-empty">هنوز کاری اضافه نکرده‌ای. اولین کار را ثبت کن!</p>';
 const pct=total?Math.round(done/total*100):0;
 document.getElementById("taskProgressText").textContent=`${done} از ${total} انجام‌شده`;
 document.getElementById("taskProgressPercent").textContent=pct+"٪";
 document.getElementById("taskProgressBar").style.width=pct+"%";
 document.getElementById("backupTasks").textContent=total;
}
function initWorkspaceNotes(){
 const notes=document.getElementById("workspaceNotes");
 notes.value=localStorage.getItem("srtWorkspaceNotes")||"";
 updateNotesCount();
 notes.addEventListener("input",()=>{
  const ok=safeLocalStorageSet("srtWorkspaceNotes",notes.value);
  document.getElementById("notesStatus").textContent=ok?"ذخیره شد ✓":"ذخیره نشد";
  document.getElementById("notesStatus").classList.toggle("saved",ok);
  updateNotesCount();
 });
}
function updateNotesCount(){
 const value=document.getElementById("workspaceNotes").value;
 document.getElementById("notesCount").textContent=value.length.toLocaleString("fa-IR")+" / ۶۰۰۰";
 document.getElementById("backupNotes").textContent=value.length.toLocaleString("fa-IR");
}
function getSnippets(){try{return JSON.parse(localStorage.getItem("srtSnippets")||"[]")}catch{return []}}
function saveSnippet(){
 const title=document.getElementById("snippetTitle").value.trim();
 const code=document.getElementById("snippetCode").value;
 if(!title||!code.trim()){toast("برای ذخیره، نام و کد را وارد کن.");return}
 const snippets=getSnippets();snippets.unshift({id:Date.now(),title,code});
 if(!safeLocalStorageSet("srtSnippets",JSON.stringify(snippets.slice(0,40))))return;
 document.getElementById("snippetTitle").value="";document.getElementById("snippetCode").value="";
 renderSnippets();toast("قطعه‌کد ذخیره شد.");
}
function loadSnippet(id){
 const snippet=getSnippets().find(item=>item.id===id);if(!snippet)return;
 document.getElementById("codeEditor").value=snippet.code;
 document.getElementById("editor").scrollIntoView({behavior:"smooth"});
 runCode();toast("قطعه‌کد به محیط کدنویسی منتقل شد.");
}
function deleteSnippet(id){
 safeLocalStorageSet("srtSnippets",JSON.stringify(getSnippets().filter(item=>item.id!==id)));
 renderSnippets();
}
function renderSnippets(){
 const snippets=getSnippets();
 document.getElementById("snippetList").innerHTML=snippets.length?snippets.map(item=>
  `<div class="snippet-row"><strong title="${escapeHTML(item.title)}">${escapeHTML(item.title)}</strong><button type="button" onclick="loadSnippet(${Number(item.id)})">بازکردن</button><button type="button" onclick="deleteSnippet(${Number(item.id)})">حذف</button></div>`
 ).join(""):'<p class="workspace-empty">هنوز قطعه‌کدی ذخیره نشده است.</p>';
 document.getElementById("backupSnippets").textContent=snippets.length;
}
function setAccent(name){
 if(!["violet","cyan","rose","amber"].includes(name))return;
 document.documentElement.dataset.accent=name;safeLocalStorageSet("srtAccent",name);
 document.querySelectorAll(".accent-swatch").forEach(el=>el.classList.toggle("selected",el.classList.contains(name)));
}
function setTextScale(size){
 document.body.classList.toggle("large-text",size==="large");
 safeLocalStorageSet("srtTextScale",size);
}
function setReduceMotion(enabled){
 document.documentElement.classList.toggle("reduce-motion",enabled);
 safeLocalStorageSet("srtReduceMotion",String(enabled));
}
function resetAppearance(){
 ["srtAccent","srtTextScale","srtReduceMotion"].forEach(key=>localStorage.removeItem(key));
 document.documentElement.dataset.accent="violet";document.body.classList.remove("large-text","reduce-motion");
 document.getElementById("reduceMotionToggle").checked=false;
 setAccent("violet");setTextScale("normal");toast("ظاهر به حالت پیش‌فرض برگشت.");
}
function initWorkspace(){
 renderWorkspaceTasks();renderSnippets();initWorkspaceNotes();updateFocusDisplay();
 const accent=localStorage.getItem("srtAccent")||"violet";setAccent(accent);
 setTextScale(localStorage.getItem("srtTextScale")||"normal");
 const reduce=localStorage.getItem("srtReduceMotion")==="true";
 document.getElementById("reduceMotionToggle").checked=reduce;setReduceMotion(reduce);
}
'''
html = html.replace('// Command Center: quick navigation with Ctrl/Cmd + K.', js + '\n// Command Center: quick navigation with Ctrl/Cmd + K.', 1)

# Expand the existing full-data export to include the new workspace features.
html = html.replace(
    'xp:getXP(),done:getDone(),projects:getSavedProjects(),',
    'xp:getXP(),done:getDone(),projects:getSavedProjects(),tasks:getWorkspaceTasks(),notes:localStorage.getItem("srtWorkspaceNotes")||"",snippets:getSnippets(),appearance:{accent:localStorage.getItem("srtAccent")||"violet",textScale:localStorage.getItem("srtTextScale")||"normal",reduceMotion:localStorage.getItem("srtReduceMotion")==="true"},'
)

# Include workspace navigation in the command palette.
html = html.replace(
    '<button class="command-item" data-search="پروفایل حساب کاربری" onclick="runCommand(\'#profile\')"><span>👤</span><span><strong>پروفایل من</strong><small>مشاهده دستاوردها و اطلاعات</small></span><kbd>7</kbd></button>',
    '<button class="command-item" data-search="پروفایل حساب کاربری" onclick="runCommand(\'#profile\')"><span>👤</span><span><strong>پروفایل من</strong><small>مشاهده دستاوردها و اطلاعات</small></span><kbd>7</kbd></button>\n      <button class="command-item" data-search="میزکار تمرکز تایمر یادداشت کارها قطعه کد" onclick="runCommand(\'#workspace\')"><span>🧠</span><span><strong>میزکار حرفه‌ای</strong><small>تایمر، کارها، یادداشت‌ها و قطعه‌کدها</small></span><kbd>8</kbd></button>'
)

# Ensure workspace initialization runs after all existing app setup.
html = html.replace('renderLanguages();renderProjects();loadLesson(0);updateXPUI();runCode();renderProfile();',
                    'renderLanguages();renderProjects();loadLesson(0);updateXPUI();runCode();renderProfile();initWorkspace();')

# Add reduced motion CSS class for the user-controlled setting.
html = html.replace('</style>', '.reduce-motion *, .reduce-motion *:before, .reduce-motion *:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}\n</style>', 1)

out = Path("/mnt/data/SRT_plus_ultimate_studio.html")
out.write_text(html, encoding="utf-8")

# Extract and syntax-check the final inline JS.
scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
js_path = Path("/mnt/data/_srt_check.js")
js_path.write_text("\n".join(scripts), encoding="utf-8")
result = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
js_path.unlink(missing_ok=True)
print("فایل نهایی:", out.name)
print("حجم:", f"{out.stat().st_size:,}", "bytes")
print("بررسی JavaScript:", "موفق ✓" if result.returncode == 0 else result.stderr)
