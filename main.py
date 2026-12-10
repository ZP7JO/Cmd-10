from pathlib import Path
import re, subprocess, textwrap, json, os

src = Path("/mnt/data/Pasted text(20261210-200933).txt")
html = src.read_text(encoding="utf-8")

# Add a toolkit link and a theme toggle to the navigation.
html = html.replace(
    '<a href="#editor">محیط کدنویسی</a><a href="#profile">پروفایل</a>',
    '<a href="#editor">محیط کدنویسی</a><a href="#workspace">کارگاه شخصی</a><a href="#profile">پروفایل</a>'
)
html = html.replace(
    '<button class="menu" onclick="toggleMenu()">☰</button>',
    '<div style="display:flex;gap:8px;align-items:center"><button class="btn secondary small" id="themeToggle" type="button" onclick="toggleTheme()" aria-label="تغییر پوسته">☀️ پوسته</button><button class="menu" onclick="toggleMenu()" aria-label="باز کردن منو">☰</button></div>'
)

# Improve editor controls while preserving the original run button and preview.
html = html.replace(
    '<button class="btn" onclick="runCode()">▶ اجرای کد</button>\n <h3>پیش‌نمایش</h3>',
    '<div class="tool-actions"><button class="btn" onclick="runCode()">▶ اجرای کد</button><button class="btn secondary" onclick="saveEditorCode()">ذخیره کد</button><button class="btn secondary" onclick="downloadEditorCode()">دانلود HTML</button><button class="btn secondary" onclick="formatEditorCode()">مرتب‌سازی ساده</button><button class="btn danger" onclick="clearEditorCode()">پاک‌کردن</button></div>\n <p class="muted" id="editorStatus" aria-live="polite">کدهای این ویرایشگر روی همین مرورگر ذخیره می‌شوند.</p>\n <h3>پیش‌نمایش</h3>'
)

workspace = r'''
<section class="section" id="workspace">
 <div class="heading"><span class="tag">PERSONAL WORKSPACE</span><h2>🧰 کارگاه شخصی توسعه‌دهنده</h2><p>یادداشت‌ها، تمرکز و قطعه‌کدها را در یک فضای مرتب مدیریت کن.</p></div>
 <div class="workspace-grid">
  <div class="panel">
   <div class="workspace-head"><h3>⏱️ تایمر تمرکز</h3><span class="pill">Focus</span></div>
   <div class="timer-display" id="focusDisplay" aria-live="polite">25:00</div>
   <div class="timer-presets">
    <button class="btn secondary small" onclick="setFocusTime(5)">۵ دقیقه</button>
    <button class="btn secondary small" onclick="setFocusTime(15)">۱۵ دقیقه</button>
    <button class="btn secondary small" onclick="setFocusTime(25)">۲۵ دقیقه</button>
   </div>
   <div class="tool-actions">
    <button class="btn" id="focusStart" onclick="toggleFocusTimer()">شروع</button>
    <button class="btn secondary" onclick="resetFocusTimer()">بازنشانی</button>
   </div>
   <p class="muted" id="focusStatus">یک بازه انتخاب کن و با تمرکز کار کن.</p>
  </div>
  <div class="panel">
   <div class="workspace-head"><h3>📝 دفترچه یادداشت</h3><span class="pill">Auto-save</span></div>
   <textarea id="workspaceNotes" placeholder="ایده‌ها، نکته‌های آموزشی و کارهای بعدی را اینجا بنویس..." maxlength="12000"></textarea>
   <div class="tool-actions"><button class="btn secondary" onclick="downloadNotes()">دانلود یادداشت‌ها</button><span class="muted" id="notesStatus" aria-live="polite">ذخیره خودکار فعال است.</span></div>
  </div>
  <div class="panel">
   <div class="workspace-head"><h3>🧩 کتابخانه قطعه‌کد</h3><span class="pill">Snippets</span></div>
   <p class="muted">با انتخاب هر مورد، نمونه در ویرایشگر قرار می‌گیرد.</p>
   <div class="snippet-list">
    <button class="snippet" onclick="loadSnippet('html')"><b>ساختار HTML</b><code>&lt;!doctype html&gt;</code></button>
    <button class="snippet" onclick="loadSnippet('css')"><b>کارت CSS</b><code>.card { padding: 1rem; }</code></button>
    <button class="snippet" onclick="loadSnippet('js')"><b>تابع JavaScript</b><code>function greet() { ... }</code></button>
    <button class="snippet" onclick="loadSnippet('py')"><b>تابع Python</b><code>def greet(name):</code></button>
   </div>
  </div>
  <div class="panel">
   <div class="workspace-head"><h3>🎨 تنظیمات نمایش</h3><span class="pill">Personalize</span></div>
   <p class="muted">رنگ تأکیدی را انتخاب کن. انتخابت در همین مرورگر می‌ماند.</p>
   <div class="accent-options">
    <button aria-label="بنفش" title="بنفش" style="background:#9b5cff" onclick="setAccent('#9b5cff','#e85bcb')"></button>
    <button aria-label="آبی" title="آبی" style="background:#3988ff" onclick="setAccent('#3988ff','#36c6d9')"></button>
    <button aria-label="سبز" title="سبز" style="background:#28b987" onclick="setAccent('#28b987','#9bd65a')"></button>
    <button aria-label="نارنجی" title="نارنجی" style="background:#f08b3e" onclick="setAccent('#f08b3e','#e85b8b')"></button>
   </div>
   <label class="setting-line"><input type="checkbox" id="reducedMotion" onchange="setReducedMotion(this.checked)"> کاهش حرکت‌های نمایشی</label>
   <button class="btn secondary small" onclick="resetAppearance()">بازنشانی ظاهر</button>
  </div>
 </div>
</section>
'''

