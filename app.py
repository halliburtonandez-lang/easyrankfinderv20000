# SEO V10 - Andez Halliburton
from flask import Flask, request, render_template_string
import requests
from bs4 import BeautifulSoup
import re
from collections import Counter

app = Flask(__name__)

HTML = """
<h1>SEO V10 - Andez</h1>
<form method="POST">
  Website URL: <input name="url" style="width:400px" placeholder="https://example.com">
  <button>Analyze</button>
</form>
{% if result %}
<hr>
<h2>Results for {{ url }}</h2>
<p><b>Title:</b> {{ result.title }}</p>
<p><b>Description:</b> {{ result.desc }}</p>
<p><b>H1:</b> {{ result.h1 }}</p>
<p><b>Word Count:</b> {{ result.words }}</p>
<p><b>Top Keywords:</b> {{ result.keywords }}</p>
<p><b>Score:</b> {{ result.score }}/100</p>
{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    url = ""
    if request.method == "POST":
        url = request.form.get("url", "")
        try:
            r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(r.text, "html.parser")
            title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"
            desc_tag = soup.find("meta", attrs={"name": "description"})
            desc = desc_tag.get("content", "No Description") if desc_tag else "No Description"
            h1_tag = soup.find("h1")
            h1 = h1_tag.get_text(strip=True) if h1_tag else "No H1"
            text = soup.get_text(" ", strip=True).lower()
            words = text.split()
            stop = set("the and a an of to in is are for on with you your this that it as at be by from or".split())
            clean = [re.sub(r'[^a-z]', '', w) for w in words]
            clean = [w for w in clean if len(w) > 3 and w not in stop]
            top = Counter(clean).most_common(10)
            keywords = ", ".join([w for w, c in top])
            score = 0
            if title != "No Title": score += 30
            if desc != "No Description": score += 30
            if h1 != "No H1": score += 20
            if len(words) > 300: score += 20
            result = {"title": title, "desc": desc, "h1": h1, "words": len(words), "keywords": keywords, "score": score}
        except Exception as e:
            result = {"title": f"Error: {e}", "desc": "", "h1": "", "words": 0, "keywords": "", "score": 0}
    return render_template_string(HTML, result=result, url=url)

if __name__ == "__main__":
    app.run(debug=True, port=5000)