// ==UserScript==
// @name         MiMo Cookie 提取（Via / 油猴）
// @namespace    https://github.com/gfriendyelin/free-mimo-api-docker
// @version      1.0.0
// @description  在 MiMo Studio 页面生成可粘贴到 Free MiMo API 面板的 Cookie 头
// @match        https://mimo.mi.com/studio/*
// @match        https://mimo.mi.com/studio
// @match        https://aistudio.xiaomimimo.com/*
// @grant        GM_setClipboard
// @grant        GM_cookie
// @run-at       document-idle
// ==/UserScript==
(function () {
  "use strict";

  var BTN_ID = "mimo-cookie-helper-btn";
  var MASK_ID = "mimo-cookie-helper-mask";
  var REQUIRED = ["mimo-mi-st_serviceToken", "userId"];
  var LEGACY_TOKEN = "xiaomichatbot_serviceToken";
  var BLACKLIST = ["passToken", "pToken"];

  var CSS = [
    "#" + BTN_ID + "{position:fixed;right:14px;bottom:88px;z-index:2147483647;",
    "padding:10px 14px;border:0;border-radius:999px;background:#ff8a3d;color:#1a1208;",
    "font:600 13px/1.2 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;",
    "box-shadow:0 6px 20px rgba(0,0,0,.35);cursor:pointer}",
    "#" + MASK_ID + "{position:fixed;top:0;left:0;right:0;bottom:0;z-index:2147483647;",
    "background:rgba(0,0,0,.58);display:flex;align-items:flex-end;justify-content:center;",
    "padding:16px;box-sizing:border-box}",
    ".mimo-cookie-card{width:100%;max-width:560px;max-height:86vh;overflow:auto;",
    "background:#151a23;color:#e7eaf0;border:1px solid #2a3241;border-radius:14px;",
    "padding:16px;box-sizing:border-box;font:13px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}",
    ".mimo-cookie-card h3{margin:0 0 8px;font-size:15px}",
    ".mimo-cookie-status{margin:0 0 8px;color:#b8c0cf;font-size:12px}",
    ".mimo-cookie-warn{color:#ffb4a2}",
    ".mimo-cookie-text{width:100%;height:120px;box-sizing:border-box;resize:vertical;",
    "background:#0c0f15;color:#e7eaf0;border:1px solid #2a3241;border-radius:9px;",
    "padding:9px 10px;font:12px/1.5 ui-monospace,Menlo,Consolas,monospace;word-break:break-all}",
    ".mimo-cookie-actions{display:flex;gap:8px;margin-top:10px}",
    ".mimo-cookie-actions button{flex:1;padding:9px 10px;border-radius:9px;border:1px solid #2a3241;",
    "background:#1d2430;color:#e7eaf0;font:600 13px/1.2 inherit;cursor:pointer}",
    ".mimo-cookie-actions button.primary{background:#ff8a3d;border-color:#ff8a3d;color:#1a1208}",
    ".mimo-cookie-note{margin:10px 0 0;color:#9aa4b5;font-size:12px;line-height:1.6}",
    ".mimo-cookie-note code{color:#ffcf9e}"
  ].join("");

  function addStyle() {
    if (document.getElementById("mimo-cookie-helper-style")) return;
    var style = document.createElement("style");
    style.id = "mimo-cookie-helper-style";
    style.textContent = CSS;
    (document.head || document.documentElement).appendChild(style);
  }

  function parseDocumentCookies() {
    return document.cookie.split(";").map(function (part) {
      var index = part.indexOf("=");
      if (index < 0) return null;
      return {
        name: part.slice(0, index).trim(),
        value: part.slice(index + 1).trim()
      };
    }).filter(function (item) {
      return item && item.name;
    });
  }

  function gmCookieList() {
    return new Promise(function (resolve, reject) {
      if (typeof GM_cookie === "undefined" || typeof GM_cookie.list !== "function") {
        reject(new Error("GM_cookie unavailable"));
        return;
      }
      try {
        GM_cookie.list({ url: location.href }, function (cookies, error) {
          if (error) reject(error);
          else resolve(Array.isArray(cookies) ? cookies : []);
        });
      } catch (error) {
        reject(error);
      }
    });
  }

  async function collect() {
    var cookies = parseDocumentCookies();
    var source = "document.cookie";
    try {
      var privileged = await gmCookieList();
      if (privileged.length) {
        cookies = privileged;
        source = "GM_cookie";
      }
    } catch (error) {
      // Via and most mobile script engines only expose document.cookie.
    }

    var merged = new Map();
    cookies.forEach(function (cookie) {
      if (!cookie || !cookie.name || BLACKLIST.indexOf(cookie.name) >= 0) return;
      merged.set(cookie.name, String(cookie.value == null ? "" : cookie.value));
    });

    return {
      source: source,
      cookies: Array.from(merged.entries()).map(function (entry) {
        return { name: entry[0], value: entry[1] };
      })
    };
  }

  function buildHeader(cookies) {
    return cookies.map(function (cookie) {
      return cookie.name + "=" + cookie.value;
    }).join("; ");
  }

  function copyText(text) {
    if (typeof GM_setClipboard === "function") {
      GM_setClipboard(text);
      return Promise.resolve(true);
    }
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () {
        return true;
      }).catch(function () {
        return false;
      });
    }
    return new Promise(function (resolve) {
      var area = document.createElement("textarea");
      area.value = text;
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try {
        ok = document.execCommand("copy");
      } catch (error) {
        ok = false;
      }
      area.remove();
      resolve(ok);
    });
  }

  function showPanel(header, info) {
    var old = document.getElementById(MASK_ID);
    if (old) old.remove();

    var mask = document.createElement("div");
    mask.id = MASK_ID;

    var card = document.createElement("div");
    card.className = "mimo-cookie-card";

    var title = document.createElement("h3");
    title.textContent = "MiMo Cookie";

    var status = document.createElement("div");
    status.className = "mimo-cookie-status";
    status.textContent = "读取到 " + info.cookies.length + " 个 Cookie，来源：" + info.source;

    var textarea = document.createElement("textarea");
    textarea.className = "mimo-cookie-text";
    textarea.readOnly = true;
    textarea.value = header || "（没有读到 Cookie）";

    var actions = document.createElement("div");
    actions.className = "mimo-cookie-actions";

    var copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "primary";
    copyBtn.textContent = "复制 Cookie";
    copyBtn.addEventListener("click", async function () {
      var ok = await copyText(header);
      copyBtn.textContent = ok ? "已复制" : "复制失败，请长按选择";
      setTimeout(function () {
        copyBtn.textContent = "复制 Cookie";
      }, 1600);
    });

    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.textContent = "关闭";
    closeBtn.addEventListener("click", function () {
      mask.remove();
    });

    actions.appendChild(copyBtn);
    actions.appendChild(closeBtn);

    var note = document.createElement("div");
    note.className = "mimo-cookie-note";

    if (info.missing.length) {
      note.className += " mimo-cookie-warn";
      note.textContent = "缺少：" + info.missing.join("、") + "。";
      if (info.missing.indexOf("mimo-mi-st_serviceToken") >= 0) {
        note.textContent += "如果它存在但没读到，通常是 HttpOnly：Via 的页面脚本无法读取。" +
          "请改用桌面浏览器 DevTools → Network → 任意请求 → 复制 Cookie 头，" +
          "或使用支持 Cookie-Editor 扩展的浏览器导出。";
      }
    } else {
      note.textContent = "复制后打开 Free MiMo API 面板 → 「粘贴 Cookie」→ 保存，立即生效。";
    }

    card.appendChild(title);
    card.appendChild(status);
    card.appendChild(textarea);
    card.appendChild(actions);
    card.appendChild(note);
    mask.appendChild(card);

    mask.addEventListener("click", function (event) {
      if (event.target === mask) mask.remove();
    });

    document.body.appendChild(mask);
  }

  async function run() {
    var info = await collect();
    var header = buildHeader(info.cookies);
    var names = new Set(info.cookies.map(function (cookie) {
      return cookie.name;
    }));
    info.missing = REQUIRED.filter(function (name) {
      return !names.has(name);
    });
    if (info.missing.indexOf("mimo-mi-st_serviceToken") >= 0 && names.has(LEGACY_TOKEN)) {
      info.missing = info.missing.filter(function (name) {
        return name !== "mimo-mi-st_serviceToken";
      });
    }
    showPanel(header, info);
  }

  function mount() {
    if (document.getElementById(BTN_ID)) return;
    if (!document.body) return;
    addStyle();
    var button = document.createElement("button");
    button.id = BTN_ID;
    button.type = "button";
    button.textContent = "获取 MiMo Cookie";
    button.addEventListener("click", function () {
      run().catch(function (error) {
        alert("读取 Cookie 失败：" + (error && error.message ? error.message : error));
      });
    });
    document.body.appendChild(button);
  }

  addStyle();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
  // The site is a SPA; keep the button after route changes.
  setInterval(mount, 3000);
})();