html = html.replace('<section class="section" id="projects">', workspace + '\n<section class="section" id="projects">')

# Replace invented project-volume figures with transparent local catalog information.
old_stats = ''' <div class="grid">
 <div class="stat"><strong>2011</strong><small>پروژه آسان</small></div>
 <div class="stat"><strong>3261</strong><small>پروژه معمولی</small></div>
 <div class="stat"><strong>1982</strong><small>پروژه حرفه‌ای</small></div>
 </div>'''
new_stats = ''' <div class="panel catalog-note"><strong id="catalogTotal">۱۸</strong><span>نمونه پروژه در کتابخانه فعلی</span><small>این عدد از فهرست واقعی همین صفحه محاسبه می‌شود.</small></div>'''
html = html.replace(old_stats, new_stats)

# Add a search field for lessons and make the list filterable.
html = html.replace(
    '<div class="panel"><h3>فهرست درس‌ها</h3><div class="lesson-list" id="lessonList"></div></div>',
    '<div class="panel"><h3>فهرست درس‌ها</h3><input id="lessonSearch" placeholder="جست‌وجوی درس..." oninput="renderLessonList()" aria-label="جست‌وجوی درس"><div class="lesson-list" id="lessonList"></div></div>'
)

# Add accessibility, responsive styling and a more polished visual layer.
extra_css = r'''
/* SRT++ Studio upgrade */
:root{--accent:var(--purple);--accent2:var(--pink)}
::selection{background:#9b5cff66;color:#fff}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.nav{box-shadow:0 8px 30px #0002}
.logo{letter-spacing:-1px;text-shadow:0 0 24px #9b5cff55}
.hero{position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;width:330px;height:330px;border:1px solid #9b5cff22;border-radius:50%;left:-110px;bottom:-210px;box-shadow:0 0 0 35px #9b5cff08,0 0 0 75px #9b5cff05;pointer-events:none}
.hero-art{background:linear-gradient(145deg,#9b5cff18,#e85bcb12);border:1px solid #ffffff12;border-radius:36px;padding:24px;max-width:350px;justify-self:center}
.section{scroll-margin-top:85px}
.card,.panel,.stat,.profile-panel{box-shadow:0 14px 40px #0002}
.card:hover,.profile-project:hover{box-shadow:0 18px 40px #0003}
.btn{box-shadow:0 8px 22px #9b5cff22}
.btn:focus-visible,.answer:focus-visible,.lesson-item:focus-visible{outline-offset:3px}
.tool-actions{display:flex;gap:9px;flex-wrap:wrap;margin:12px 0}
.workspace-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.workspace-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
.workspace-head h3{margin:0 0 12px}
.timer-display{font-size:clamp(42px,7vw,64px);font-weight:900;letter-spacing:2px;text-align:center;color:var(--accent);direction:ltr;font-variant-numeric:tabular-nums;padding:12px}
.timer-presets{display:flex;justify-content:center;gap:7px;flex-wrap:wrap}
.snippet-list{display:grid;gap:8px}
.snippet{display:flex;align-items:center;justify-content:space-between;gap:10px;text-align:right;background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:12px;color:var(--text)}
.snippet:hover{border-color:var(--accent)}
.snippet code{direction:ltr;color:#a9e8c9;font-size:11px}
.accent-options{display:flex;gap:12px;margin:16px 0}
.accent-options button{width:34px;height:34px;border:3px solid #fff5;border-radius:50%;cursor:pointer}
.setting-line{display:flex;align-items:center;gap:9px;color:var(--muted);font-size:13px;margin:12px 0}
.setting-line input{width:auto;margin:0}
.catalog-note{display:flex;align-items:center;justify-content:center;gap:12px;flex-wrap:wrap;text-align:center;margin-bottom:15px}
.catalog-note strong{font-size:28px;color:var(--accent)}
.catalog-note small{width:100%;color:var(--muted)}
body[data-theme="light"]{--bg:#f4f1fa;--panel:#fff;--panel2:#eee8f7;--text:#21172d;--muted:#6f657b;--border:#ddd3e9;color:var(--text)}
body[data-theme="light"] .nav{background:#ffffffed}
body[data-theme="light"] input,body[data-theme="light"] textarea,body[data-theme="light"] select{background:#fff;color:#21172d}
body[data-theme="light"] pre{background:#21172d;color:#b6f0d3}
body[data-theme="light"] .profile-main,body[data-theme="light"] .profile-panel,body[data-theme="light"] .profile-stat{background:#fff}
body[data-theme="light"] .profile-project,body[data-theme="light"] .profile-badge,body[data-theme="light"] .certificate-row{background:#f4effa}
body[data-theme="light"] .profile-bio{color:#594d68}
body[data-theme="light"] .lesson-item,body[data-theme="light"] .answer,body[data-theme="light"] .snippet{color:#21172d}
body[data-theme="light"] .lesson-item{background:#eee8f7}
body[data-theme="light"] .answer{background:#eee8f7}
@media(max-width:800px){.workspace-grid{grid-template-columns:1fr}.hero-art{max-width:260px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
body.reduce-motion *,body.reduce-motion *::before,body.reduce-motion *::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
'''
html = html.replace('</style>', extra_css + '\n</style>', 1)

