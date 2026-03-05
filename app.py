import requests
import os
import base64
from flask import Flask, request, jsonify, send_file, Response

app = Flask(__name__)

WORDLIST_PATH = os.path.join(os.path.dirname(__file__), 'wordlist.txt')

def is_internal(req):
    return req.remote_addr in ('127.0.0.1', '::1')

CONGRATS = "🎉 Congratulation you pass exam!"


@app.route('/', methods=['GET'])
def index():
    html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LinkScope — URL Content Inspector</title>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,400;0,600;0,700;1,400&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --ink:      #1a1a2e;
    --ink2:     #3d3d5c;
    --muted:    #8888a8;
    --line:     #e4e4f0;
    --bg:       #f8f8fc;
    --surface:  #ffffff;
    --accent:   #4f46e5;
    --accent2:  #7c3aed;
    --success:  #059669;
    --danger:   #dc2626;
    --warn:     #d97706;
    --radius:   10px;
  }
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'DM Sans', sans-serif;
    background: var(--bg);
    color: var(--ink);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  /* ── NAV ── */
  nav {
    background: var(--surface);
    border-bottom: 1px solid var(--line);
    padding: 0 40px;
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  }

  .logo {
    font-family: 'Fraunces', serif;
    font-size: 20px;
    font-weight: 700;
    color: var(--accent);
    text-decoration: none;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .logo-icon {
    width: 28px; height: 28px;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    border-radius: 7px;
    display: flex; align-items: center; justify-content: center;
    color: white; font-size: 14px;
  }

  .nav-links {
    display: flex;
    align-items: center;
    gap: 32px;
    list-style: none;
  }

  .nav-links a {
    color: var(--ink2);
    text-decoration: none;
    font-size: 14px;
    font-weight: 500;
    transition: color 0.15s;
  }
  .nav-links a:hover { color: var(--accent); }

  .nav-badge {
    background: var(--accent);
    color: white;
    font-size: 11px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 20px;
    margin-left: 6px;
    vertical-align: middle;
  }

  /* ── HERO ── */
  .hero {
    padding: 64px 40px 48px;
    text-align: center;
    max-width: 720px;
    margin: 0 auto;
    width: 100%;
  }

  .hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(79,70,229,0.08);
    color: var(--accent);
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 20px;
    margin-bottom: 20px;
    border: 1px solid rgba(79,70,229,0.15);
  }

  h1 {
    font-family: 'Fraunces', serif;
    font-size: clamp(32px, 5vw, 52px);
    font-weight: 700;
    line-height: 1.15;
    color: var(--ink);
    margin-bottom: 16px;
  }

  h1 em {
    font-style: italic;
    color: var(--accent);
  }

  .hero-sub {
    font-size: 16px;
    color: var(--muted);
    line-height: 1.7;
    max-width: 480px;
    margin: 0 auto 36px;
    font-weight: 400;
  }

  /* ── FETCH FORM ── */
  .fetch-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 28px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.06), 0 1px 4px rgba(0,0,0,0.04);
    margin-bottom: 24px;
  }

  .input-row {
    display: flex;
    gap: 10px;
    align-items: stretch;
  }

  .url-input {
    flex: 1;
    height: 48px;
    border: 1.5px solid var(--line);
    border-radius: var(--radius);
    padding: 0 16px;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    color: var(--ink);
    background: var(--bg);
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;
  }
  .url-input::placeholder { color: var(--muted); }
  .url-input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(79,70,229,0.1);
    background: white;
  }

  .btn-fetch {
    height: 48px;
    padding: 0 24px;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    color: white;
    border: none;
    border-radius: var(--radius);
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.15s, transform 0.1s, box-shadow 0.15s;
    white-space: nowrap;
    box-shadow: 0 2px 8px rgba(79,70,229,0.3);
  }
  .btn-fetch:hover { opacity: 0.92; box-shadow: 0 4px 16px rgba(79,70,229,0.4); }
  .btn-fetch:active { transform: scale(0.98); }
  .btn-fetch:disabled { opacity: 0.5; cursor: not-allowed; }

  .fetch-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 14px;
  }

  .fetch-note {
    font-size: 12px;
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 5px;
  }

  /* ── RESULT ── */
  #result-wrap {
    display: none;
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 4px 24px rgba(0,0,0,0.06);
    margin-bottom: 24px;
    animation: slideIn 0.25s ease;
  }
  @keyframes slideIn { from{opacity:0;transform:translateY(8px)} to{opacity:1;transform:translateY(0)} }

  .result-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 20px;
    background: var(--bg);
    border-bottom: 1px solid var(--line);
  }

  .result-title {
    font-size: 12px;
    font-weight: 600;
    color: var(--muted);
    letter-spacing: 0.5px;
    text-transform: uppercase;
  }

  .status-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 20px;
  }
  .status-chip.ok  { background: rgba(5,150,105,0.1); color: var(--success); }
  .status-chip.err { background: rgba(220,38,38,0.1); color: var(--danger); }
  .status-chip.warn{ background: rgba(217,119,6,0.1);  color: var(--warn); }

  .status-dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }

  .result-body {
    padding: 20px;
    font-family: 'DM Mono', 'Courier New', monospace;
    font-size: 13px;
    line-height: 1.7;
    color: var(--ink2);
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 400px;
    overflow-y: auto;
    background: white;
  }

  /* loading spinner */
  .spinner {
    display: none;
    width: 18px; height: 18px;
    border: 2px solid rgba(255,255,255,0.4);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    margin-right: 6px;
  }
  @keyframes spin { to{transform:rotate(360deg)} }

  /* ── FEATURES ROW ── */
  .features {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    max-width: 720px;
    margin: 0 auto 64px;
    padding: 0 40px;
  }

  .feature-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    padding: 20px;
  }

  .feature-icon {
    font-size: 22px;
    margin-bottom: 10px;
  }

  .feature-title {
    font-size: 14px;
    font-weight: 600;
    color: var(--ink);
    margin-bottom: 6px;
  }

  .feature-desc {
    font-size: 13px;
    color: var(--muted);
    line-height: 1.6;
  }

  /* ── FOOTER ── */
  footer {
    margin-top: auto;
    border-top: 1px solid var(--line);
    padding: 28px 40px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;
    background: var(--surface);
  }

  .footer-left {
    display: flex;
    align-items: center;
    gap: 24px;
  }

  .footer-logo {
    font-family: 'Fraunces', serif;
    font-weight: 600;
    font-size: 15px;
    color: var(--ink2);
  }

  .footer-links {
    display: flex;
    gap: 20px;
    list-style: none;
  }

  .footer-links a {
    font-size: 13px;
    color: var(--muted);
    text-decoration: none;
    transition: color 0.15s;
  }
  .footer-links a:hover { color: var(--accent); }

  .footer-right {
    font-size: 12px;
    color: var(--muted);
  }

  .lab-notice {
    background: rgba(79,70,229,0.06);
    border: 1px solid rgba(79,70,229,0.15);
    border-radius: 8px;
    padding: 10px 16px;
    font-size: 12px;
    color: var(--ink2);
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .lab-notice strong { color: var(--accent); }

  /* Scrollbar */
  .result-body::-webkit-scrollbar { width: 6px; }
  .result-body::-webkit-scrollbar-track { background: transparent; }
  .result-body::-webkit-scrollbar-thumb { background: var(--line); border-radius: 3px; }

  @media (max-width: 640px) {
    nav { padding: 0 20px; }
    .hero { padding: 40px 20px 32px; }
    .features { grid-template-columns: 1fr; padding: 0 20px; }
    .input-row { flex-direction: column; }
    .btn-fetch { width: 100%; }
    footer { padding: 24px 20px; flex-direction: column; align-items: flex-start; }
  }
</style>
</head>
<body>

<!-- NAV -->
<nav>
  <a href="/" class="logo">
    <div class="logo-icon">⟲</div>
    LinkScope
  </a>
  <ul class="nav-links">
    <li><a href="#">Docs</a></li>
    <li><a href="#">API</a></li>
    <li><a href="/resources">Resources <span class="nav-badge">NEW</span></a></li>
  </ul>
</nav>

<!-- MAIN -->
<main style="flex:1">
  <div class="hero">
    <div class="hero-eyebrow">⚡ URL Content Inspector</div>
    <h1>Inspect any URL,<br><em>instantly</em></h1>
    <p class="hero-sub">
      Paste a URL and LinkScope will fetch its content on your behalf —
      headers, body, status codes and more.
    </p>

    <!-- FETCH CARD -->
    <div class="fetch-card">
      <div class="input-row">
        <input
          class="url-input"
          id="urlInput"
          type="text"
          placeholder="https://example.com"
          autocomplete="off"
          spellcheck="false"
        />
        <button class="btn-fetch" id="fetchBtn" onclick="doFetch()">
          <span class="spinner" id="spinner"></span>
          <span id="btnText">Inspect URL</span>
        </button>
      </div>
      <div class="fetch-footer">
        <span class="fetch-note">🔒 Requests are proxied through our servers</span>
      </div>
    </div>

    <!-- RESULT -->
    <div id="result-wrap">
      <div class="result-header">
        <span class="result-title">Response</span>
        <span class="status-chip" id="statusChip">
          <span class="status-dot"></span>
          <span id="statusText">—</span>
        </span>
      </div>
      <div class="result-body" id="resultBody"></div>
    </div>
  </div>

  <!-- FEATURES -->
  <div class="features">
    <div class="feature-card">
      <div class="feature-icon">🌐</div>
      <div class="feature-title">Any URL</div>
      <div class="feature-desc">Fetch content from any publicly accessible web address.</div>
    </div>
    <div class="feature-card">
      <div class="feature-icon">⚡</div>
      <div class="feature-title">Instant Results</div>
      <div class="feature-desc">Get the raw server response in milliseconds, no waiting.</div>
    </div>
    <div class="feature-card">
      <div class="feature-icon">📋</div>
      <div class="feature-title">Full Response</div>
      <div class="feature-desc">See status codes, headers context, and complete body content.</div>
    </div>
  </div>
</main>

<!-- FOOTER -->
<footer>
  <div class="footer-left">
    <span class="footer-logo">LinkScope</span>
    <ul class="footer-links">
      <li><a href="#">Privacy</a></li>
      <li><a href="#">Terms</a></li>
      <li><a href="/resources">Developer Resources</a></li>
    </ul>
  </div>
  <div class="footer-right">
    <div class="lab-notice">
      🧪 <strong>SSRF Lab</strong> — ทดสอบด้วย Burp Suite หรือ curl
    </div>
  </div>
</footer>

<script>
  const input = document.getElementById('urlInput');

  input.addEventListener('keydown', e => {
    if (e.key === 'Enter') doFetch();
  });

  async function doFetch() {
    let url = input.value.trim();
    if (!url) { input.focus(); return; }

    // auto-prepend http:// if no scheme given
    if (!/^[a-zA-Z][a-zA-Z0-9+\-.]*:\/\//.test(url)) {
      url = 'http://' + url;
      input.value = url;
    }

    const btn     = document.getElementById('fetchBtn');
    const spinner = document.getElementById('spinner');
    const btnText = document.getElementById('btnText');
    const wrap    = document.getElementById('result-wrap');
    const body    = document.getElementById('resultBody');
    const chip    = document.getElementById('statusChip');
    const chipTxt = document.getElementById('statusText');

    btn.disabled = true;
    spinner.style.display = 'block';
    btnText.textContent   = 'Fetching…';
    wrap.style.display    = 'none';

    try {
      const res  = await fetch('/api/fetch', {
        method:  'POST',
        headers: {'Content-Type': 'application/json'},
        body:    JSON.stringify({url})
      });
      const data = await res.json();

      wrap.style.display = 'block';

      if (data.error) {
        chip.className  = 'status-chip err';
        chipTxt.textContent = 'Error';
        body.textContent    = data.error;
      } else {
        const sc = data.status;
        if (sc >= 200 && sc < 300) {
          chip.className  = 'status-chip ok';
          chipTxt.textContent = `${sc} OK`;
        } else if (sc >= 400 && sc < 500) {
          chip.className  = 'status-chip warn';
          chipTxt.textContent = `${sc}`;
        } else {
          chip.className  = 'status-chip err';
          chipTxt.textContent = `${sc}`;
        }

        if (data.type === 'image') {
          // render image directly
          body.innerHTML = '';
          const img = document.createElement('img');
          img.src   = `data:${data.content_type};base64,${data.data}`;
          img.style.cssText = 'max-width:100%;max-height:360px;display:block;margin:0 auto;border-radius:6px;';
          body.style.textAlign = 'center';
          body.appendChild(img);
        } else {
          body.style.textAlign = '';
          // pretty-print JSON if possible
          try {
            body.textContent = JSON.stringify(JSON.parse(data.body), null, 2);
          } catch {
            body.textContent = data.body;
          }
        }
      }
    } catch (err) {
      wrap.style.display  = 'block';
      chip.className      = 'status-chip err';
      chipTxt.textContent = 'Error';
      body.textContent    = String(err);
    } finally {
      btn.disabled = false;
      spinner.style.display = 'none';
      btnText.textContent   = 'Inspect URL';
    }
  }
</script>
</body>
</html>"""
    return Response(html, content_type='text/html')


@app.route('/resources', methods=['GET'])
def resources():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Developer Resources — LinkScope</title>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,400;0,600;0,700;1,400&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --ink:#1a1a2e;--ink2:#3d3d5c;--muted:#8888a8;--line:#e4e4f0;
    --bg:#f8f8fc;--surface:#ffffff;--accent:#4f46e5;--accent2:#7c3aed;
    --success:#059669;--radius:10px;
  }
  *,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
  body{font-family:'DM Sans',sans-serif;background:var(--bg);color:var(--ink);min-height:100vh;display:flex;flex-direction:column}
  nav{background:var(--surface);border-bottom:1px solid var(--line);padding:0 40px;height:60px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100;box-shadow:0 1px 3px rgba(0,0,0,0.04)}
  .logo{font-family:'Fraunces',serif;font-size:20px;font-weight:700;color:var(--accent);text-decoration:none;display:flex;align-items:center;gap:8px}
  .logo-icon{width:28px;height:28px;background:linear-gradient(135deg,var(--accent),var(--accent2));border-radius:7px;display:flex;align-items:center;justify-content:center;color:white;font-size:14px}
  .nav-links{display:flex;align-items:center;gap:32px;list-style:none}
  .nav-links a{color:var(--ink2);text-decoration:none;font-size:14px;font-weight:500;transition:color .15s}
  .nav-links a:hover,.nav-links a.active{color:var(--accent)}
  .nav-badge{background:var(--accent);color:white;font-size:11px;font-weight:600;padding:3px 8px;border-radius:20px;margin-left:6px}
  main{flex:1;max-width:760px;margin:0 auto;padding:56px 40px;width:100%}
  .page-title{font-family:'Fraunces',serif;font-size:36px;font-weight:700;margin-bottom:8px}
  .page-sub{color:var(--muted);font-size:15px;margin-bottom:48px;line-height:1.6}
  .section-label{font-size:11px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;color:var(--accent);margin-bottom:16px}
  .resource-card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:28px;margin-bottom:20px;display:flex;align-items:center;justify-content:space-between;gap:20px;transition:box-shadow .15s,border-color .15s}
  .resource-card:hover{box-shadow:0 4px 20px rgba(0,0,0,0.07);border-color:rgba(79,70,229,0.2)}
  .rc-left{display:flex;align-items:center;gap:18px}
  .rc-icon{width:48px;height:48px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:22px;flex-shrink:0}
  .rc-icon.blue{background:rgba(79,70,229,0.1)}
  .rc-icon.green{background:rgba(5,150,105,0.1)}
  .rc-title{font-size:15px;font-weight:600;color:var(--ink);margin-bottom:4px}
  .rc-desc{font-size:13px;color:var(--muted);line-height:1.5}
  .rc-meta{font-size:11px;color:var(--muted);margin-top:6px;display:flex;align-items:center;gap:8px}
  .rc-tag{background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:2px 7px;font-size:11px;color:var(--ink2)}
  .btn-dl{display:inline-flex;align-items:center;gap:7px;background:linear-gradient(135deg,var(--accent),var(--accent2));color:white;text-decoration:none;font-size:13px;font-weight:600;padding:10px 20px;border-radius:8px;white-space:nowrap;transition:opacity .15s,box-shadow .15s;box-shadow:0 2px 8px rgba(79,70,229,0.25);flex-shrink:0}
  .btn-dl:hover{opacity:.9;box-shadow:0 4px 16px rgba(79,70,229,0.35)}
  footer{border-top:1px solid var(--line);padding:24px 40px;display:flex;align-items:center;justify-content:space-between;background:var(--surface)}
  .footer-logo{font-family:'Fraunces',serif;font-weight:600;font-size:15px;color:var(--ink2)}
  .lab-notice{background:rgba(79,70,229,0.06);border:1px solid rgba(79,70,229,0.15);border-radius:8px;padding:10px 16px;font-size:12px;color:var(--ink2);display:inline-flex;align-items:center;gap:8px}
  .lab-notice strong{color:var(--accent)}
</style>
</head>
<body>
<nav>
  <a href="/" class="logo"><div class="logo-icon">⟲</div>LinkScope</a>
  <ul class="nav-links">
    <li><a href="#">Docs</a></li>
    <li><a href="#">API</a></li>
    <li><a href="/resources" class="active">Resources <span class="nav-badge">NEW</span></a></li>
  </ul>
</nav>

<main>
  <h1 class="page-title">Developer Resources</h1>
  <p class="page-sub">Tools, references, and datasets to help you get the most out of LinkScope.</p>

  <div class="section-label">Security Testing</div>

  <div class="resource-card">
    <div class="rc-left">
      <div class="rc-icon blue">📋</div>
      <div>
        <div class="rc-title">Common Web Path Wordlist</div>
        <div class="rc-desc">A curated list of common web application paths for endpoint discovery and security auditing.</div>
        <div class="rc-meta">
          <span class="rc-tag">TXT</span>
          <span class="rc-tag">wordlist</span>
          <span>~30 entries</span>
        </div>
      </div>
    </div>
    <a class="btn-dl" href="/wordlist.txt" download="wordlist.txt">⬇ Download</a>
  </div>

  <div class="resource-card">
    <div class="rc-left">
      <div class="rc-icon green">📖</div>
      <div>
        <div class="rc-title">LinkScope API Reference</div>
        <div class="rc-desc">Full documentation for the <code style="font-size:12px;background:#f0f0f8;padding:2px 6px;border-radius:4px">/api/fetch</code> endpoint, request format, and response schema.</div>
        <div class="rc-meta">
          <span class="rc-tag">JSON</span>
          <span class="rc-tag">REST</span>
        </div>
      </div>
    </div>
    <a class="btn-dl" href="#" style="background:var(--bg);color:var(--ink2);border:1px solid var(--line);box-shadow:none">View Docs</a>
  </div>
</main>

<footer>
  <span class="footer-logo">LinkScope</span>
  <div class="lab-notice">🧪 <strong>SSRF Lab</strong> — ทดสอบด้วย Burp Suite หรือ curl</div>
</footer>
</body>
</html>"""
    return Response(html, content_type='text/html')


@app.route('/wordlist.txt', methods=['GET'])
def download_wordlist():
    return send_file(WORDLIST_PATH, as_attachment=True, download_name='wordlist.txt', mimetype='text/plain')


@app.route('/api/fetch', methods=['POST'])
def fetch():
    data = request.get_json(silent=True)
    if not data or 'url' not in data:
        return jsonify({"error": "Missing 'url' in JSON body"}), 400
    url = data.get('url', '')
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        resp = requests.get(url, timeout=10, headers=headers, allow_redirects=True)
        raw  = resp.content
        content_type = resp.headers.get('Content-Type', '').lower().split(';')[0].strip()

        IMAGE_EXTS = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.ico', '.tiff')
        final_url  = resp.url.lower().split('?')[0]
        orig_url   = url.lower().split('?')[0]

        MAGIC = [
            (b'\xff\xd8\xff',      'image/jpeg'),
            (b'\x89PNG\r\n\x1a\n', 'image/png'),
            (b'GIF87a',            'image/gif'),
            (b'GIF89a',            'image/gif'),
            (b'RIFF',              'image/webp'),
            (b'\x00\x00\x01\x00', 'image/x-icon'),
            (b'BM',                'image/bmp'),
        ]
        EXT_MAP = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
                   '.gif': 'image/gif', '.webp': 'image/webp',
                   '.bmp': 'image/bmp', '.ico': 'image/x-icon', '.tiff': 'image/tiff'}

        detected_mime = None
        if content_type.startswith('image/'):
            detected_mime = content_type
        if detected_mime is None:
            for ext in IMAGE_EXTS:
                if final_url.endswith(ext) or orig_url.endswith(ext):
                    detected_mime = EXT_MAP.get(ext, 'image/jpeg')
                    break
        if detected_mime is None:
            for magic, mime in MAGIC:
                if raw[:len(magic)] == magic:
                    if mime == 'image/webp' and raw[8:12] != b'WEBP':
                        continue
                    detected_mime = mime
                    break

        if detected_mime:
            img_b64 = base64.b64encode(raw).decode('utf-8')
            return jsonify({
                "status":       resp.status_code,
                "type":         "image",
                "content_type": detected_mime,
                "data":         img_b64
            })

        return jsonify({"status": resp.status_code, "type": "text", "body": resp.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─────────────────────────────────────────────
#  INTERNAL ENDPOINT
# ─────────────────────────────────────────────

@app.route('/internal/config')
def internal_config():
    if not is_internal(request):
        return jsonify({"error": "Forbidden"}), 403
    return jsonify({
        "message": CONGRATS,
        "database": {
            "host":     "db.internal.thaibank.local",
            "port":     5432,
            "name":     "thaibank_prod",
            "username": "db_admin",
            "password": "Sup3rS3cr3tP@ssw0rd!"
        },
        "api_keys": {
            "payment_gateway": "sk_prod_xK92mNpQ7vR3wL8j",
            "sms_service":     "sms_live_Tz4nB6cY1eA9dF2h"
        },
        "jwt_secret":  "jwt_HS256_9xP2mK7vN4bQ8wR1",
        "environment": "production"
    })


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7070, debug=False)