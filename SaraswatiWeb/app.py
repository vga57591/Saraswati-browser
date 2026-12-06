import os
import urllib.request
import urllib.parse
import json
from flask import Flask, request, render_template_string
from ddgs import DDGS

web_app = Flask(__name__)

HOME_HTML = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Saraswati Search</title>
<style>
body { font-family: 'Segoe UI', Arial, sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 90vh; background: #fff; color: #202124; margin: 0; padding: 20px; box-sizing: border-box; }
.emblem { font-size: 54px; margin-bottom: 8px; }
h1 { font-size: clamp(44px, 8vw, 68px); color: #b45309; margin: 0 0 10px 0; font-weight: 600; }
p { color: #5f6368; font-size: 16px; margin: 0 0 32px 0; text-align: center; }
form { display: flex; width: 100%; max-width: 650px; box-shadow: 0 2px 8px rgba(32,33,36,0.18); border-radius: 28px; }
input { flex: 1; min-width: 0; padding: 15px 22px; font-size: 16px; border: 1px solid #dfe1e5; border-right: none; border-radius: 28px 0 0 28px; outline: none; }
button { padding: 15px 26px; font-size: 16px; font-weight: 600; background: #d97706; color: #fff; border: 1px solid #d97706; border-radius: 0 28px 28px 0; cursor: pointer; }
.shortcuts { display: flex; gap: 14px; margin-top: 34px; flex-wrap: wrap; justify-content: center; }
.shortcut { text-decoration: none; background: #f8f9fa; color: #3c4043; padding: 10px 18px; border-radius: 8px; font-size: 14px; border: 1px solid #e5e7eb; }
</style></head>
<body>
<div class="emblem">🪷</div>
<h1>Saraswati</h1>
<p>Knowledge &amp; Web Search</p>
<form action="/search" method="GET"><input type="text" name="q" placeholder="Search Saraswati..." required autofocus><button type="submit">Search</button></form>
<div class="shortcuts">
<a class="shortcut" href="https://wikipedia.org">Wikipedia</a>
<a class="shortcut" href="https://youtube.com">YouTube</a>
<a class="shortcut" href="https://ncert.nic.in">NCERT Books</a>
<a class="shortcut" href="https://khanacademy.org">Khan Academy</a>
<a class="shortcut" href="/search?q=India+latest+news&amp;tab=news">India News</a>
</div>
</body></html>"""

RESULTS_HTML = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{{ query }} - Saraswati</title>
<style>
body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; background: #fff; color: #202124; }
.header { background: #fff; border-bottom: 1px solid #ebebeb; padding: 18px 24px 0 24px; position: sticky; top: 0; }
.top-row { display: flex; align-items: center; gap: 20px; flex-wrap: wrap; }
.logo { font-size: 26px; font-weight: bold; color: #b45309; text-decoration: none; white-space: nowrap; }
form { display: flex; flex: 1; min-width: 260px; max-width: 680px; box-shadow: 0 2px 6px rgba(32,33,36,0.14); border-radius: 26px; }
input { flex: 1; min-width: 0; padding: 11px 20px; font-size: 16px; border: 1px solid #dfe1e5; border-right: none; border-radius: 26px 0 0 26px; outline: none; }
button { padding: 11px 22px; background: #d97706; color: #fff; font-weight: 600; font-size: 15px; border: 1px solid #d97706; border-radius: 0 26px 26px 0; cursor: pointer; }
.tabs { display: flex; gap: 32px; margin-top: 16px; padding-left: min(175px, 4vw); overflow-x: auto; }
.tab { text-decoration: none; color: #5f6368; font-weight: 500; font-size: 15px; padding: 0 6px 12px 6px; border-bottom: 3px solid transparent; white-space: nowrap; }
.tab.active { color: #d97706; border-bottom-color: #d97706; font-weight: 600; }
.container { max-width: 740px; padding: 26px 24px 80px min(175px, 4vw); }
.summary { background: #f8f9fa; border-left: 4px solid #d97706; padding: 18px 22px; border-radius: 10px; margin-bottom: 34px; line-height: 1.65; font-size: 15px; }
.result { margin-bottom: 34px; }
.url { font-size: 13px; color: #006621; margin-bottom: 5px; word-break: break-all; }
.title { font-size: 20px; color: #1a0dab; text-decoration: none; font-weight: 500; display: inline-block; margin-bottom: 6px; }
.title:hover { text-decoration: underline; }
.snippet { font-size: 14.5px; color: #4d5156; line-height: 1.65; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 18px; max-width: 1100px; }
.card { background: #f8f9fa; border-radius: 12px; overflow: hidden; border: 1px solid #ebebeb; text-decoration: none; color: #202124; }
.card img { width: 100%; height: 155px; object-fit: cover; display: block; }
.card div { padding: 10px 12px; font-size: 13px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style></head>
<body>
<div class="header">
<div class="top-row"><a class="logo" href="/">🪷 Saraswati</a>
<form action="/search" method="GET"><input type="text" name="q" value="{{ query }}" required><input type="hidden" name="tab" value="{{ tab }}"><button type="submit">Search</button></form>
</div>
<div class="tabs">
<a class="tab {{ 'active' if tab == 'all' else '' }}" href="/search?q={{ query }}&amp;tab=all">All</a>
<a class="tab {{ 'active' if tab == 'images' else '' }}" href="/search?q={{ query }}&amp;tab=images">Images</a>
<a class="tab {{ 'active' if tab == 'videos' else '' }}" href="/search?q={{ query }}&amp;tab=videos">Videos</a>
<a class="tab {{ 'active' if tab == 'news' else '' }}" href="/search?q={{ query }}&amp;tab=news">News</a>
</div></div>
<div class="container">
{% if summary and tab == 'all' %}<div class="summary"><b>SARASWATI QUICK SUMMARY</b><br><br>{{ summary }}</div>{% endif %}
{% if tab == 'images' %}<div class="grid">{% for i in results %}<a class="card" href="{{ i.url }}"><img src="{{ i.thumbnail }}"><div>{{ i.title }}</div></a>{% endfor %}</div>
{% elif tab == 'videos' %}{% for i in results %}<div class="result"><div class="url">{{ i.publisher }} • {{ i.duration }}</div><a class="title" href="{{ i.content }}">{{ i.title }}</a><div class="snippet">{{ i.description }}</div></div>{% endfor %}
{% elif tab == 'news' %}{% for i in results %}<div class="result"><div class="url">{{ i.source }} • {{ i.date }}</div><a class="title" href="{{ i.url }}">{{ i.title }}</a><div class="snippet">{{ i.body }}</div></div>{% endfor %}
{% else %}{% for i in results %}<div class="result"><div class="url">{{ i.href }}</div><a class="title" href="{{ i.href }}">{{ i.title }}</a><div class="snippet">{{ i.body }}</div></div>{% endfor %}
{% endif %}
{% if not results %}<p>No results found for "{{ query }}". Try clicking Search again.</p>{% endif %}
</div></body></html>"""

def wiki_fallback(q):
    try:
        u = f"https://wikipedia.org{urllib.parse.quote(q)}&format=json"
        req = urllib.request.Request(u, headers={"User-Agent": "SaraswatiSearch/1.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=5).read().decode())
        out = []
        for item in data.get("query", {}).get("search", [])[:10]:
            clean = item["snippet"].replace('<span class="searchmatch">', "").replace("</span>", "")
            out.append({"title": item["title"], "href": f"https://wikipedia.org{urllib.parse.quote(item['title'])}", "body": clean})
        return out
    except Exception:
        return []

@web_app.route("/")
def home():
    return render_template_string(HOME_HTML)

@web_app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    tab = request.args.get("tab", "all")
    results, summary = [], ""
    if q:
        try:
            with DDGS() as d:
                if tab == "images":
                    results = list(d.images(q, region="in-en", max_results=16))
                elif tab == "videos":
                    results = list(d.videos(q, region="in-en", max_results=10))
                elif tab == "news":
                    results = list(d.news(q, region="in-en", max_results=10))
                else:
                    results = list(d.text(q, region="in-en", max_results=12))
        except Exception:
            pass
        if not results and tab == "all":
            results = wiki_fallback(q)
        if results and tab == "all":
            summary = results[0].get("body", "")
    return render_template_string(RESULTS_HTML, query=q, tab=tab, results=results, summary=summary)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port)