# Inject new functions before init().
new_js = r'''
/* Workspace and usability features */
let focusSeconds=25*60,focusRemaining=25*60,focusInterval=null;
function setFocusTime(minutes){
 clearInterval(focusInterval);focusInterval=null;
 focusSeconds=minutes*60;focusRemaining=focusSeconds;
 document.getElementById("focusDisplay").textContent=formatTimer(focusRemaining);
 document.getElementById("focusStart").textContent="شروع";
 document.getElementById("focusStatus").textContent="زمان تمرکز روی "+minutes+" دقیقه تنظیم شد.";
}
function formatTimer(seconds){return String(Math.floor(seconds/60)).padStart(2,"0")+":"+String(seconds%60).padStart(2,"0")}
function toggleFocusTimer(){
 const btn=document.getElementById("focusStart");
 if(focusInterval){clearInterval(focusInterval);focusInterval=null;btn.textContent="ادامه";document.getElementById("focusStatus").textContent="تایمر متوقف شد.";return}
 if(focusRemaining<=0)focusRemaining=focusSeconds;
 btn.textContent="توقف";document.getElementById("focusStatus").textContent="زمان تمرکز شروع شد.";
 focusInterval=setInterval(()=>{
  focusRemaining=Math.max(0,focusRemaining-1);
  document.getElementById("focusDisplay").textContent=formatTimer(focusRemaining);
  if(focusRemaining===0){clearInterval(focusInterval);focusInterval=null;btn.textContent="شروع دوباره";document.getElementById("focusStatus").textContent="آفرین! این بازه تمرکز تمام شد.";toast("⏱️ زمان تمرکز تمام شد.");}
 },1000);
}
function resetFocusTimer(){clearInterval(focusInterval);focusInterval=null;focusRemaining=focusSeconds;document.getElementById("focusDisplay").textContent=formatTimer(focusRemaining);document.getElementById("focusStart").textContent="شروع";document.getElementById("focusStatus").textContent="تایمر بازنشانی شد."}
function saveNotes(){
 const value=document.getElementById("workspaceNotes").value;
 try{localStorage.setItem("srtWorkspaceNotes",value);document.getElementById("notesStatus").textContent="✓ ذخیره شد."}
 catch(e){document.getElementById("notesStatus").textContent="فضای ذخیره‌سازی در دسترس نیست."}
}
function downloadNotes(){
 const text=document.getElementById("workspaceNotes").value;
 downloadText("srtpp-notes.txt",text,"text/plain;charset=utf-8");
}
function downloadText(name,text,type){
 const blob=new Blob([text],{type});const url=URL.createObjectURL(blob);
 const a=document.createElement("a");a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function saveEditorCode(){
 try{localStorage.setItem("srtEditorCode",document.getElementById("codeEditor").value);document.getElementById("editorStatus").textContent="✓ کد در همین مرورگر ذخیره شد."}
 catch(e){document.getElementById("editorStatus").textContent="ذخیره‌سازی ممکن نشد."}
}
function downloadEditorCode(){downloadText("srtpp-page.html",document.getElementById("codeEditor").value,"text/html;charset=utf-8")}
function clearEditorCode(){
 if(!confirm("محتوای ویرایشگر پاک شود؟"))return;
 document.getElementById("codeEditor").value="";runCode();saveEditorCode();
}
function formatEditorCode(){
 const area=document.getElementById("codeEditor");
 area.value=area.value.replace(/>\s*</g,">\n<").trim();
 document.getElementById("editorStatus").textContent="فاصله‌گذاری ساده انجام شد؛ این ابزار قالب‌بند حرفه‌ای HTML نیست.";
}
function loadSnippet(type){
 const snippets={
  html:'<!doctype html>\n<html lang="fa" dir="rtl">\n<head>\n  <meta charset="UTF-8">\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  <title>صفحه من</title>\n</head>\n<body>\n  <h1>سلام دنیا!</h1>\n  <p>اولین صفحه من</p>\n</body>\n</html>',
  css:'.card {\n  padding: 1rem;\n  border-radius: 12px;\n  background: #201831;\n  color: white;\n}',
  js:'function greet(name) {\n  return `سلام ${name}!`;\n}\n\nconsole.log(greet("SRT++"));',
  py:'def greet(name):\n    return f"Hello, {name}!"\n\nprint(greet("SRT++"))'
 };
 document.getElementById("codeEditor").value=snippets[type]||"";
 document.getElementById("editor").scrollIntoView({behavior:"smooth"});
 document.getElementById("editorStatus").textContent="قطعه‌کد بارگذاری شد. برای پیش‌نمایش روی اجرای کد بزن.";
}
function toggleTheme(){
 const next=document.body.dataset.theme==="light"?"dark":"light";
 document.body.dataset.theme=next;localStorage.setItem("srtTheme",next);
 document.getElementById("themeToggle").textContent=next==="light"?"🌙 پوسته":"☀️ پوسته";
}
function setAccent(first,second){
 document.documentElement.style.setProperty("--purple",first);
 document.documentElement.style.setProperty("--pink",second);
 localStorage.setItem("srtAccent",JSON.stringify([first,second]));
}
function setReducedMotion(enabled){
 document.body.classList.toggle("reduce-motion",enabled);
 localStorage.setItem("srtReducedMotion",enabled?"1":"0");
}
function resetAppearance(){
 localStorage.removeItem("srtTheme");localStorage.removeItem("srtAccent");localStorage.removeItem("srtReducedMotion");
 document.body.dataset.theme="dark";document.body.classList.remove("reduce-motion");
 document.documentElement.style.setProperty("--purple","#9b5cff");document.documentElement.style.setProperty("--pink","#e85bcb");
 document.getElementById("themeToggle").textContent="☀️ پوسته";document.getElementById("reducedMotion").checked=false;
 toast("ظاهر به حالت اولیه برگشت.");
}
function loadAppearance(){
 const theme=localStorage.getItem("srtTheme")||"dark";
 document.body.dataset.theme=theme;document.getElementById("themeToggle").textContent=theme==="light"?"🌙 پوسته":"☀️ پوسته";
 try{const accent=JSON.parse(localStorage.getItem("srtAccent")||"null");if(Array.isArray(accent)&&accent.length===2)setAccent(accent[0],accent[1])}catch{}
 const reduced=localStorage.getItem("srtReducedMotion")==="1";
 document.getElementById("reducedMotion").checked=reduced;setReducedMotion(reduced);
}
function escapeHTML(str){
 return String(str).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
'''
# Existing escapeHTML function exists, replace it instead of duplicating.
html = re.sub(r'function escapeHTML\(str\)\{.*?\n\}', '', html, count=1, flags=re.S)
html = html.replace('function init(){', new_js + '\nfunction init(){')

