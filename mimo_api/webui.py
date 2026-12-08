"""Built-in web chat panel for Free MiMo API.

A single self-contained HTML page served by the FastAPI app. It talks to the
same ``/v1/chat/completions`` endpoint the CLI/IDE clients use, so it needs no
extra dependency and inherits the proxy's auth (``api_key``) and cookie state.
"""
from __future__ import annotations

from fastapi.responses import HTMLResponse

PAGE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<title>Free MiMo API · Web 面板</title>
<style>
  :root{
    --bg:#0c0e13;
    --bg-soft:#11141b;
    --panel:#151922;
    --panel-2:#1b2029;
    --line:rgba(255,255,255,.075);
    --line-strong:rgba(255,255,255,.14);
    --text:#e8ecf4;
    --muted:#8b93a7;
    --accent:#ff8a3d;
    --accent-2:#ffb347;
    --accent-soft:rgba(255,138,61,.13);
    --danger:#ff6b6b;
    --ok:#3ddc97;
    --radius:16px;
  }
  *{box-sizing:border-box}
  html,body{height:100%}
  body{
    margin:0;
    background:
      radial-gradient(1200px 620px at 12% -12%, rgba(255,138,61,.10), transparent 62%),
      radial-gradient(900px 520px at 108% 4%, rgba(90,120,255,.08), transparent 58%),
      var(--bg);
    color:var(--text);
    font-family:ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
    -webkit-font-smoothing:antialiased;
    overflow:hidden;
  }
  button{font-family:inherit}
  .app{display:grid;grid-template-columns:288px 1fr;height:100dvh}

  /* ---------- sidebar ---------- */
  .sidebar{
    display:flex;flex-direction:column;gap:14px;
    padding:20px 16px;min-height:0;overflow-y:auto;
    background:rgba(13,15,21,.72);
    border-right:1px solid var(--line);
    backdrop-filter:blur(12px);
  }
  .brand{display:flex;align-items:center;gap:11px;padding:2px 4px 6px}
  .logo{
    width:40px;height:40px;border-radius:13px;flex:none;
    display:grid;place-items:center;
    background:linear-gradient(145deg,var(--accent-2),var(--accent));
    color:#241402;font-weight:800;font-size:20px;
    box-shadow:0 8px 22px rgba(255,138,61,.28);
  }
  .brand-name{font-weight:700;font-size:15px;letter-spacing:.2px}
  .brand-sub{font-size:11.5px;color:var(--muted);margin-top:2px}

  .status{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:11px 12px}
  .status-row{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:600}
  .dot{width:8px;height:8px;border-radius:50%;background:var(--muted);flex:none;box-shadow:0 0 0 3px rgba(139,147,167,.12)}
  .dot.ok{background:var(--ok);box-shadow:0 0 0 3px rgba(61,220,151,.14)}
  .dot.bad{background:var(--danger);box-shadow:0 0 0 3px rgba(255,107,107,.14)}
  .status-meta{margin-top:6px;font-size:11.5px;line-height:1.5;color:var(--muted);word-break:break-all}
  .login-btn{
    width:100%;margin-top:9px;background:var(--accent-soft);
    border:1px solid rgba(255,138,61,.35);color:var(--accent-2);
    border-radius:9px;padding:8px 10px;font-size:12.5px;font-weight:600;
    cursor:pointer;transition:background .15s, border-color .15s;
  }
  .login-btn:hover{background:rgba(255,138,61,.2);border-color:rgba(255,138,61,.55)}
  .login-btn.secondary{
    background:transparent;border-color:var(--line);color:var(--muted);margin-top:7px;
  }
  .login-btn.secondary:hover{color:var(--text);border-color:var(--line-strong);background:rgba(255,255,255,.03)}

  .section-title{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:4px 4px -4px}
  .field-label{font-size:12px;color:var(--muted);margin:0 4px -6px}

  select,input[type=password],textarea{
    width:100%;background:var(--panel);border:1px solid var(--line);border-radius:10px;
    color:var(--text);font-size:13px;padding:9px 11px;outline:none;
    transition:border-color .15s, box-shadow .15s;
  }
  select:focus,input[type=password]:focus,textarea:focus{border-color:rgba(255,138,61,.55);box-shadow:0 0 0 3px rgba(255,138,61,.10)}
  textarea{resize:vertical;min-height:64px;line-height:1.5}
  select{appearance:none;background-image:linear-gradient(45deg,transparent 50%,var(--muted) 50%),linear-gradient(135deg,var(--muted) 50%,transparent 50%);background-position:calc(100% - 16px) 50%,calc(100% - 11px) 50%;background-size:5px 5px;background-repeat:no-repeat;padding-right:32px}

  .toggle{display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:9px 11px;font-size:13px;cursor:pointer;user-select:none}
  .toggle input{display:none}
  .track{position:relative;width:36px;height:21px;border-radius:999px;background:#2a2f3b;transition:background .18s;flex:none}
  .track::after{content:"";position:absolute;top:3px;left:3px;width:15px;height:15px;border-radius:50%;background:#c3c9d6;transition:transform .18s, background .18s}
  .toggle input:checked + .track{background:linear-gradient(135deg,var(--accent),#ff6a3d)}
  .toggle input:checked + .track::after{transform:translateX(15px);background:#fff}

  .advanced{border:1px solid var(--line);border-radius:10px;background:var(--panel)}
  .advanced summary{
    cursor:pointer;list-style:none;display:flex;align-items:center;gap:6px;
    padding:9px 11px;font-size:12.5px;color:var(--muted);user-select:none;
  }
  .advanced summary::-webkit-details-marker{display:none}
  .advanced summary::before{
    content:"";width:5px;height:5px;flex:none;
    border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;
    transform:rotate(-45deg);transition:transform .15s;
  }
  .advanced[open] summary::before{transform:rotate(45deg)}
  .adv-body{display:flex;flex-direction:column;gap:8px;padding:0 11px 11px}
  .adv-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
  .adv-grid label,.adv-full{display:flex;flex-direction:column;gap:4px;font-size:11.5px;color:var(--muted)}
  .advanced input[type=number]{
    width:100%;background:var(--bg-soft);border:1px solid var(--line);border-radius:8px;
    color:var(--text);font-size:12.5px;padding:7px 9px;outline:none;
  }
  .advanced input[type=number]:focus{border-color:rgba(255,138,61,.55)}
  .advanced .toggle{background:transparent;border:0;padding:2px 0;font-size:12.5px}

  .sidebar-footer{margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:8px;padding-top:8px}
  .version{font-size:11px;color:var(--muted)}
  .ghost{
    background:transparent;border:1px solid var(--line);color:var(--muted);
    border-radius:9px;padding:7px 11px;font-size:12px;cursor:pointer;transition:.15s;
  }
  .ghost:hover{color:var(--text);border-color:var(--line-strong);background:rgba(255,255,255,.03)}

  /* ---------- main ---------- */
  .main{display:flex;flex-direction:column;min-width:0;min-height:0;position:relative}
  .topbar{
    height:60px;flex:none;display:flex;align-items:center;gap:12px;
    padding:0 22px;border-bottom:1px solid var(--line);
    background:rgba(12,14,19,.45);backdrop-filter:blur(10px);
  }
  .icon-btn{
    width:34px;height:34px;border-radius:9px;border:1px solid var(--line);
    background:var(--panel);color:var(--text);cursor:pointer;display:grid;place-items:center;padding:0;
  }
  .icon-btn.menu-btn{display:none}
  .model-pill{
    font-size:12.5px;font-weight:600;color:var(--text);
    background:var(--panel);border:1px solid var(--line);
    padding:6px 12px;border-radius:999px;white-space:nowrap;
    overflow:hidden;text-overflow:ellipsis;max-width:46vw;
  }
  .topbar-right{margin-left:auto;display:flex;align-items:center;gap:14px}
  .conn{font-size:12px;color:var(--muted);white-space:nowrap}
  .conn.busy{color:var(--accent-2)}
  .new-btn{
    background:linear-gradient(135deg,var(--accent-2),var(--accent));
    color:#241402;border:0;border-radius:9px;padding:8px 14px;
    font-size:12.5px;font-weight:700;cursor:pointer;white-space:nowrap;
    box-shadow:0 6px 18px rgba(255,138,61,.20);transition:filter .15s, transform .1s;
  }
  .new-btn:hover{filter:brightness(1.06)}
  .new-btn:active{transform:translateY(1px)}

  .chat{flex:1;min-height:0;overflow-y:auto;padding:26px 20px 10px;scrollbar-width:thin;scrollbar-color:#2c313d transparent}
  .chat::-webkit-scrollbar{width:10px}
  .chat::-webkit-scrollbar-thumb{background:#262b36;border-radius:10px;border:3px solid var(--bg)}
  .messages{max-width:900px;margin:0 auto;display:flex;flex-direction:column;gap:22px}

  /* empty state */
  .empty{max-width:640px;margin:8vh auto 0;text-align:center;padding:0 8px}
  .empty-logo{
    width:58px;height:58px;margin:0 auto 20px;border-radius:18px;
    display:grid;place-items:center;font-size:27px;font-weight:800;color:#241402;
    background:linear-gradient(145deg,var(--accent-2),var(--accent));
    box-shadow:0 14px 36px rgba(255,138,61,.28);
  }
  .empty h1{font-size:24px;margin:0 0 8px;letter-spacing:.2px}
  .empty p{color:var(--muted);font-size:13.5px;margin:0 0 26px}
  .suggestions{display:grid;grid-template-columns:1fr 1fr;gap:10px;text-align:left}
  .suggestion{
    background:var(--panel);border:1px solid var(--line);border-radius:12px;
    padding:13px 14px;color:var(--text);font-size:13px;line-height:1.45;cursor:pointer;
    transition:border-color .15s, background .15s, transform .1s;
  }
  .suggestion:hover{border-color:rgba(255,138,61,.45);background:var(--panel-2)}
  .suggestion:active{transform:scale(.99)}
  .suggestion span{display:block;color:var(--muted);font-size:11.5px;margin-top:3px}

  /* messages */
  .msg{display:flex;gap:12px;animation:rise .18s ease-out}
  @keyframes rise{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
  .msg.user{justify-content:flex-end}
  .bubble{
    max-width:78%;padding:11px 16px;border-radius:16px 16px 5px 16px;
    background:linear-gradient(135deg,#ff934d,#ff7538);color:#1d1004;
    font-size:14px;line-height:1.6;white-space:pre-wrap;word-break:break-word;
    box-shadow:0 6px 20px rgba(255,122,56,.18);
  }
  .msg.assistant{align-items:flex-start}
  .avatar{
    width:30px;height:30px;border-radius:10px;flex:none;
    display:grid;place-items:center;font-size:14px;font-weight:800;color:#241402;
    background:linear-gradient(145deg,var(--accent-2),var(--accent));
    margin-top:1px;
  }
  .body{flex:1;min-width:0}
  .md{font-size:14.5px;line-height:1.75;word-break:break-word;overflow-wrap:anywhere}
  .md.streaming::after{content:"";display:inline-block;width:7px;height:15px;margin-left:2px;vertical-align:-2px;border-radius:2px;background:var(--accent);animation:blink 1s steps(2) infinite}
  @keyframes blink{50%{opacity:0}}

  .md p{margin:.55em 0}
  .md p:first-child{margin-top:0}
  .md h1,.md h2,.md h3,.md h4{margin:1.1em 0 .5em;line-height:1.35}
  .md h1{font-size:1.4em}.md h2{font-size:1.25em}.md h3{font-size:1.1em}.md h4{font-size:1em}
  .md ul,.md ol{margin:.5em 0;padding-left:1.45em}
  .md li{margin:.22em 0}
  .md a{color:var(--accent-2);text-decoration:none;border-bottom:1px solid rgba(255,179,71,.35)}
  .md a:hover{border-bottom-color:var(--accent-2)}
  .md blockquote{margin:.6em 0;padding:.35em .9em;border-left:3px solid rgba(255,138,61,.5);color:#c6ccda;background:rgba(255,138,61,.05);border-radius:0 8px 8px 0}
  .md hr{border:0;border-top:1px solid var(--line-strong);margin:1.1em 0}
  .md code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.9em;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.06);border-radius:5px;padding:.12em .38em}
  .md pre code{background:none;border:0;padding:0;font-size:12.8px;line-height:1.6;white-space:pre;display:block}
  .md .code{margin:.7em 0;border:1px solid var(--line);border-radius:11px;overflow:hidden;background:#0d1016}
  .md .code-head{display:flex;align-items:center;justify-content:space-between;padding:6px 11px;background:#12161f;border-bottom:1px solid var(--line);font-size:11.5px;color:var(--muted);font-family:ui-monospace,Menlo,Consolas,monospace}
  .md .copy-code{background:transparent;border:0;color:var(--muted);font-size:11.5px;cursor:pointer;padding:2px 4px;border-radius:5px}
  .md .copy-code:hover{color:var(--text);background:rgba(255,255,255,.06)}
  .md pre{margin:0;padding:12px 14px;overflow-x:auto}
  .md .table-wrap{overflow-x:auto;margin:.7em 0;border:1px solid var(--line);border-radius:10px}
  .md table{border-collapse:collapse;width:100%;font-size:13px}
  .md th,.md td{padding:8px 12px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
  .md thead th{background:#12161f;color:#cfd5e2;font-weight:600}
  .md tbody tr:last-child td{border-bottom:0}

  /* thinking */
  .think{margin-bottom:8px;border-left:2px solid rgba(255,138,61,.45);background:rgba(255,138,61,.045);border-radius:0 9px 9px 0;padding:2px 0}
  .think.hidden{display:none}
  .think summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:7px;padding:6px 11px;font-size:12.5px;color:var(--accent-2);user-select:none}
  .think summary::-webkit-details-marker{display:none}
  .think summary::before{content:"";width:5px;height:5px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(-45deg);transition:transform .15s;margin-left:2px}
  .think[open] summary::before{transform:rotate(45deg)}
  .think-body{padding:2px 12px 10px;font-size:13px;line-height:1.65;color:#aab2c4;white-space:pre-wrap;word-break:break-word;max-height:340px;overflow-y:auto}

  .meta{display:flex;align-items:center;gap:10px;margin-top:7px;font-size:11.5px;color:var(--muted);min-height:16px}
  .meta .copy-msg{background:transparent;border:0;color:var(--muted);font-size:11.5px;cursor:pointer;padding:2px 5px;border-radius:5px}
  .meta .copy-msg:hover{color:var(--text);background:rgba(255,255,255,.06)}
  .meta .warn{color:var(--accent-2)}
  .error{color:#ffb4b4;background:rgba(255,107,107,.08);border:1px solid rgba(255,107,107,.28);border-radius:9px;padding:10px 12px;font-size:13px;white-space:pre-wrap}

  /* composer */
  .composer-wrap{flex:none;width:100%;max-width:940px;margin:0 auto;padding:10px 20px 16px}
  .composer{
    background:var(--panel);border:1px solid var(--line-strong);border-radius:18px;
    padding:12px 12px 9px;box-shadow:0 14px 44px rgba(0,0,0,.38);
    transition:border-color .15s, box-shadow .15s;
  }
  .composer:focus-within{border-color:rgba(255,138,61,.5);box-shadow:0 14px 44px rgba(0,0,0,.42),0 0 0 3px rgba(255,138,61,.08)}
  .composer textarea{
    background:transparent;border:0;box-shadow:none;padding:2px 4px;resize:none;
    font-size:14.5px;line-height:1.6;max-height:180px;min-height:28px;
  }
  .composer textarea:focus{box-shadow:none}
  .composer-bar{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:6px}
  .chips{display:flex;gap:7px;flex-wrap:wrap}
  .chip{
    display:inline-flex;align-items:center;gap:6px;
    background:transparent;border:1px solid var(--line);border-radius:999px;
    color:var(--muted);font-size:12px;padding:5px 11px;cursor:pointer;transition:.15s;
  }
  .chip::before{content:"";width:6px;height:6px;border-radius:50%;background:#3a4050;transition:.15s}
  .chip:hover{color:var(--text);border-color:var(--line-strong)}
  .chip.active{color:var(--accent-2);border-color:rgba(255,138,61,.45);background:var(--accent-soft)}
  .chip.active::before{background:var(--accent);box-shadow:0 0 8px rgba(255,138,61,.7)}
  .composer-actions{display:flex;align-items:center;gap:8px;flex:none}
  .send{
    width:36px;height:36px;border-radius:11px;border:0;cursor:pointer;
    background:linear-gradient(135deg,var(--accent-2),var(--accent));color:#241402;
    display:grid;place-items:center;box-shadow:0 6px 18px rgba(255,138,61,.28);
    transition:filter .15s, opacity .15s;padding:0;
  }
  .send:hover{filter:brightness(1.07)}
  .send:disabled{opacity:.35;cursor:not-allowed;box-shadow:none}
  .send svg{width:17px;height:17px}
  .stop{
    background:rgba(255,107,107,.12);border:1px solid rgba(255,107,107,.4);color:#ff9d9d;
    border-radius:10px;padding:8px 13px;font-size:12.5px;cursor:pointer;font-weight:600;
  }
  .stop:hover{background:rgba(255,107,107,.2)}
  .hidden{display:none !important}
  .disclaimer{text-align:center;font-size:11px;color:#5f6678;margin-top:9px}

  /* toast + overlay */
  .toast{
    position:fixed;left:50%;bottom:28px;transform:translate(-50%,14px);
    background:#232936;border:1px solid var(--line-strong);color:var(--text);
    font-size:13px;padding:10px 16px;border-radius:11px;
    box-shadow:0 12px 36px rgba(0,0,0,.5);opacity:0;pointer-events:none;
    transition:opacity .2s, transform .2s;z-index:90;max-width:82vw;
  }
  .toast.show{opacity:1;transform:translate(-50%,0)}
  .overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:39}
  .overlay.show{display:block}

  /* login modal */
  .modal{
    position:fixed;inset:0;z-index:80;display:flex;align-items:center;justify-content:center;
    padding:20px;background:rgba(0,0,0,.62);backdrop-filter:blur(3px);
  }
  .modal-card{
    width:min(580px,100%);background:var(--panel);border:1px solid var(--line-strong);
    border-radius:16px;box-shadow:0 24px 70px rgba(0,0,0,.62);overflow:hidden;
  }
  .modal-head{
    display:flex;align-items:center;justify-content:space-between;
    padding:14px 16px;border-bottom:1px solid var(--line);font-size:14px;font-weight:700;
  }
  .modal-close{
    background:transparent;border:0;color:var(--muted);font-size:19px;
    line-height:1;cursor:pointer;padding:2px 7px;border-radius:6px;
  }
  .modal-close:hover{color:var(--text);background:rgba(255,255,255,.06)}
  .modal-hint{margin:14px 16px 0;font-size:12.5px;line-height:1.7;color:var(--muted)}
  .modal-hint code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5px;background:rgba(255,255,255,.08);border-radius:4px;padding:1px 4px}
  .login-log{
    margin:12px 16px;height:190px;overflow:auto;background:#0c0f15;
    border:1px solid var(--line);border-radius:10px;padding:10px 12px;
    font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.8px;
    line-height:1.55;color:#aeb7c8;white-space:pre-wrap;word-break:break-word;
  }
  .modal-foot{
    display:flex;align-items:center;justify-content:space-between;gap:10px;
    padding:12px 16px;border-top:1px solid var(--line);font-size:12px;color:var(--muted);
  }
  .footer-actions{display:flex;align-items:center;gap:8px}
  .cookie-input{
    display:block;width:calc(100% - 32px);height:150px;margin:12px 16px;
    background:#0c0f15;border:1px solid var(--line);border-radius:10px;
    color:var(--text);font-family:ui-monospace,Menlo,Consolas,monospace;
    font-size:12px;line-height:1.55;padding:10px 12px;resize:vertical;outline:none;
  }
  .cookie-input:focus{border-color:rgba(255,138,61,.5);box-shadow:0 0 0 3px rgba(255,138,61,.08)}
  .cookie-input::placeholder{color:#5f6678}

  @media (max-width: 860px){
    .app{grid-template-columns:1fr}
    .sidebar{
      position:fixed;inset:0 auto 0 0;width:292px;z-index:40;
      transform:translateX(-104%);transition:transform .22s ease;
      background:#0f1219;box-shadow:24px 0 60px rgba(0,0,0,.5);
    }
    .sidebar.open{transform:none}
    .menu-btn{display:grid;place-items:center}
    .topbar{padding:0 14px;gap:9px}
    .conn{display:none}
    .messages{gap:18px}
    .chat{padding:18px 12px 8px}
    .composer-wrap{padding:8px 12px 12px}
    .bubble{max-width:88%}
    .suggestions{grid-template-columns:1fr}
    .empty{margin-top:5vh}
  }
</style>
</head>
<body>
<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="brand">
      <div class="logo">M</div>
      <div>
        <div class="brand-name">MiMo Web</div>
        <div class="brand-sub">Free MiMo API 面板</div>
      </div>
    </div>

    <div class="status">
      <div class="status-row"><span class="dot" id="statusDot"></span><span id="statusText">检查中…</span></div>
      <div class="status-meta" id="statusMeta">—</div>
      <button class="login-btn" id="loginBtn" type="button">登录 MiMo</button>
      <button class="login-btn secondary" id="cookieBtn" type="button">粘贴 Cookie</button>
    </div>

    <div class="section-title">模型</div>
    <select id="modelSelect"></select>

    <div class="section-title">参数</div>
    <label class="toggle"><span>深度思考</span><input type="checkbox" id="thinkToggle" checked><span class="track"></span></label>
    <label class="field-label" for="webSearch">联网搜索</label>
    <select id="webSearch">
      <option value="0">关闭</option>
      <option value="1">自动</option>
      <option value="2">开启</option>
    </select>
    <details class="advanced">
      <summary>高级参数</summary>
      <div class="adv-body">
        <div class="adv-grid">
          <label for="temperature">温度 temperature
            <input id="temperature" type="number" min="0" max="1" step="0.1" placeholder="默认">
          </label>
          <label for="topP">Top P
            <input id="topP" type="number" min="0" max="1" step="0.05" placeholder="默认">
          </label>
        </div>
        <label class="adv-full" for="maxTokens">最大输出 tokens
          <input id="maxTokens" type="number" min="1" step="1" placeholder="默认（由上游决定）">
        </label>
        <label class="toggle"><span>流式输出</span><input type="checkbox" id="streamToggle" checked><span class="track"></span></label>
      </div>
    </details>
    <label class="field-label" for="systemPrompt">系统提示词（可选）</label>
    <textarea id="systemPrompt" rows="3" placeholder="例如：你是一个简洁的中文助手。"></textarea>
    <label class="field-label" for="apiKey">访问密钥</label>
    <input id="apiKey" type="password" placeholder="未设置 API_KEY 时留空" autocomplete="off" spellcheck="false">

    <div class="sidebar-footer">
      <button class="ghost" id="clearBtn">清空对话</button>
      <span class="version" id="versionText"></span>
    </div>
  </aside>

  <div class="overlay" id="overlay"></div>

  <main class="main">
    <header class="topbar">
      <button class="icon-btn menu-btn" id="menuBtn" aria-label="打开设置">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg>
      </button>
      <div class="model-pill" id="modelPill">mimo-v2.6-flash</div>
      <div class="topbar-right">
        <span class="conn" id="connState">就绪</span>
        <button class="new-btn" id="newBtn">＋ 新对话</button>
      </div>
    </header>

    <div class="chat" id="chat">
      <div class="messages" id="messages"></div>
    </div>

    <div class="composer-wrap">
      <div class="composer">
        <textarea id="input" rows="1" placeholder="给 MiMo 发送消息…（Enter 发送，Shift+Enter 换行）"></textarea>
        <div class="composer-bar">
          <div class="chips">
            <button class="chip" id="thinkChip" type="button">深度思考</button>
            <button class="chip" id="webChip" type="button">联网 · 关</button>
          </div>
          <div class="composer-actions">
            <button class="send" id="sendBtn" aria-label="发送">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>
            </button>
            <button class="stop hidden" id="stopBtn" type="button">停止</button>
          </div>
        </div>
      </div>
      <div class="disclaimer">回答由 MiMo Studio 生成 · 内容可能不准确</div>
    </div>
  </main>
</div>
<div class="modal hidden" id="loginModal">
  <div class="modal-card">
    <div class="modal-head">
      <span>登录 MiMo Studio</span>
      <button class="modal-close" id="loginClose" type="button" aria-label="关闭">×</button>
    </div>
    <p class="modal-hint">
      服务器会启动 <code>scripts/login_capture.py</code> 并打开 Chromium 登录窗口，请在那台机器上完成小米账号登录（需要桌面环境，Docker / 无显示环境不可用）。登录成功后 Cookie 会自动写入并立即生效，无需重启服务。
    </p>
    <pre class="login-log" id="loginLog">准备中…</pre>
    <div class="modal-foot">
      <span id="loginState">未开始</span>
      <button class="ghost" id="loginClose2" type="button">关闭</button>
    </div>
  </div>
</div>

<div class="modal hidden" id="cookieModal">
  <div class="modal-card">
    <div class="modal-head">
      <span>粘贴 MiMo Cookie</span>
      <button class="modal-close" id="cookieClose" type="button" aria-label="关闭">×</button>
    </div>
    <p class="modal-hint">
      在已登录 MiMo Studio 的浏览器中打开开发者工具 → Network → 选一个 <code>open-apis</code> 请求 → Request Headers → 复制 <code>Cookie</code> 的完整值，粘贴到下面。<br>
      格式：<code>name1=value1; name2=value2</code>，多个 Cookie 用分号分隔；<b>整段复制，不要只复制 token 的值</b>。保存后立即生效。
    </p>
    <textarea class="cookie-input" id="cookieInput" rows="6" spellcheck="false" placeholder="mimo-mi-st_serviceToken=...; userId=...; mimo-mi-st_slh=...; mimo-mi-st_ph=..."></textarea>
    <div class="modal-foot">
      <span id="cookieState">未保存</span>
      <div class="footer-actions">
        <button class="ghost" id="cookieCancel" type="button">取消</button>
        <button class="new-btn" id="cookieSave" type="button">保存并生效</button>
      </div>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const chatEl = $("chat");
  const messagesEl = $("messages");
  const inputEl = $("input");
  const sendBtn = $("sendBtn");
  const stopBtn = $("stopBtn");
  const modelSelect = $("modelSelect");
  const modelPill = $("modelPill");
  const thinkToggle = $("thinkToggle");
  const thinkChip = $("thinkChip");
  const webChip = $("webChip");
  const webSearch = $("webSearch");
  const systemPrompt = $("systemPrompt");
  const apiKeyEl = $("apiKey");
  const temperatureEl = $("temperature");
  const topPEl = $("topP");
  const maxTokensEl = $("maxTokens");
  const streamToggle = $("streamToggle");
  const connState = $("connState");
  const sidebar = $("sidebar");
  const overlay = $("overlay");
  const loginBtn = $("loginBtn");
  const loginModal = $("loginModal");
  const loginLog = $("loginLog");
  const loginState = $("loginState");
  const cookieBtn = $("cookieBtn");
  const cookieModal = $("cookieModal");
  const cookieInput = $("cookieInput");
  const cookieState = $("cookieState");

  const WEB_LABELS = { "0": "联网 · 关", "1": "联网 · 自动", "2": "联网 · 开" };
  const DEFAULT_SETTINGS = {
    model: "",
    thinking: true,
    webSearch: "0",
    system: "",
    temperature: "",
    topP: "",
    maxTokens: "",
    stream: true
  };

  const store = {
    get(key, fallback) {
      try {
        const raw = localStorage.getItem(key);
        return raw ? JSON.parse(raw) : fallback;
      } catch (e) { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem(key, JSON.stringify(value)); return true; }
      catch (e) { return false; }
    },
    del(key) { try { localStorage.removeItem(key); } catch (e) {} }
  };

  const state = {
    key: "",
    settings: { ...DEFAULT_SETTINGS },
    sessionId: "",
    history: [],
    busy: false,
    controller: null
  };

  /* ---------------- utilities ---------------- */

  function newSessionId() {
    try {
      if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    } catch (e) {}
    return "web-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (c) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
    ));
  }

  function inlineFmt(text) {
    let s = escapeHtml(text);
    s = s.replace(/`([^`]+)`/g, (_, code) => "<code>" + code + "</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/~~([^~]+)~~/g, "<del>$1</del>");
    s = s.replace(/(^|[^*])\*([^*\n]+)\*(?![^*])/g, "$1<em>$2</em>");
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    return s;
  }

  function splitRow(line) {
    return line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
  }

  function renderMarkdown(source) {
    const text = String(source || "").replace(/\r\n/g, "\n");
    const lines = text.split("\n");
    let html = "";
    let list = null;
    const closeList = () => { if (list) { html += "</" + list + ">"; list = null; } };
    let i = 0;

    while (i < lines.length) {
      const line = lines[i];

      const fence = line.match(/^```([\w.+-]*)\s*$/);
      if (fence) {
        closeList();
        const lang = fence[1] || "";
        const code = [];
        i += 1;
        while (i < lines.length && !/^```\s*$/.test(lines[i])) { code.push(lines[i]); i += 1; }
        i += 1;
        const body = code.join("\n");
        html += '<div class="code"><div class="code-head"><span>' + escapeHtml(lang || "code") +
          '</span><button class="copy-code" data-code="' + encodeURIComponent(body) +
          '">复制</button></div><pre><code>' + escapeHtml(body) + "</code></pre></div>";
        continue;
      }

      if (!line.trim()) { closeList(); i += 1; continue; }

      const heading = line.match(/^(#{1,6})\s+(.*)$/);
      if (heading) {
        closeList();
        const level = Math.min(heading[1].length, 4);
        html += "<h" + level + ">" + inlineFmt(heading[2]) + "</h" + level + ">";
        i += 1;
        continue;
      }

      if (/^(-{3,}|\*{3,}|_{3,})$/.test(line.trim())) {
        closeList(); html += "<hr>"; i += 1; continue;
      }

      if (/^\s*\|.*\|\s*$/.test(line) && i + 1 < lines.length &&
          /^\s*\|[\s:|-]+\|\s*$/.test(lines[i + 1])) {
        closeList();
        const head = splitRow(line);
        i += 2;
        const rows = [];
        while (i < lines.length && /^\s*\|.*\|\s*$/.test(lines[i])) { rows.push(splitRow(lines[i])); i += 1; }
        html += '<div class="table-wrap"><table><thead><tr>' +
          head.map((cell) => "<th>" + inlineFmt(cell) + "</th>").join("") +
          "</tr></thead><tbody>" +
          rows.map((row) => "<tr>" + row.map((cell) => "<td>" + inlineFmt(cell) + "</td>").join("") + "</tr>").join("") +
          "</tbody></table></div>";
        continue;
      }

      const quote = line.match(/^>\s?(.*)$/);
      if (quote) {
        closeList();
        const parts = [];
        while (i < lines.length && /^>\s?/.test(lines[i])) {
          parts.push(lines[i].replace(/^>\s?/, ""));
          i += 1;
        }
        html += "<blockquote>" + inlineFmt(parts.join(" ")) + "</blockquote>";
        continue;
      }

      const bullet = line.match(/^\s*[-*+]\s+(.*)$/);
      const ordered = line.match(/^\s*\d+[.)]\s+(.*)$/);
      if (bullet || ordered) {
        const type = bullet ? "ul" : "ol";
        if (list !== type) { closeList(); html += "<" + type + ">"; list = type; }
        html += "<li>" + inlineFmt((bullet || ordered)[1]) + "</li>";
        i += 1;
        continue;
      }

      closeList();
      const para = [line.trim()];
      i += 1;
      while (i < lines.length && lines[i].trim() &&
             !/^(#{1,6})\s+/.test(lines[i]) &&
             !/^```/.test(lines[i]) &&
             !/^>\s?/.test(lines[i]) &&
             !/^\s*[-*+]\s+/.test(lines[i]) &&
             !/^\s*\d+[.)]\s+/.test(lines[i]) &&
             !/^(-{3,}|\*{3,}|_{3,})$/.test(lines[i].trim()) &&
             !/^\s*\|.*\|\s*$/.test(lines[i])) {
        para.push(lines[i].trim());
        i += 1;
      }
      html += "<p>" + inlineFmt(para.join(" ")) + "</p>";
    }
    closeList();
    return html;
  }

  function rafThrottle(fn) {
    let queued = false;
    return function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; fn(); });
    };
  }

  function nearBottom() {
    return chatEl.scrollHeight - chatEl.scrollTop - chatEl.clientHeight < 140;
  }

  function scrollBottom() {
    chatEl.scrollTop = chatEl.scrollHeight;
  }

  let toastTimer = null;
  function toast(message) {
    const node = $("toast");
    node.textContent = message;
    node.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => node.classList.remove("show"), 3600);
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (e) {}
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand("copy");
      ta.remove();
      return ok;
    } catch (e) { return false; }
  }

  /* ---------------- rendering ---------------- */

  function showEmpty() {
    messagesEl.innerHTML =
      '<div class="empty">' +
        '<div class="empty-logo">M</div>' +
        "<h1>今天想聊点什么？</h1>" +
        "<p>由 MiMo Studio 驱动的本地对话面板，支持流式输出与深度思考。</p>" +
        '<div class="suggestions">' +
          '<button class="suggestion" data-prompt="用 Python 写一个快速排序，并解释时间复杂度">用 Python 写一个快速排序<span>代码 + 复杂度分析</span></button>' +
          '<button class="suggestion" data-prompt="用通俗的语言解释一下什么是 RAG，以及它的典型流程">解释一下什么是 RAG<span>概念 + 典型流程</span></button>' +
          '<button class="suggestion" data-prompt="帮我润色下面这封英文邮件，使其更正式、简洁：">润色一封英文邮件<span>更正式、更简洁</span></button>' +
          '<button class="suggestion" data-prompt="把下面这段同步代码改成 asyncio 异步版本，并说明改动点：">把代码改成异步版本<span>asyncio 重构</span></button>' +
        "</div>" +
      "</div>";
  }

  function clearMessages() {
    messagesEl.innerHTML = "";
  }

  function addUserMessage(text) {
    if (messagesEl.querySelector(".empty")) messagesEl.innerHTML = "";
    const wrap = document.createElement("div");
    wrap.className = "msg user";
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;
    wrap.appendChild(bubble);
    messagesEl.appendChild(wrap);
    scrollBottom();
  }

  function addAssistantMessage() {
    if (messagesEl.querySelector(".empty")) messagesEl.innerHTML = "";
    const wrap = document.createElement("div");
    wrap.className = "msg assistant";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "M";

    const body = document.createElement("div");
    body.className = "body";

    const think = document.createElement("details");
    think.className = "think hidden";
    think.innerHTML = '<summary><span>深度思考</span></summary>';
    const thinkBody = document.createElement("div");
    thinkBody.className = "think-body";
    think.appendChild(thinkBody);

    const contentEl = document.createElement("div");
    contentEl.className = "md";

    const metaEl = document.createElement("div");
    metaEl.className = "meta";

    body.append(think, contentEl, metaEl);
    wrap.append(avatar, body);
    messagesEl.appendChild(wrap);
    scrollBottom();

    return { root: wrap, think, thinkBody, contentEl, metaEl };
  }

  function usageHtml(usage) {
    if (!usage) return "";
    const input = usage.prompt_tokens != null ? usage.prompt_tokens : "?";
    const output = usage.completion_tokens != null ? usage.completion_tokens : "?";
    return "<span>输入 " + input + " · 输出 " + output + " tokens</span>";
  }

  function metaHtml(pending) {
    let html = "";
    if (pending.stopped) html += "<span>已停止</span>";
    html += usageHtml(pending.usage);
    if (pending.finishReason === "length") {
      html += '<span class="warn">回答可能被截断</span>';
    }
    return html;
  }

  function finalizeAssistant(view, pending) {
    if (!pending.content.trim() && pending.reasoning.trim()) {
      pending.content = pending.reasoning;
      view.think.classList.add("hidden");
      view.thinkBody.textContent = "";
      pending.reasoning = "";
    }
    view.contentEl.innerHTML = renderMarkdown(pending.content);
    view.contentEl.classList.remove("streaming");
    if (pending.reasoning) view.think.open = false;
    view.metaEl.innerHTML = metaHtml(pending);
    addCopy(view, () => pending.content);
    state.history.push({
      role: "assistant",
      content: pending.content,
      reasoning: pending.reasoning,
      usage: pending.usage,
      finishReason: pending.finishReason,
      stopped: !!pending.stopped
    });
    saveChat();
    if (nearBottom()) scrollBottom();
  }

  function addCopy(view, getText) {
    const btn = document.createElement("button");
    btn.className = "copy-msg";
    btn.type = "button";
    btn.textContent = "复制";
    btn.addEventListener("click", async () => {
      if (await copyText(getText())) {
        btn.textContent = "已复制";
        setTimeout(() => { btn.textContent = "复制"; }, 1400);
      } else {
        toast("复制失败，请手动选择文本");
      }
    });
    view.metaEl.appendChild(btn);
  }

  function renderStored(message) {
    if (message.role === "user") { addUserMessage(message.content); return; }
    const view = addAssistantMessage();
    let content = message.content || "";
    if (!content && message.reasoning) content = message.reasoning;
    if (message.reasoning && message.content) {
      view.think.classList.remove("hidden");
      view.thinkBody.textContent = message.reasoning;
    }
    view.contentEl.innerHTML = renderMarkdown(content);
    view.metaEl.innerHTML = metaHtml(message);
    addCopy(view, () => content);
  }

  function renderHistory() {
    clearMessages();
    if (!state.history.length) { showEmpty(); return; }
    state.history.forEach(renderStored);
    scrollBottom();
  }

  /* ---------------- state / persistence ---------------- */

  function saveSettings() {
    store.set("mimo.settings", state.settings);
  }

  function saveChat() {
    const payload = { sessionId: state.sessionId, history: state.history.slice(-80) };
    if (store.set("mimo.chat", payload)) return;
    const slim = state.history.slice(-30).map((m) => (
      m.role === "assistant"
        ? { role: "assistant", content: m.content, usage: m.usage }
        : { role: m.role, content: m.content }
    ));
    store.set("mimo.chat", { sessionId: state.sessionId, history: slim });
  }

  function syncUI() {
    modelPill.textContent = state.settings.model || "默认模型";
    if (state.settings.model) modelSelect.value = state.settings.model;
    thinkToggle.checked = !!state.settings.thinking;
    thinkChip.classList.toggle("active", !!state.settings.thinking);
    webSearch.value = String(state.settings.webSearch);
    webChip.textContent = WEB_LABELS[String(state.settings.webSearch)] || WEB_LABELS["0"];
    webChip.classList.toggle("active", String(state.settings.webSearch) !== "0");
    systemPrompt.value = state.settings.system || "";
    apiKeyEl.value = state.key || "";
    temperatureEl.value = state.settings.temperature === "" ? "" : state.settings.temperature;
    topPEl.value = state.settings.topP === "" ? "" : state.settings.topP;
    maxTokensEl.value = state.settings.maxTokens === "" ? "" : state.settings.maxTokens;
    streamToggle.checked = state.settings.stream !== false;
  }

  function setBusy(busy) {
    state.busy = busy;
    sendBtn.classList.toggle("hidden", busy);
    stopBtn.classList.toggle("hidden", !busy);
    connState.textContent = busy ? "生成中…" : "就绪";
    connState.classList.toggle("busy", busy);
  }

  /* ---------------- backend ---------------- */

  async function loadHealth() {
    try {
      const res = await fetch("health", { cache: "no-store" });
      const data = await res.json();
      const dot = $("statusDot");
      const text = $("statusText");
      const meta = $("statusMeta");
      if (data.cookie_loaded) {
        dot.className = "dot ok";
        text.textContent = "Cookie 已加载";
      } else {
        dot.className = "dot bad";
        text.textContent = "Cookie 缺失";
      }
      loginBtn.textContent = data.cookie_loaded ? "重新登录 MiMo" : "登录 MiMo";
      let host = data.upstream || "";
      try { host = new URL(host).host; } catch (e) {}
      meta.textContent = data.cookie_loaded
        ? host + " · v" + (data.version || "")
        : "请先运行 python scripts/login_capture.py";
      $("versionText").textContent = data.version ? "v" + data.version : "";
      if (!state.settings.model && data.default_model) {
        state.settings.model = data.default_model;
        saveSettings();
        syncUI();
      }
      if (!state.settings.model) state.settings.model = data.default_model || "";
      syncUI();
    } catch (e) {
      $("statusDot").className = "dot bad";
      $("statusText").textContent = "服务不可达";
      $("statusMeta").textContent = "无法连接 " + location.host;
    }
  }

  async function loadModels() {
    const headers = {};
    if (state.key) headers["Authorization"] = "Bearer " + state.key;
    try {
      const res = await fetch("v1/models", { headers });
      if (res.status === 401) { toast("需要访问密钥：请在左侧填写 API_KEY"); return; }
      if (!res.ok) return;
      const data = await res.json();
      const ids = (data.data || []).map((m) => m.id);
      if (!ids.length) return;
      modelSelect.innerHTML = "";
      ids.forEach((id) => {
        const option = document.createElement("option");
        option.value = id;
        option.textContent = id;
        modelSelect.appendChild(option);
      });
      if (!ids.includes(state.settings.model)) {
        state.settings.model = ids[0];
        saveSettings();
      }
      modelSelect.value = state.settings.model;
      syncUI();
    } catch (e) {}
  }

  /* ---------------- browser login ---------------- */

  let loginTimer = null;

  function authHeaders() {
    const headers = {};
    if (state.key) headers["Authorization"] = "Bearer " + state.key;
    return headers;
  }

  function renderLogin(data) {
    if (!data) return;
    if (typeof data.log === "string" && data.log) loginLog.textContent = data.log;
    if (data.running) {
      loginState.textContent = "登录进行中…";
    } else if (data.returncode === 0) {
      loginState.textContent = "已完成";
    } else if (data.returncode == null) {
      loginState.textContent = data.message || "未开始";
    } else {
      loginState.textContent = data.message || "失败";
    }
    loginLog.scrollTop = loginLog.scrollHeight;
    if (!data.running && data.returncode === 0) {
      toast("登录成功，Cookie 已更新");
      loadHealth();
      loadModels();
    }
  }

  async function pollLogin() {
    clearTimeout(loginTimer);
    try {
      const res = await fetch("api/login/status", { headers: authHeaders(), cache: "no-store" });
      if (!res.ok) {
        loginTimer = setTimeout(pollLogin, 2000);
        return;
      }
      const data = await res.json();
      renderLogin(data);
      if (data.running) loginTimer = setTimeout(pollLogin, 1500);
    } catch (e) {
      loginTimer = setTimeout(pollLogin, 2500);
    }
  }

  async function startLogin() {
    loginModal.classList.remove("hidden");
    loginLog.textContent = "正在启动登录脚本…";
    loginState.textContent = "启动中";
    clearTimeout(loginTimer);
    try {
      const res = await fetch("api/login/start", { method: "POST", headers: authHeaders() });
      if (res.status === 401) {
        loginLog.textContent = "需要访问密钥：请在左侧填写 API_KEY 后重试。";
        loginState.textContent = "未授权";
        return;
      }
      if (!res.ok) {
        loginLog.textContent = "启动失败：HTTP " + res.status;
        loginState.textContent = "失败";
        return;
      }
      renderLogin(await res.json());
      pollLogin();
    } catch (e) {
      loginLog.textContent = "无法连接服务：" + ((e && e.message) || e);
      loginState.textContent = "失败";
    }
  }

  function closeLogin() {
    loginModal.classList.add("hidden");
    clearTimeout(loginTimer);
  }

  /* ---------------- paste cookie ---------------- */

  function openCookie() {
    cookieModal.classList.remove("hidden");
    cookieState.textContent = "等待粘贴";
    cookieInput.focus();
  }

  function closeCookie() {
    cookieModal.classList.add("hidden");
  }

  async function saveCookie() {
    const value = (cookieInput.value || "").trim();
    if (!value) {
      cookieState.textContent = "请先粘贴 Cookie";
      return;
    }
    cookieState.textContent = "保存中…";
    try {
      const res = await fetch("api/cookie", {
        method: "POST",
        headers: Object.assign({ "Content-Type": "application/json" }, authHeaders()),
        body: JSON.stringify({ cookie: value })
      });
      let data = null;
      try { data = await res.json(); } catch (e) {}
      if (res.status === 401) {
        cookieState.textContent = "需要访问密钥：请先在左侧填写 API_KEY";
        return;
      }
      if (!res.ok) {
        const message = (data && data.error && data.error.message) || (data && data.detail);
        cookieState.textContent = message || ("保存失败：HTTP " + res.status);
        return;
      }
      cookieState.textContent = "已保存 " + ((data && data.count) || 0) + " 个 Cookie";
      toast("Cookie 已保存并立即生效");
      cookieInput.value = "";
      loadHealth();
      setTimeout(closeCookie, 800);
    } catch (e) {
      cookieState.textContent = "无法连接服务：" + ((e && e.message) || e);
    }
  }

  /* ---------------- chat ---------------- */

  async function send(text) {
    text = (text || "").trim();
    if (!text || state.busy) return;

    const apiMessages = [];
    if ((state.settings.system || "").trim()) {
      apiMessages.push({ role: "system", content: state.settings.system.trim() });
    }
    state.history.forEach((m) => apiMessages.push({ role: m.role, content: m.content }));
    apiMessages.push({ role: "user", content: text });

    addUserMessage(text);
    state.history.push({ role: "user", content: text });
    saveChat();

    inputEl.value = "";
    autoGrow();

    const view = addAssistantMessage();
    const pending = { content: "", reasoning: "", usage: null, finishReason: "" };
    view.contentEl.classList.add("streaming");
    setBusy(true);
    const controller = new AbortController();
    state.controller = controller;

    const paintContent = rafThrottle(() => {
      const stick = nearBottom();
      view.contentEl.innerHTML = renderMarkdown(pending.content);
      if (stick) scrollBottom();
    });
    const paintThink = rafThrottle(() => {
      const stick = nearBottom();
      view.thinkBody.textContent = pending.reasoning;
      if (stick) scrollBottom();
    });

    let upstreamError = null;

    try {
      const payload = {
        model: state.settings.model || undefined,
        stream: state.settings.stream !== false,
        messages: apiMessages,
        mimo: {
          enable_thinking: !!state.settings.thinking,
          web_search: Number(state.settings.webSearch)
        }
      };
      if (payload.stream) payload.stream_options = { include_usage: true };
      const temperature = parseFloat(state.settings.temperature);
      if (Number.isFinite(temperature) && temperature >= 0) payload.temperature = temperature;
      const topP = parseFloat(state.settings.topP);
      if (Number.isFinite(topP) && topP >= 0) payload.top_p = topP;
      const maxTokens = parseInt(state.settings.maxTokens, 10);
      if (Number.isFinite(maxTokens) && maxTokens > 0) payload.max_tokens = maxTokens;

      const headers = { "Content-Type": "application/json", "X-Session-Id": state.sessionId };
      if (state.key) headers["Authorization"] = "Bearer " + state.key;

      const res = await fetch("v1/chat/completions", {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
        signal: controller.signal
      });

      if (!res.ok) {
        let message = "HTTP " + res.status;
        try {
          const data = await res.json();
          if (data && data.error && data.error.message) message = data.error.message;
        } catch (e) {}
        throw new Error(message);
      }

      if (!payload.stream) {
        const data = await res.json();
        const choice = (data.choices && data.choices[0]) || {};
        const message = choice.message || {};
        pending.content = message.content || "";
        pending.reasoning = message.reasoning_content || message.reasoning || "";
        pending.usage = data.usage || null;
        pending.finishReason = choice.finish_reason || "";
        if (pending.reasoning) {
          view.think.classList.remove("hidden");
          view.thinkBody.textContent = pending.reasoning;
        }
      } else {
        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const chunk = await reader.read();
          if (chunk.done) break;
          buffer += decoder.decode(chunk.value, { stream: true });

          let index;
          while ((index = buffer.indexOf("\n\n")) >= 0) {
            const raw = buffer.slice(0, index);
            buffer = buffer.slice(index + 2);
            for (const line of raw.split("\n")) {
              const trimmed = line.trim();
              if (!trimmed.startsWith("data:")) continue;
              const data = trimmed.slice(5).trim();
              if (!data || data === "[DONE]") continue;

              let event;
              try { event = JSON.parse(data); } catch (e) { continue; }
              if (event.error) { upstreamError = event.error.message || "上游返回错误"; continue; }
              if (event.usage) pending.usage = event.usage;

              const choice = event.choices && event.choices[0];
              if (!choice) continue;
              if (choice.finish_reason) pending.finishReason = choice.finish_reason;
              const delta = choice.delta || {};

              const reasoning = delta.reasoning_content != null ? delta.reasoning_content : delta.reasoning;
              if (typeof reasoning === "string" && reasoning) {
                if (view.think.classList.contains("hidden")) view.think.classList.remove("hidden");
                if (!view.think.open) view.think.open = true;
                pending.reasoning += reasoning;
                paintThink();
              }
              if (typeof delta.content === "string" && delta.content) {
                pending.content += delta.content;
                paintContent();
              }
            }
          }
        }
      }

      if (upstreamError) throw new Error(upstreamError);
      finalizeAssistant(view, pending);
    } catch (error) {
      view.contentEl.classList.remove("streaming");
      if (error && error.name === "AbortError") {
        if (pending.content || pending.reasoning) {
          pending.stopped = true;
          finalizeAssistant(view, pending);
        } else {
          view.root.remove();
        }
      } else {
        const message = (error && error.message) || "请求失败";
        view.contentEl.innerHTML = '<div class="error">' + escapeHtml(message) + "</div>";
        view.metaEl.innerHTML = '<span>请求未完成</span>';
        toast(message);
      }
    } finally {
      if (state.controller === controller) state.controller = null;
      setBusy(false);
    }
  }

  /* ---------------- events ---------------- */

  function autoGrow() {
    inputEl.style.height = "auto";
    inputEl.style.height = Math.min(inputEl.scrollHeight, 180) + "px";
  }

  function newChat() {
    if (state.busy && state.controller) state.controller.abort();
    state.sessionId = newSessionId();
    state.history = [];
    store.del("mimo.chat");
    clearMessages();
    showEmpty();
    if (window.innerWidth <= 860) closeSidebar();
    inputEl.focus();
  }

  sendBtn.addEventListener("click", () => send(inputEl.value));
  stopBtn.addEventListener("click", () => { if (state.controller) state.controller.abort(); });
  inputEl.addEventListener("input", autoGrow);
  inputEl.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      send(inputEl.value);
    }
  });

  messagesEl.addEventListener("click", async (event) => {
    const codeBtn = event.target.closest(".copy-code");
    if (codeBtn) {
      const code = decodeURIComponent(codeBtn.dataset.code || "");
      if (await copyText(code)) {
        codeBtn.textContent = "已复制";
        setTimeout(() => { codeBtn.textContent = "复制"; }, 1400);
      } else {
        toast("复制失败");
      }
      return;
    }
    const suggestion = event.target.closest(".suggestion");
    if (suggestion) send(suggestion.dataset.prompt || suggestion.textContent);
  });

  modelSelect.addEventListener("change", () => {
    state.settings.model = modelSelect.value;
    saveSettings();
    syncUI();
  });

  thinkToggle.addEventListener("change", () => {
    state.settings.thinking = thinkToggle.checked;
    saveSettings();
    syncUI();
  });

  thinkChip.addEventListener("click", () => {
    state.settings.thinking = !state.settings.thinking;
    saveSettings();
    syncUI();
  });

  webSearch.addEventListener("change", () => {
    state.settings.webSearch = webSearch.value;
    saveSettings();
    syncUI();
  });

  webChip.addEventListener("click", () => {
    const next = String((Number(state.settings.webSearch) + 1) % 3);
    state.settings.webSearch = next;
    saveSettings();
    syncUI();
  });

  systemPrompt.addEventListener("input", () => {
    state.settings.system = systemPrompt.value;
    saveSettings();
  });

  function bindNumberSetting(element, key) {
    element.addEventListener("input", () => {
      state.settings[key] = element.value.trim();
      saveSettings();
    });
  }
  bindNumberSetting(temperatureEl, "temperature");
  bindNumberSetting(topPEl, "topP");
  bindNumberSetting(maxTokensEl, "maxTokens");
  streamToggle.addEventListener("change", () => {
    state.settings.stream = streamToggle.checked;
    saveSettings();
  });

  apiKeyEl.addEventListener("change", () => {
    state.key = apiKeyEl.value.trim();
    store.set("mimo.key", state.key);
    loadModels();
  });

  $("newBtn").addEventListener("click", newChat);
  $("clearBtn").addEventListener("click", newChat);

  loginBtn.addEventListener("click", startLogin);
  $("loginClose").addEventListener("click", closeLogin);
  $("loginClose2").addEventListener("click", closeLogin);
  loginModal.addEventListener("click", (event) => {
    if (event.target === loginModal) closeLogin();
  });

  cookieBtn.addEventListener("click", openCookie);
  $("cookieClose").addEventListener("click", closeCookie);
  $("cookieCancel").addEventListener("click", closeCookie);
  $("cookieSave").addEventListener("click", saveCookie);
  cookieModal.addEventListener("click", (event) => {
    if (event.target === cookieModal) closeCookie();
  });

  function openSidebar() { sidebar.classList.add("open"); overlay.classList.add("show"); }
  function closeSidebar() { sidebar.classList.remove("open"); overlay.classList.remove("show"); }
  $("menuBtn").addEventListener("click", openSidebar);
  overlay.addEventListener("click", closeSidebar);

  /* ---------------- boot ---------------- */

  (function boot() {
    const savedSettings = store.get("mimo.settings", {});
    state.settings = { ...DEFAULT_SETTINGS, ...(savedSettings || {}) };
    state.key = store.get("mimo.key", "") || "";
    state.sessionId = newSessionId();

    const savedChat = store.get("mimo.chat", null);
    if (savedChat && Array.isArray(savedChat.history) && savedChat.history.length) {
      state.history = savedChat.history;
      if (savedChat.sessionId) state.sessionId = savedChat.sessionId;
    }

    syncUI();
    renderHistory();
    loadHealth().then(loadModels);
    autoGrow();
    inputEl.focus();
  })();
})();
</script>
</body>
</html>
"""


def panel() -> HTMLResponse:
    """Return the built-in chat panel as a self-contained HTML page."""
    return HTMLResponse(content=PAGE)
