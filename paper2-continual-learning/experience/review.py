"""Human review of stored corrections.

  review.py queue  STORE OUT.html [--policy all|disagreement|low_confidence|high_risk|audit] [--limit N] [--seed S]
  review.py import STORE feedback.json

`queue` writes one self-contained page: open it in a browser, judge each case, press "Save feedback file". No server, no network.
The page shows what the agent and the tools said, and hides the automated decision until a verdict is chosen, so that it cannot steer the reviewer.
"""
import argparse
import html
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from store import Store  # noqa: E402

WRITE_WORDS = ("create", "update", "book", "schedule", "dispatch", "delete", "send", "cancel")


def is_write(e):
    return bool(e["corrected_tool"]) and e["corrected_tool"].startswith(WRITE_WORDS)


def latest(e):
    """Newest decision of every rule."""
    return {c["rule"]: c for c in e["checks"]}


def selected(e, policy, rng, audit=.2):
    c = latest(e)
    acc = [bool(x["accepted"]) for x in c.values()]
    p = [x["evidence"]["p"] for x in c.values() if x["evidence"].get("p") is not None]
    return {"all": True, "disagreement": len(set(acc)) > 1, "low_confidence": any(.05 < v < .95 for v in p), "high_risk": is_write(e),
            "audit": bool(acc) and all(acc) and rng.random() < audit}[policy]