# Replace lesson list renderer with a filtered, safe version.
html = re.sub(
 r'function renderLessonList\(\)\{.*?\n\}',
 '''function renderLessonList(){
  const query=(document.getElementById("lessonSearch")?.value||"").trim().toLowerCase();
  const visible=lessons.map((l,i)=>({l,i})).filter(x=>x.l.title.toLowerCase().includes(query));
  document.getElementById("lessonList").innerHTML=visible.map(({l,i})=>
  `<button class="lesson-item ${i===currentLesson?"active":""}" onclick="loadLesson(${i})">${i+1}. ${escapeHTML(l.title)} ${getDone().includes(i)?"✓":""}</button>`).join("")||'<p class="muted">درسی با این نام پیدا نشد.</p>';
}''',
 html, count=1, flags=re.S
)

# Correct misleading project result count and join-date persistence key mismatch.
html = html.replace(
 'const count=projectFilter==="همه"?7254:projectCounts[projectFilter];',
 'const count=filtered.length;'
)
html = html.replace(
 '"نمایش "+filtered.length+" نمونه از "+count.toLocaleString("fa-IR")+" پروژه این دسته";',
 '"نمایش "+count.toLocaleString("fa-IR")+" پروژه از کتابخانه فعلی";'
)
html = html.replace(
 'document.getElementById("profileJoin").textContent="📅 عضو از "+profileValue("JoinDate",new Date().toLocaleDateString("fa-IR"));\n  if(!localStorage.getItem("srtJoinDate"))localStorage.setItem("srtJoinDate",new Date().toLocaleDateString("fa-IR"));',
 'if(!localStorage.getItem("srtJoinDate"))localStorage.setItem("srtJoinDate",new Date().toLocaleDateString("fa-IR"));\n  document.getElementById("profileJoin").textContent="📅 عضو از "+profileValue("JoinDate",profileValue("JoinDate",localStorage.getItem("srtJoinDate")));'
)

