"use strict";
const get = id => document.getElementById(id);
document.querySelectorAll("[data-p]").forEach(el => el.textContent = profile[el.dataset.p]);
if (/^[\w-]+$/.test(profile.github)) {
  get("github").href = "https:" + "//github.com/" + profile.github;
  get("github").textContent = "GitHub ↗";
}
if (/^[^\s?@]+@[^\s?@]+$/.test(profile.email)) {
  get("email").href = "mailto:" + profile.email;
  get("email").textContent = profile.email;
}
const theme = get("theme");
function setTheme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  theme.setAttribute("aria-pressed", String(dark));
  if (document.querySelector("canvas")) draw(dark);
}
let darkMode = false;
try { darkMode = localStorage.getItem("theme") === "dark"; } catch {}
setTheme(darkMode);
theme.onclick = () => {
  darkMode = !darkMode;
  setTheme(darkMode);
  try { localStorage.setItem("theme", darkMode ? "dark" : "light"); } catch {}
};

// 横向采样山脊，再按深度叠印等距曲线
function draw(dark) {
  const ctx = document.querySelector("canvas").getContext("2d");
  const paper = dark ? "#11231f" : "#faf9f2";
  const ink = dark ? "#a5dfc2" : "#104e40";
  ctx.clearRect(0,0,1500,1060);
  ctx.fillStyle = ink;
  ctx.globalAlpha = .23;
  for(let x=60;x<1480;x+=40) for(let y=90;y<945;y+=40) ctx.fillRect(x,y,3,3);
  ctx.globalAlpha = 1;
  ctx.fillStyle = "#df7244";
  ctx.beginPath(); ctx.arc(1010,307,155,0,Math.PI*2); ctx.fill();
  const peak = (x,w) => Math.exp(-(x*x)/(w*w));
  for(let j=0;j<3;j++) {
    for(let k=0;k<54;k++) {
      const t=k/54;
      ctx.beginPath();
      for(let x=0;x<=1500;x+=3) {
        const a=x+90*Math.sin(t*3+j*3);
        const h=[390*peak(a-650,258)+240*peak(a-1190,235),
          380*peak(a-1110,306)+225*peak(a-435,260),
          280*peak(a-560,320)+175*peak(a-1380,285)][j];
        const y=670+j*100+t*(300-j*80)-(1-t)*(
          h+25*Math.sin(a*.016+j)+9*Math.cos(a*.038+t*2)+4*Math.sin(a*.101));
        ctx.lineTo(x,y);
      }
      ctx.strokeStyle=ink; ctx.lineWidth=2+j*.36;
      ctx.globalAlpha=[.48,.78,1][j]; ctx.stroke();
      ctx.globalAlpha=1;ctx.lineTo(1500,1080);ctx.lineTo(0,1080);
      ctx.fillStyle=paper;ctx.fill();
    }
  }
  ctx.globalCompositeOperation="destination-in";
  const fade=ctx.createLinearGradient(0,0,1500,0);
  [0,.15,.87,1].forEach((v,i)=>fade.addColorStop(v,i===0||i===3?"transparent":"black"));
  ctx.fillStyle=fade;ctx.fillRect(0,0,1500,1060);
  ctx.globalCompositeOperation="source-over";
}