def queue(store, policy="all", limit=None, seed=0):
    rng, out = random.Random(seed), []
    for i in store.ids():
        e = store.get(i)
        if e["human_status"] == "not_reviewed" and e["retry_history"] and selected(e, policy, rng):
            out.append({"id": i, "request": e["request"], "tools": [{"name": t["function"]["name"], "description": t["function"]["description"][:200], "parameters": t["function"]["parameters"]} for t in e["candidate_tools"]],
                        "initial_call": e["initial_tool"] and {"name": e["initial_tool"], "arguments": e["initial_parameters"]}, "initial_result": e["initial_result"],
                        "retry_call": e["corrected_tool"] and {"name": e["corrected_tool"], "arguments": e["corrected_parameters"]}, "retry_result": e["corrected_result"], "diagnosis": e["diagnosis"],
                        "automated": {r: {"accepted": bool(c["accepted"]), "checker": c["checker"]} for r, c in latest(e).items()}})
    rng.shuffle(out)
    return out[:limit] if limit else out


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Review of tool-call corrections</title>
<style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui;max-width:60rem;margin:0 auto;padding:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid #8886;border-radius:6px;padding:.6rem;margin:.3rem 0}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(18rem,1fr));gap:1rem}h2{font-size:1rem;margin:1rem 0 .2rem}label{display:block;margin:.5rem 0}input[type=text],textarea,select{width:100%;font:inherit;box-sizing:border-box}
fieldset{border:1px solid #8886;border-radius:6px}fieldset label{display:inline-block;margin-right:1.2rem}button{font:inherit;padding:.4rem .9rem;margin:.5rem .5rem .5rem 0}.req{font-size:1.15rem}#err{color:#c33}</style>
<h1>Review of tool-call corrections</h1><p>Judge whether the <b>second</b> call is the right next step for the request. Saved answers stay in this browser until you save the file.</p>
<label>Your name or initials (required)<input type="text" id="who"></label><p id="pos" aria-live="polite"></p><main id="m"></main>
<button id="prev">Previous</button><button id="next">Next</button><button id="save">Save feedback file</button><p id="err" role="alert"></p>
<script id="d" type="application/json">__DATA__</script><script>
const Q=JSON.parse(document.getElementById('d').textContent),K='review:__KEY__',A=JSON.parse(localStorage.getItem(K)||'{}');let n=0;const $=i=>document.getElementById(i),J=x=>x==null?'(no tool call)':JSON.stringify(x,null,1);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const res=r=>r?(r.error?'ERROR: '+r.error:r.text?'Reply: '+r.text:r.result):'';
function keep(){localStorage.setItem(K,JSON.stringify(A));localStorage.setItem(K+':who',$('who').value)}
function show(){const q=Q[n],a=A[q.id]||{};$('pos').textContent=`Case ${n+1} of ${Q.length}. Judged: ${Object.values(A).filter(x=>x.verdict).length}.`;
$('m').innerHTML=`<h2>Request</h2><pre class="req">${esc(q.request)}</pre><div class="two"><div><h2>First call</h2><pre>${esc(J(q.initial_call))}</pre><h2>Result</h2><pre>${esc(res(q.initial_result))}</pre></div>
<div><h2>Second call (judge this one)</h2><pre>${esc(J(q.retry_call))}</pre><h2>Result</h2><pre>${esc(res(q.retry_result))}</pre></div></div><h2>Agent's diagnosis</h2><pre>${esc(q.diagnosis||'none')}</pre>
<details><summary>Available tools (${q.tools.length})</summary><pre>${esc(q.tools.map(t=>t.name+': '+t.description+'\\n  '+JSON.stringify(t.parameters.properties)).join('\\n\\n'))}</pre></details>
<fieldset><legend>Verdict</legend>${[['positive','Right'],['partial','Partly right'],['negative','Wrong'],['uncertain','Cannot tell']].map(([v,l])=>`<label><input type="radio" name="v" value="${v}" ${a.verdict==v?'checked':''}> ${l}</label>`).join('')}</fieldset>
<p id="auto">${a.verdict?auto(q):'The automated decision appears after you choose a verdict.'}</p>
<label>Right tool, if different<select id="t"><option value=""></option>${q.tools.map(t=>`<option ${a.tool==t.name?'selected':''}>${esc(t.name)}</option>`).join('')}</select></label>
<label>Right parameters, if different (JSON)<textarea id="p" rows="3">${esc(a.parameters_text)}</textarea></label><label>Cause of the first failure, if the diagnosis is wrong<input type="text" id="g" value="${esc(a.diagnosis)}"></label>
<label>Final outcome<input type="text" id="o" value="${esc(a.outcome)}"></label><label>Comment<input type="text" id="c" value="${esc(a.comment)}"></label>`;
document.querySelectorAll('input[name=v]').forEach(x=>x.onchange=()=>{put();$('auto').textContent=auto(q)});['t','p','g','o','c'].forEach(i=>$(i).onchange=put)}
const auto=q=>'Automated: '+Object.entries(q.automated).map(([r,c])=>`${r} (${c.checker}) ${c.accepted?'accepts':'does not accept'}`).join('; ');
function put(){const v=document.querySelector('input[name=v]:checked');A[Q[n].id]={verdict:v?v.value:null,tool:$('t').value||null,parameters_text:$('p').value,diagnosis:$('g').value||null,outcome:$('o').value||null,comment:$('c').value||null};keep()}
$('who').value=localStorage.getItem(K+':who')||'';$('who').onchange=keep;$('prev').onclick=()=>{n=Math.max(0,n-1);show()};$('next').onclick=()=>{n=Math.min(Q.length-1,n+1);show()};
$('save').onclick=()=>{$('err').textContent='';const who=$('who').value.trim();if(!who){$('err').textContent='Enter your name or initials first.';return}const F=[];for(const q of Q){const a=A[q.id];if(!a||!a.verdict)continue;let p=null;
if(a.parameters_text&&a.parameters_text.trim()){try{p=JSON.parse(a.parameters_text)}catch(e){$('err').textContent='Case '+(Q.indexOf(q)+1)+': the parameters are not valid JSON.';return}}F.push({id:q.id,verdict:a.verdict,tool:a.tool,parameters:p,diagnosis:a.diagnosis,outcome:a.outcome,comment:a.comment})}
const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([JSON.stringify({reviewer:who,simulated:false,feedback:F},null,1)],{type:'application/json'}));l.download='feedback.json';l.click()};
if(Q.length)show();else $('m').textContent='Nothing to review.';</script></html>"""


def page(rows, key):
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    return PAGE.replace("__KEY__", html.escape(key)).replace("__DATA__", data)


def load_feedback(store, path):
    f = json.loads(Path(path).read_text())
    for r in f["feedback"]:
        store.add_feedback(r["id"], f["reviewer"], r["verdict"], simulated=bool(f.get("simulated")), tool=r.get("tool"), parameters=r.get("parameters"), diagnosis=r.get("diagnosis"), outcome=r.get("outcome"), comment=r.get("comment"))
    return len(f["feedback"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["queue", "import"])
    ap.add_argument("store")
    ap.add_argument("file")
    ap.add_argument("--policy", default="all")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    s = Store(a.store)
    if a.cmd == "queue":
        q = queue(s, a.policy, a.limit, a.seed)
        Path(a.file).write_text(page(q, Path(a.file).stem))
        print(len(q), "cases ->", a.file)
    else:
        print(load_feedback(s, a.file), "verdicts stored;", s.counts())