# Add real local catalog total and persist editor + notes on initialization.
html = html.replace(
 'function init(){\n  renderLanguages();renderProjects();loadLesson(0);updateXPUI();runCode();renderProfile();',
 '''function init(){
  loadAppearance();
  document.getElementById("catalogTotal").textContent=projects.length.toLocaleString("fa-IR");
  document.getElementById("workspaceNotes").value=localStorage.getItem("srtWorkspaceNotes")||"";
  document.getElementById("workspaceNotes").addEventListener("input",saveNotes);
  const savedEditor=localStorage.getItem("srtEditorCode");
  if(savedEditor!==null)document.getElementById("codeEditor").value=savedEditor;
  renderLanguages();renderProjects();loadLesson(0);updateXPUI();runCode();renderProfile();'''
)

# Add keyboard shortcut Ctrl/Cmd+Enter to run preview and close mobile menu after navigation.
html = html.replace(
 'document.querySelectorAll("#avatarOptions button").forEach(b=>b.classList.toggle("selected",b.textContent===avatar));\n}',
 '''document.querySelectorAll("#avatarOptions button").forEach(b=>b.classList.toggle("selected",b.textContent===avatar));
 document.querySelectorAll("#navlinks a").forEach(a=>a.addEventListener("click",()=>document.getElementById("navlinks").classList.remove("open")));
 document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();runCode();toast("پیش‌نمایش به‌روزرسانی شد.");}});
}'''
)

# Upgrade data export to include workspace state and appearance.
html = html.replace(
 'skills:localStorage.getItem("srtSkills")',
 'skills:localStorage.getItem("srtSkills"),notes:localStorage.getItem("srtWorkspaceNotes"),editor:localStorage.getItem("srtEditorCode"),theme:localStorage.getItem("srtTheme"),accent:localStorage.getItem("srtAccent")'
)

out = Path("/mnt/data/SRT_plus_pro.html")
out.write_text(html, encoding="utf-8")

# Extract inline JS and syntax-check it with Node when available.
scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
check = "node unavailable"
if scripts:
    jsfile = Path("/mnt/data/_srt_check.js")
    jsfile.write_text(scripts[-1], encoding="utf-8")
    p = subprocess.run(["node", "--check", str(jsfile)], capture_output=True, text=True)
    check = "JavaScript syntax: OK" if p.returncode == 0 else p.stderr[:3000]
print(f"Created: {out}\nSize: {out.stat().st_size:,} bytes\n{check}")
