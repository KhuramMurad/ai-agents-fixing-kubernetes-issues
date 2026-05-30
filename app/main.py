import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv

from app.models import DiagnoseRequest, DiagnoseResponse
from app.graph import agent

load_dotenv()

app = FastAPI(title="Kubernetes Diagnostics Agent")

PAGE_HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>K8s Diagnostics</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;background:#f5f7fb;display:flex;justify-content:center;padding:40px 16px}
.card{max-width:720px;width:100%;background:#fff;border-radius:12px;box-shadow:0 2px 12px rgba(0,0,0,.08);padding:32px}
h1{font-size:22px;margin-bottom:4px}
.subtitle{color:#666;font-size:14px;margin-bottom:20px}
.tabs{display:flex;gap:0;margin-bottom:20px;border-bottom:2px solid #e5e7eb}
.tab{padding:10px 20px;cursor:pointer;border:none;background:none;font-size:14px;font-weight:600;color:#888;border-bottom:2px solid transparent;margin-bottom:-2px}
.tab.active{color:#6366f1;border-bottom-color:#6366f1}
.tab-content{display:none}
.tab-content.active{display:block}
textarea{resize:vertical;padding:12px;border:1px solid #d0d5dd;border-radius:8px;font-size:15px;font-family:monospace;min-height:100px;width:100%}
textarea:focus{outline:none;border-color:#6366f1;box-shadow:0 0 0 3px rgba(99,102,241,.15)}
input[type=text]{width:100%;padding:10px 12px;border:1px solid #d0d5dd;border-radius:8px;font-size:14px;font-family:monospace}
input[type=text]:focus{outline:none;border-color:#6366f1;box-shadow:0 0 0 3px rgba(99,102,241,.15)}
label{display:block;font-size:13px;font-weight:600;color:#444;margin-bottom:4px;margin-top:12px}
button{padding:10px 20px;background:#6366f1;color:#fff;border:none;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;margin-top:12px}
button:hover{background:#4f46e5}
button:disabled{opacity:.6;cursor:not-allowed}
#result{margin-top:20px;padding:16px;border-radius:8px;display:none}
#result.show{display:block}
#result.success{background:#f0fdf4;border:1px solid #bbf7d0;color:#166534}
#result.error{background:#fef2f2;border:1px solid #fecaca;color:#991b1b}
#result .field{margin-bottom:12px}
#result .field-label{font-size:12px;font-weight:700;text-transform:uppercase;color:#555;margin-bottom:2px}
#result .field-value{white-space:pre-wrap;line-height:1.6;font-size:14px}
.badge{display:inline-block;padding:2px 10px;border-radius:99px;font-size:12px;font-weight:700;text-transform:uppercase}
.badge.critical{background:#fef2f2;color:#991b1b;border:1px solid #fecaca}
.badge.high{background:#fff7ed;color:#9a3412;border:1px solid #fed7aa}
.badge.medium{background:#fefce8;color:#854d0e;border:1px solid #fef08a}
.badge.low{background:#f0fdf4;color:#166534;border:1px solid #bbf7d0}
.spinner{display:inline-block;width:16px;height:16px;border:2px solid #fff;border-top-color:transparent;border-radius:50%;animation:spin .6s linear infinite;vertical-align:middle;margin-right:6px}
@keyframes spin{to{transform:rotate(360deg)}}
.footer{margin-top:24px;font-size:13px;color:#999}
.footer a{color:#6366f1;text-decoration:none}
.hint{font-size:12px;color:#888;margin-top:4px}
</style>
</head>
<body>
<div class="card">
<h1>K8s Diagnostics</h1>
<p class="subtitle">Diagnose Kubernetes issues from live cluster data or pasted kubectl output.</p>
<div class="tabs">
<button class="tab active" data-tab="live">Live Cluster</button>
<button class="tab" data-tab="pasted">Paste Output</button>
</div>
<form id="form">
<div id="live-tab" class="tab-content active">
<label for="kubeconfig">Kubeconfig path (optional)</label>
<input type="text" id="kubeconfig" placeholder="/home/user/.kube/config" />
<p class="hint">Leave empty to use default kubeconfig.</p>
</div>
<div id="pasted-tab" class="tab-content">
<label for="pasted_output">Paste kubectl output</label>
<textarea id="pasted_output" rows="8" placeholder="Paste output from kubectl get pods, kubectl describe pod, kubectl get events, etc."></textarea>
</div>
<button type="submit" id="submitBtn">Diagnose</button>
</form>
<div id="result"></div>
<div class="footer"><a href="/health" target="_blank">Health</a> &middot; <a href="/docs" target="_blank">API Docs</a></div>
</div>
<script>
const form=document.getElementById('form'),submitBtn=document.getElementById('submitBtn'),result=document.getElementById('result');
const tabs=document.querySelectorAll('.tab'),tabContents=document.querySelectorAll('.tab-content');
tabs.forEach(t=>{t.addEventListener('click',()=>{tabs.forEach(x=>x.classList.remove('active'));tabContents.forEach(x=>x.classList.remove('active'));
document.getElementById(t.dataset.tab+'-tab').classList.add('active');t.classList.add('active')})});
form.addEventListener('submit',async e=>{e.preventDefault();
const activeTab=document.querySelector('.tab.active').dataset.tab;
submitBtn.disabled=!0;submitBtn.innerHTML='<span class="spinner"></span> Diagnosing...';result.className='';result.innerHTML='';
try{const body={mode:activeTab};
if(activeTab==='live'){const kc=document.getElementById('kubeconfig').value.trim();if(kc)body.kubeconfig=kc}
else{body.pasted_output=document.getElementById('pasted_output').value}
const r=await fetch('/diagnose',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const d=await r.json();
if(r.ok){const severityClass=d.severity||'medium';
result.className='show success';
result.innerHTML='<div class="field"><div class="field-label">Root Cause</div><div class="field-value">'+d.root_cause+'</div></div>'+
'<div class="field"><div class="field-label">Remediation</div><div class="field-value">'+d.remediation+'</div></div>'+
'<div class="field"><div class="field-label">Severity</div><div class="badge '+severityClass+'">'+d.severity+'</div></div>'+
'<div class="field"><div class="field-label">Context Used</div><div class="field-value">'+d.context_used+'</div></div>'}
else{result.className='show error';result.innerHTML='<div>Error: '+(d.detail||'Unknown error')+'</div>'}}
catch(e){result.className='show error';result.innerHTML='<div>Network error</div>'}
finally{submitBtn.disabled=!1;submitBtn.textContent='Diagnose'}})
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def root():
    return PAGE_HTML


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/diagnose")
def diagnose(req: DiagnoseRequest) -> DiagnoseResponse:
    result = agent.invoke({
        "mode": req.mode,
        "kubeconfig": req.kubeconfig,
        "pasted_output": req.pasted_output,
        "diagnostic_data": "",
        "context": "",
        "root_cause": "",
        "remediation": "",
        "severity": "medium",
    })
    return DiagnoseResponse(
        root_cause=result.get("root_cause", "Could not determine root cause."),
        remediation=result.get("remediation", "No remediation available."),
        severity=result.get("severity", "medium"),
        context_used=bool(result.get("context", "")),
    )
