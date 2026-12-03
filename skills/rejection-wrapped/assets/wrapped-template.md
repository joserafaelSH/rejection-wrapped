# Story page template

The HTML, CSS and JavaScript of the story page, kept in the fenced block below. `scripts/build_wrapped.py` reads this block, fills in the stats and writes the page.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { --ink:#0b0b0f; --paper:#fff; }
  * { box-sizing:border-box; margin:0; padding:0; }
  html,body { height:100%; background:var(--ink); color:var(--paper);
    font-family: "Helvetica Neue", Helvetica, Arial, system-ui, sans-serif; overflow:hidden; }
  .stage { position:relative; width:min(100vw, 460px); height:min(100vh, 820px); margin:0 auto;
    top:50%; transform:translateY(-50%); overflow:hidden; border-radius:18px; }
  @media (max-width:500px){ .stage{ border-radius:0; height:100vh; } }
  .bars { position:absolute; top:14px; left:14px; right:14px; display:flex; gap:3px; z-index:8; }
  .bars span { flex:1; height:3px; border-radius:2px; background:rgba(255,255,255,.3); overflow:hidden; }
  .bars span i { display:block; height:100%; width:0; background:#fff; }
  .bars span.done i { width:100%; }
  .bars span.on i { animation:fill var(--dur) linear forwards; }
  @keyframes fill { to { width:100%; } }
  .slide { position:absolute; inset:0; padding:72px 30px 44px; display:flex; flex-direction:column;
    justify-content:center; opacity:0; pointer-events:none; transition:opacity .4s; }
  .slide.on { opacity:1; pointer-events:auto; }
  .slide.scroll.on { z-index:7; justify-content:flex-start; overflow-y:auto; }
  .blob { position:absolute; border-radius:50%; filter:blur(2px); z-index:0; }
  .slide > *:not(.blob) { position:relative; z-index:1; }
  .kicker { font-size:15px; font-weight:700; letter-spacing:.02em; margin-bottom:14px; opacity:.9; }
  .big { font-size:clamp(84px, 30vw, 140px); font-weight:900; line-height:.9; letter-spacing:-.04em; }
  .mid { font-size:clamp(34px, 10vw, 50px); font-weight:900; line-height:1; letter-spacing:-.02em; }
  .body { font-size:18px; font-weight:600; line-height:1.35; margin-top:18px; max-width:30ch; }
  .on .rise { animation:rise .7s cubic-bezier(.2,.8,.2,1) both; }
  .on .rise.d1 { animation-delay:.15s } .on .rise.d2 { animation-delay:.35s } .on .rise.d3 { animation-delay:.55s }
  @keyframes rise { from { opacity:0; transform:translateY(28px) } to { opacity:1; transform:none } }
  .hbars div { margin:9px 0; padding:11px 14px; border-radius:10px; font-weight:800; font-size:18px;
    display:flex; justify-content:space-between; gap:10px; white-space:nowrap; }
  .vbars { display:flex; align-items:flex-end; gap:5px; height:200px; margin-top:22px; }
  .vbars div { flex:1; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; height:100%; }
  .vbars b { width:100%; border-radius:4px 4px 0 0; background:currentColor; min-height:3px; }
  .vbars small { font-size:10px; font-weight:700; margin-top:6px; }
  .vbars em { font-style:normal; font-size:11px; font-weight:800; margin-bottom:4px; }
  .quote { font-size:clamp(28px, 8vw, 38px); font-weight:900; line-height:1.1; }
  .list li { list-style:none; display:flex; gap:14px; font-size:21px; font-weight:800; padding:8px 0;
    border-bottom:1px solid rgba(127,127,127,.3); }
  .list li span:first-child { opacity:.5; width:1.2em; flex:none; }
  .list li span:last-child { margin-left:auto; opacity:.7; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:18px; }
  .grid div { background:rgba(0,0,0,.18); border-radius:12px; padding:13px; }
  .grid b { display:block; font-size:26px; font-weight:900; } .grid small { font-weight:700; font-size:12px; opacity:.85; }
  .sect { font-size:12px; font-weight:800; letter-spacing:.08em; text-transform:uppercase; margin:22px 0 2px; opacity:.7; }
  .replay { margin-top:24px; align-self:flex-start; background:var(--paper); color:var(--ink); border:0;
    border-radius:99px; padding:12px 22px; font-weight:800; font-size:15px; cursor:pointer; }
  .nav { position:absolute; inset:0; display:flex; z-index:4; } .nav div { flex:1; cursor:pointer; }
  .hint { position:absolute; bottom:14px; width:100%; text-align:center; font-size:12px; opacity:.6; z-index:5; }
  .pause { position:absolute; top:28px; right:16px; z-index:9; background:none; border:0; color:inherit;
    font-size:13px; font-weight:700; opacity:.8; cursor:pointer; padding:6px; }
</style>
</head>
<body>
<div class="stage" id="stage">
  <div class="bars" id="bars"></div>
  <button class="pause" id="pause" aria-label="Pause">❚❚</button>
  <div id="slides"></div>
  <div class="nav"><div id="prev"></div><div id="next"></div></div>
  <div class="hint">Tap right / left · arrow keys</div>
</div>
<script>
const D = /*__DATA__*/null;
const DUR = 6000;
const THEMES = [
  ["#1ed760","#0b0b0f","#ff4f9a"], ["#ff4f9a","#0b0b0f","#ffd23f"], ["#3d5afe","#fff","#1ed760"],
  ["#ffd23f","#0b0b0f","#ff6b35"], ["#ff6b35","#0b0b0f","#3d5afe"], ["#c3f73a","#0b0b0f","#ff4f9a"],
  ["#9b5de5","#fff","#ffd23f"], ["#0b0b0f","#fff","#1ed760"], ["#f15bb5","#0b0b0f","#00bbf9"],
  ["#00bbf9","#0b0b0f","#ffd23f"], ["#ff4f9a","#fff","#9b5de5"], ["#1ed760","#0b0b0f","#ffd23f"]
];
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
function el(tag, cls, text){ const e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e; }
const plural = (n, one, many) => n + " " + (n === 1 ? one : (many || one + "s"));
const fmtDate = s => { if (!s) return ""; const [y,m,d] = s.split("-").map(Number); return MONTHS[m-1] + " " + d; };
const hourLabel = h => (h % 12 || 12) + (h < 12 ? " AM" : " PM");
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);

function vbars(items){ const max = Math.max(...items.map(i => i.n), 1); const c = el("div","vbars rise d2");
  items.forEach(i => { const col = el("div"); const b = el("b"); b.style.height = (100 * i.n / max) + "%";
    col.append(el("em",null,i.n || ""), b, el("small",null,i.m.length > 3 ? i.m.slice(0,3) : i.m)); c.append(col); });
  return c; }
function hbars(rows, total){ const f = el("div","hbars");
  rows.forEach(([k,v,bg,fg],i) => { const r = el("div","rise d"+Math.min(i+1,3)); r.style.background=bg; r.style.color=fg;
    r.style.width = Math.max(58, total ? 100 * v / total : 0) + "%";
    r.append(el("span",null,k), el("span",null,v)); f.append(r); });
  return f; }
function stat(s, kicker, big, unit, body){ s.append(el("div","kicker rise",kicker), el("div","big rise d1",big));
  if (unit) s.append(el("div","mid rise d2",unit)); if (body) s.append(el("div","body rise d3",body)); }

const slides = [];
const add = (build, opts) => slides.push({build, opts: opts || {}});

/* ---------- 1. Intro ---------- */
add(s => { s.append(el("div","kicker rise",(D.name ? D.name + ", it's" : "It's") + " time."),
  el("div","mid rise d1", D.title), el("div","body rise d2","Every application, every \"unfortunately\", every interview. Let's look back.")); });

/* ---------- 2. Volume ---------- */
add(s => stat(s, "You sent out", D.applications, D.applications === 1 ? "application" : "applications",
  "to " + plural(D.companies,"company","companies") + (D.first_application ? ". It all started on " + fmtDate(D.first_application.date) + " with " + D.first_application.company + "." : ".")));
if (D.busiest_app_month && D.applications >= 5) add(s => { s.append(el("div","kicker rise","Your application pace"),
  el("div","mid rise d1", D.busiest_app_month.m + " was go-time"), vbars(D.apps_by_month),
  el("div","body rise d3", plural(D.busiest_app_month.n,"application") + " that month" +
    (D.app_streak && D.app_streak.days >= 2 ? ", and a " + D.app_streak.days + "-day applying streak from " + fmtDate(D.app_streak.from) + "." : "."))); });
if (D.max_apps_one_day && D.max_apps_one_day.n >= 3) add(s => stat(s, "Your biggest grind day", D.max_apps_one_day.n, "applications",
  "in a single day: " + fmtDate(D.max_apps_one_day.date) + ". The keyboard remembers."));
if (D.night_apps >= 3 || D.weekend_apps >= 3) add(s => { const night = D.night_apps >= 3;
  stat(s, night ? "🌙 After hours" : "📅 Weekend shift", night ? D.night_apps : D.weekend_apps, "applications",
    night ? "sent between 10 PM and 5 AM. Sleep is for the employed." : "sent on Saturdays and Sundays. No days off."); });

/* ---------- 3. Outcomes ---------- */
if (D.rejections > 0) add(s => stat(s, "And collected", D.rejections, D.rejections === 1 ? "rejection" : "rejections",
  D.rejection_rate + "% of your applications got an official \"no\"." + (D.first_rejection ? " The first one came on " + fmtDate(D.first_rejection.date) + "." : "")));
add(s => stat(s, "Anybody out there?", D.response_rate + "%", "wrote back",
  plural(D.responded,"company","companies") + " replied at all. The rest are still thinking about it, apparently."));
add(s => { s.append(el("div","kicker rise","Your funnel"), el("div","mid rise","From inbox to offer"),
  hbars([["Applied", D.applications, "#fff", "#0b0b0f"], ["Interviewed", D.interviews, "#0b0b0f", "#fff"], ["Offers", D.offers, "#1ed760", "#0b0b0f"]], D.applications),
  el("div","body rise d3", D.interview_rate + "% of applications turned into interviews" + (D.interviews ? ", and " + D.offer_rate + "% of interviews into offers." : "."))); });
if (D.rejections >= 3) add(s => { s.append(el("div","kicker rise","Where the no's came from"), el("div","mid rise d1","Rejections by stage"),
  hbars([["At application", D.stages.application, "#fff", "#0b0b0f"], ["After interview", D.stages.after_interview, "#ffd23f", "#0b0b0f"],
         ["Final round", D.stages.final_round, "#ff4f9a", "#0b0b0f"]], D.rejections)); });
if (D.final_rounds.length) add(s => stat(s, "So close", D.final_rounds.length, D.final_rounds.length === 1 ? "final round" : "final rounds",
  "You made it to the last stage at " + D.final_rounds.slice(0,3).join(", ") + (D.final_rounds.length > 3 ? " and more" : "") + ". That's top-of-the-pile territory."));

/* ---------- 4. Companies ---------- */
if (D.top_rejecter) add(s => { s.append(el("div","kicker rise","Your top rejecter"),
  el("div","mid rise d1", D.top_rejecter.company), el("div","big rise d2", D.top_rejecter.count + "×"),
  el("div","body rise d3","They said no " + D.top_rejecter.count + " times. You kept coming back. Respect.")); });
if (D.comeback) add(s => stat(s, "Plot twist", "↺", "The comeback",
  D.comeback.company + " said no, then " + D.comeback.days + " days later came back with " + (D.comeback.event === "offer" ? "an offer" : "an interview") + "."));
else if (D.repeat_companies.length >= 2) add(s => { const l = el("ul","list rise d1");
  D.repeat_companies.slice(0,5).forEach((c,i) => { const li = el("li"); li.append(el("span",null,i+1), el("span",null,c.company), el("span",null,c.count + "×")); l.append(li); });
  s.append(el("div","kicker rise","Companies you didn't give up on"), l); });

/* ---------- 5. Speed ---------- */
if (D.fastest_no) add(s => stat(s, "Fastest \"no\"", D.fastest_no.days === 0 ? "<1" : D.fastest_no.days, D.fastest_no.days <= 1 ? "day" : "days",
  D.fastest_no.company + " replied before your coffee got cold." + (D.auto_rejections >= 2 ? " " + D.auto_rejections + " rejections arrived within a day. Robots, mostly." : "")));
if (D.median_days_to_no != null && D.rejections >= 3) add(s => stat(s, "The typical wait for a no", D.median_days_to_no, D.median_days_to_no === 1 ? "day" : "days",
  "is how long a rejection usually took. Across every reply, you spent " + D.total_wait_days + " days waiting in total."));
if (D.longest_wait && D.longest_wait.days > 0) add(s => stat(s, "The longest wait", D.longest_wait.days, "days",
  D.longest_wait.company + " took that long to send " + ({rejected:"a rejection", interview:"an interview invite", offer:"an offer"})[D.longest_wait.kind] + "."));
if (D.ghosted > 0) add(s => stat(s, "👻 Ghosted", D.ghosted, D.ghosted === 1 ? "company" : "companies",
  "never wrote back after 30+ days." + (D.still_waiting ? " " + D.still_waiting + " more are still within the 30-day window." : "") + " Silence is their problem, not yours."));

/* ---------- 6. Calendar ---------- */
if (D.busiest_month && D.rejections >= 3) add(s => { s.append(el("div","kicker rise","Peak rejection season"),
  el("div","mid rise d1", D.busiest_month.m + " hit hardest"), vbars(D.by_month),
  el("div","body rise d3", D.busiest_month.n + " no's in one month. You survived it.")); });
if (D.top_weekday && D.rejections >= 5) add(s => { s.append(el("div","kicker rise","Rejection day of the week"),
  el("div","mid rise d1", ({Mon:"Monday",Tue:"Tuesday",Wed:"Wednesday",Thu:"Thursday",Fri:"Friday",Sat:"Saturday",Sun:"Sunday"})[D.top_weekday.d] + "s bring the bad news"), vbars(D.by_weekday),
  el("div","body rise d3", D.weekend_rejections ? plural(D.weekend_rejections,"rejection") + " even arrived on a weekend. Rude." : "At least they left your weekends alone.")); });
if (D.worst_day && D.worst_day.n >= 2) add(s => stat(s, "Your toughest day", D.worst_day.n, "rejections",
  "landed on " + fmtDate(D.worst_day.date) + ". One inbox, a lot of feelings."));
if (D.calm_streak && D.calm_streak.days >= 7) add(s => stat(s, "Your longest peaceful stretch", D.calm_streak.days, "days",
  "without a single rejection, from " + fmtDate(D.calm_streak.from) + " to " + fmtDate(D.calm_streak.to) + ". Bliss."));
if (D.late_rejections >= 2) add(s => stat(s, "Sent while you slept", D.late_rejections, "late-night no's",
  "arrived between 10 PM and 6 AM. The most common hour for rejections: " + hourLabel(D.top_rejection_hour) + "."));

/* ---------- 7. Words and channels ---------- */
if (D.top_phrase) add(s => { s.append(el("div","kicker rise","Your most-heard line"),
  el("div","quote rise d1","“" + cap(D.top_phrase.text) + "”"),
  el("div","body rise d2","Heard " + plural(D.top_phrase.count,"time") + "." + (D.distinct_phrases >= 3 ? " Recruiters found " + D.distinct_phrases + " different ways to say no." : ""))); });
if (D.human_rejections != null || D.feedback_count > 0) add(s => {
  if (D.human_rejections != null) stat(s, "Written by a human", D.human_rejections, "of " + D.rejections,
    "rejections came from a real person. " + D.automated_rejections + " were automated." + (D.feedback_count ? " " + plural(D.feedback_count,"one") + " even came with feedback." : ""));
  else stat(s, "Real feedback", D.feedback_count, D.feedback_count === 1 ? "rejection" : "rejections", "came with actual feedback. Rare, and worth keeping."); });
if (D.top_roles.length >= 2) add(s => { const l = el("ul","list rise d1");
  D.top_roles.forEach((r,i) => { const li = el("li"); li.append(el("span",null,i+1), el("span",null,r.role), el("span",null,r.count)); l.append(li); });
  s.append(el("div","kicker rise","The roles you chased"), l); });
if (D.platforms.length >= 2 || D.languages.length >= 2) add(s => {
  if (D.platforms.length >= 2) { const l = el("ul","list rise d1");
    D.platforms.forEach((p,i) => { const li = el("li"); li.append(el("span",null,i+1), el("span",null,p.name), el("span",null,p.count)); l.append(li); });
    s.append(el("div","kicker rise","Where you applied"), l); }
  if (D.languages.length >= 2) s.append(el("div","body rise d3","You job-hunted in " + D.languages.length + " languages: " + D.languages.map(l => l.name).join(", ") + ".")); });
if (D.top_companies.filter(c => c.count >= 2).length >= 3) add(s => { const l = el("ul","list rise d1");
  D.top_companies.forEach((c,i) => { const li = el("li"); li.append(el("span",null,i+1), el("span",null,c.company), el("span",null,c.count + "×")); l.append(li); });
  s.append(el("div","kicker rise","Your top 5 \"thanks, but no thanks\""), l); });

/* ---------- 8. Persona and wrap-up ---------- */
add(s => { s.append(el("div","kicker rise","Your job-hunt persona"), el("div","mid rise d1", D.persona.name),
  el("div","body rise d2", D.persona.blurb)); });
add(s => { const g = el("div","grid rise d2");
  [[D.applications,"applications"],[D.rejections,"rejections"],[D.interviews,"interviews"],[D.offers,"offers"]]
    .forEach(([v,k]) => { const c = el("div"); c.append(el("b",null,v), el("small",null,k)); g.append(c); });
  s.append(el("div","kicker rise", D.year + " in one screen"), el("div","mid rise d1","Every no got you closer."), g,
    el("div","body rise d3","Rejections measure how many times you tried. Keep going.")); });
add(s => {
  const sections = [
    ["Volume", [[D.applications,"applications"],[D.companies,"companies"],[D.app_streak ? D.app_streak.days + "d" : "–","longest applying streak"],
      [D.max_apps_one_day ? D.max_apps_one_day.n : "–","most in one day"],[D.weekend_apps,"weekend applications"],[D.night_apps ?? "–","late-night applications"]]],
    ["Outcomes", [[D.rejections,"rejections"],[D.rejection_rate + "%","rejection rate"],[D.response_rate + "%","response rate"],
      [D.interview_rate + "%","interview rate"],[D.offers,"offers"],[D.ghosted,"ghosted"],
      [D.stages.application,"no's at application"],[D.stages.after_interview + D.stages.final_round,"no's after interviews"]]],
    ["Speed", [[D.fastest_no ? D.fastest_no.days + "d" : "–","fastest no"],[D.median_days_to_no != null ? D.median_days_to_no + "d" : "–","typical wait for a no"],
      [D.longest_wait ? D.longest_wait.days + "d" : "–","longest wait"],[D.auto_rejections,"no's within a day"],[D.total_wait_days + "d","total days waiting"],
      [D.calm_streak ? D.calm_streak.days + "d" : "–","longest no-free stretch"]]],
    ["Calendar", [[D.busiest_month ? D.busiest_month.m : "–","peak rejection month"],[D.top_weekday ? D.top_weekday.d : "–","peak rejection weekday"],
      [D.worst_day ? D.worst_day.n : "–","most no's in a day"],[D.weekend_rejections,"weekend rejections"]]],
    ["People", [[D.top_rejecter ? D.top_rejecter.company : "–","top rejecter"],[D.distinct_phrases,"ways to say no"],
      [D.human_rejections ?? "–","human-written no's"],[D.feedback_count,"with feedback"]]],
    ["Channels", [[D.top_roles.length ? D.top_roles[0].role : "–","most-chased role"],[D.platforms.length ? D.platforms[0].name : "–","top platform"],
      [D.languages.length || "–","languages"],[D.offer_rate + "%","interview-to-offer rate"]]]
  ];
  s.append(el("div","kicker","All your numbers"), el("div","mid","The full stats"));
  sections.forEach(([name, rows]) => { s.append(el("div","sect",name)); const g = el("div","grid");
    rows.forEach(([v,k]) => { const c = el("div"); c.append(el("b",null,v), el("small",null,k)); g.append(c); }); s.append(g); });
  const r = el("button","replay","↺ Watch again"); r.onclick = () => show(0); s.append(r);
}, {scroll:true});

/* ---------- Player ---------- */
const wrap = document.getElementById("slides"), bars = document.getElementById("bars");
document.documentElement.style.setProperty("--dur", DUR + "ms");
const nodes = slides.map(({build, opts}, i) => { const s = el("section","slide" + (opts.scroll ? " scroll" : ""));
  const t = THEMES[i % THEMES.length]; s.style.background = t[0]; s.style.color = t[1];
  if (!opts.scroll) {
    const b1 = el("div","blob"); Object.assign(b1.style,{width:"320px",height:"320px",background:t[2],right:"-120px",top:"-80px",opacity:.85});
    const b2 = el("div","blob"); Object.assign(b2.style,{width:"220px",height:"220px",background:t[2],left:"-90px",bottom:"-70px",opacity:.5});
    s.append(b1,b2); }
  build(s); wrap.append(s);
  const bar = el("span"); bar.append(el("i")); bars.append(bar); return s; });

let cur = 0, timer = null, paused = false;
function show(i){ cur = Math.max(0, Math.min(nodes.length - 1, i));
  nodes.forEach((n,k) => n.classList.toggle("on", k === cur));
  [...bars.children].forEach((b,k) => { b.className = k < cur ? "done" : ""; });
  const b = bars.children[cur]; void b.offsetWidth; b.className = cur === nodes.length - 1 ? "done" : (paused ? "" : "on");
  clearTimeout(timer); if (!paused && cur < nodes.length - 1) timer = setTimeout(() => show(cur + 1), DUR); }
document.getElementById("next").onclick = () => show(cur + 1);
document.getElementById("prev").onclick = () => show(cur - 1);
document.getElementById("pause").onclick = e => { paused = !paused; e.currentTarget.textContent = paused ? "▶" : "❚❚"; show(cur); };
addEventListener("keydown", e => { if (e.key === "ArrowRight" || e.key === " ") show(cur + 1); if (e.key === "ArrowLeft") show(cur - 1); });
show(0);
</script>
</body>
</html>
```
