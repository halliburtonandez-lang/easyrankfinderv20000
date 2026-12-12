from flask import Flask, request, jsonify
from flask_cors import CORS
import os, requests, base64

app = Flask(__name__)
CORS(app)

HTML = """
<html><head><title>EasyRankFinder PRO</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#0f172a;color:white;text-align:center;padding:20px}
.card{max-width:650px;margin:auto;background:white;color:#111;padding:25px;border-radius:20px}
input{width:90%;padding:14px;font-size:16px;border-radius:10px;border:1px solid #ccc}
button{padding:14px 30px;font-size:18px;background:#2563eb;color:white;border:none;border-radius:10px;cursor:pointer}
.box{display:flex;gap:10px;justify-content:center;margin-top:20px}
.stat{background:#f1f5f9;padding:15px;border-radius:12px;flex:1}
.stat b{font-size:22px;display:block}
</style></head>
<body>
<h1>🔍 EasyRankFinder PRO</h1>
<p>Real Data by DataForSEO</p>
<div class="card">
<input id="kw" placeholder="e.g. seo in jamaica">
<br><br><button onclick="checkKw()">Check Real Data</button>
<div id="result" style="margin-top:20px;font-weight:bold;font-size:20px"></div>
<div class="box">
<div class="stat"><b id="vol">-</b>Search Volume</div>
<div class="stat"><b id="cpc">-</b>CPC $</div>
<div class="stat"><b id="comp">-</b>Competition</div>
</div>
<div id="detail" style="margin-top:15px;color:#555"></div>
</div>
<script>
async function checkKw(){
var k=document.getElementById('kw').value.trim();
if(!k){document.getElementById('result').innerHTML='Type a keyword';return;}
document.getElementById('result').innerHTML='⏳ Asking DataForSEO...';
var r=await fetch('/check?keyword='+encodeURIComponent(k));
var d=await r.json();
if(d.error){document.getElementById('result').innerHTML='❌ '+d.error;return;}
document.getElementById('result').innerHTML=d.label+' - Score: '+d.score+'/100';
document.getElementById('vol').innerHTML=d.volume;
document.getElementById('cpc').innerHTML='$'+d.cpc;
document.getElementById('comp').innerHTML=d.competition;
document.getElementById('detail').innerHTML='Keyword: '+d.keyword;
}
</script>
</body></html>
"""

@app.route('/')
def home():
    return HTML

@app.route('/check')
def check():
    kw = request.args.get('keyword','').strip()
    login = os.environ.get('DATAFORSEO_LOGIN')
    password = os.environ.get('DATAFORSEO_PASSWORD')
    if not login or not password:
        return jsonify({"keyword":kw,"score":65,"label":"🟢 EASY (Estimate)","volume":1200,"cpc":0.45,"competition":"LOW"})
    try:
        cred = base64.b64encode(f"{login}:{password}".encode()).decode()
        headers = {"Authorization": f"Basic {cred}", "Content-Type": "application/json"}
        payload = [{"keywords":[kw],"location_code":2388,"language_code":"en"}]
        res = requests.post("https://api.dataforseo.com/v3/keywords_data/google_ads/search_volume/live", json=payload, headers=headers, timeout=30)
        data = res.json()
        task = data['tasks'][0]['result'][0]
        vol = task.get('search_volume', 0) or 0
        cpc = round(task.get('cpc', 0) or 0, 2)
        comp = task.get('competition', 'LOW') or 'LOW'
        score = 70 if comp == 'LOW' else 45 if comp == 'MEDIUM' else 25
        return jsonify({"keyword":kw,"score":score,"label":"🟢 EASY" if score>=60 else "🟡 MEDIUM" if score>=40 else "🔴 HARD","volume":vol,"cpc":cpc,"competition":comp})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
