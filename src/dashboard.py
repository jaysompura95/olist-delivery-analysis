"""Build a self-contained interactive dashboard (dashboard/index.html). Run after analysis.py."""
import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BUCKETS = ["On time", "1-3 days late", "4-7 days late", "8+ days late"]


def summarise(df, months):
    bucket = pd.cut(df.days_vs_estimate, [-10**6, 0, 3, 7, 10**6], labels=BUCKETS)
    low = (df.review_score <= 2).groupby(bucket, observed=False)
    monthly = df.groupby(df.purchase_date.str[:7]).revenue.sum()
    return {
        "orders": len(df),
        "revenue": round(float(df.revenue.sum()), 2),
        "late": int((df.days_vs_estimate > 0).sum()),
        "low": int((df.review_score <= 2).sum()),
        "bucketN": [int(n) for n in low.size()],
        "bucketLow": [int(n) for n in low.sum()],
        "monthly": [round(float(monthly.get(m, 0))) for m in months],
    }


def main():
    con = sqlite3.connect(ROOT / "data" / "olist.db")
    df = pd.read_sql("SELECT * FROM order_facts", con)
    months = sorted(m for m in df.purchase_date.str[:7].unique() if m >= "2017-01")
    data = {"All": summarise(df, months)}
    for state, group in df.groupby("customer_state"):
        data[state] = summarise(group, months)
    payload = json.dumps({"months": months, "buckets": BUCKETS, "data": data})
    out = ROOT / "dashboard"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(TEMPLATE.replace("__DATA__", payload), encoding="utf-8")


TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Late Delivery vs Reviews</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:24px;font:13px "Segoe UI",Arial,sans-serif;color:#1b2a41;background-color:#d3deeb;min-height:100vh;
background-image:radial-gradient(circle at 0 0,rgba(31,78,121,.32),transparent 38%),radial-gradient(circle at 100% 35%,rgba(42,127,119,.28),transparent 34%),radial-gradient(circle at 10% 100%,rgba(224,159,62,.24),transparent 36%),linear-gradient(rgba(20,33,61,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(20,33,61,.07) 1px,transparent 1px);
background-size:100% 100%,100% 100%,100% 100%,32px 32px,32px 32px}
body::before,body::after{content:"";position:fixed;z-index:-1;border-radius:50%;pointer-events:none}
body::before{width:420px;height:420px;right:-160px;top:-140px;border:48px solid rgba(31,78,121,.14)}
body::after{width:340px;height:340px;left:-150px;bottom:-120px;border:40px solid rgba(42,127,119,.16)}
main{max-width:1100px;margin:auto}
header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;padding:18px 22px;border-radius:14px;color:#fff;background:linear-gradient(135deg,#14213d,#1f4e79);box-shadow:0 5px 0 #0b1426,0 14px 26px rgba(20,33,61,.28)}
h1{font-size:19px;margin:0}h2{font-size:14px;margin:0 0 14px}select{font:inherit;padding:6px 10px;border:0;border-radius:8px;margin-left:6px}
.k{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:18px;margin-top:24px}
.k>div,.card{background:#fff;border-radius:14px;box-shadow:0 4px 0 #c3cfdf,0 12px 24px rgba(20,33,61,.12);transition:transform .15s,box-shadow .15s}
.k>div{padding:16px 18px;border-top:4px solid #1f4e79;color:#5b6b82}.k>div:nth-child(3){border-color:#e09f3e}.k>div:nth-child(4){border-color:#c8553d}
.k>div:hover{transform:translateY(-3px);box-shadow:0 7px 0 #c3cfdf,0 18px 30px rgba(20,33,61,.18)}
.k b{display:block;font-size:27px;margin-top:4px;color:#14213d}
.c{display:grid;grid-template-columns:repeat(auto-fit,minmax(400px,1fr));gap:20px;margin-bottom:20px}.c,.full{margin-top:24px}
.card{padding:20px;min-width:0}svg{width:100%;height:auto;display:block;overflow:visible}text{font-size:12px;fill:#1b2a41}
footer{margin-top:18px;color:#34445c;font-size:11px}
@media(max-width:480px){.c{grid-template-columns:1fr}body{padding:12px}}
</style></head><body><main>
<header><h1>Olist orders: delivery delay and review scores</h1><label>State <select id="state"></select></label></header>
<div class="k" id="kpis"></div>
<div class="c">
<div class="card"><h2>Low reviews (%) by delay</h2><div id="delay"></div></div>
<div class="card"><h2>Late orders (%) by state, min. 500 orders</h2><div id="states"></div></div>
</div>
<div class="full"><div class="card"><h2>Revenue by month (R$)</h2><div id="trend"></div></div></div>
<footer>Source: Olist Brazilian e-commerce public dataset, 2016-2018. Delivered orders only. Delay and reviews are correlated; this does not prove cause.</footer>
</main>
<script>
const D=__DATA__, red="#c8553d", grey="#1f4e79";
const pct=(a,b)=>b?100*a/b:0, num=n=>n.toLocaleString("en-US");
const svg=(w,h,body)=>`<svg viewBox="0 0 ${w} ${h}">${body}</svg>`;
const bevel=(x,y,w,h,c,d)=>h<=0?"":
  `<path d="M${x} ${y}l${d} -${d}h${w}l-${d} ${d}z" fill="${c}"/><path d="M${x} ${y}l${d} -${d}h${w}l-${d} ${d}z" fill="#fff" opacity=".3"/>
   <path d="M${x+w} ${y}l${d} -${d}v${h}l-${d} ${d}z" fill="${c}"/><path d="M${x+w} ${y}l${d} -${d}v${h}l-${d} ${d}z" fill="#000" opacity=".25"/>`;
const sel=document.getElementById("state");
Object.keys(D.data).sort((a,b)=>a=="All"?-1:b=="All"?1:a.localeCompare(b)).forEach(s=>sel.add(new Option(s,s)));
function draw(){
  const s=sel.value, d=D.data[s];
  kpis.innerHTML=[["Delivered orders",num(d.orders)],["Revenue","R$"+num(Math.round(d.revenue))],
    ["Late orders",pct(d.late,d.orders).toFixed(1)+"%"],["Low reviews (1-2 star)",pct(d.low,d.orders).toFixed(1)+"%"]]
    .map(k=>`<div>${k[0]}<b>${k[1]}</b></div>`).join("");
  delay.innerHTML=svg(500,380,D.buckets.map((b,i)=>{
    const v=pct(d.bucketLow[i],d.bucketN[i]), x=20+i*120, h=v*3;
    return `<rect x="${x}" y="${330-h}" width="90" height="${h}" fill="${["#2a7f77","#e09f3e","#d57a3a","#c8553d"][i]}"><title>${num(d.bucketN[i])} orders</title></rect>
      ${bevel(x,330-h,90,h,["#2a7f77","#e09f3e","#d57a3a","#c8553d"][i],10)}
      <text x="${x+45}" y="${308-h}" text-anchor="middle">${d.bucketN[i]?v.toFixed(1)+"%":"no data"}</text>
      <text x="${x+45}" y="348" text-anchor="middle">${b}</text>
      <text x="${x+45}" y="366" text-anchor="middle" style="fill:#777">n=${num(d.bucketN[i])}</text>`}).join(""));
  const rows=Object.entries(D.data).filter(([k,v])=>k!="All"&&v.orders>=500)
    .map(([k,v])=>[k,pct(v.late,v.orders)]).sort((a,b)=>b[1]-a[1]);
  states.innerHTML=svg(500,rows.length*22,rows.map(([k,v],i)=>
    `<g style="cursor:pointer" data-s="${k}"><text x="0" y="${i*22+15}">${k}</text>
     <rect x="30" y="${i*22+3}" width="${v*23}" height="16" fill="${k==s?red:grey}"/>${bevel(30,i*22+3,v*23,16,k==s?red:grey,4)}
     <text x="${40+v*23}" y="${i*22+15}">${v.toFixed(1)}%</text></g>`).join(""));
  states.querySelectorAll("g").forEach(g=>g.onclick=()=>{sel.value=g.dataset.s;draw()});
  const max=Math.max(...d.monthly,1), step=990/(D.months.length-1);
  const pts=d.monthly.map((v,i)=>[70+i*step,200-v/max*180]);
  trend.innerHTML=svg(1080,235,
    [0,.5,1].map(f=>`<line x1="70" x2="1060" y1="${200-f*180}" y2="${200-f*180}" stroke="#ddd"/>
      <text x="62" y="${204-f*180}" text-anchor="end">${num(Math.round(max*f/1000))}k</text>`).join("")+
    `<polygon fill="#1f4e79" opacity=".12" points="70,200 ${pts.join(" ")} 1060,200"/><polyline fill="none" stroke="#1f4e79" stroke-width="2.5" points="${pts.join(" ")}"/>`+
    pts.map((p,i)=>`<circle cx="${p[0]}" cy="${p[1]}" r="4" fill="#1f4e79"><title>${D.months[i]}: R$${num(d.monthly[i])}</title></circle>`+
      (i%3==0?`<text x="${p[0]}" y="222" text-anchor="middle">${D.months[i]}</text>`:"")).join(""));
}
sel.onchange=draw;draw();
</script></body></html>
"""

if __name__ == "__main__":
    main()
