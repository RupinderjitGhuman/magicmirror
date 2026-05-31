// Module renderers — one function per module name
const RENDERERS = {

    clock(data, el) {
        if (data.error) { renderError(el, data.error); return; }
        el.innerHTML =
            `<div class="clock-time">${esc(data.time)}</div>` +
            (data.date ? `<div class="clock-date">${esc(data.date)}</div>` : "");
    },

    weather(data, el) {
        if (data.error) { renderError(el, data.error, data.hint); return; }
        el.innerHTML =
            `<div class="weather-location">${esc(data.location)}</div>` +
            `<div class="weather-main">` +
            `  <span class="weather-icon">${esc(data.icon)}</span>` +
            `  <span class="weather-temp">${esc(String(data.temperature))}${esc(data.unit_symbol)}</span>` +
            `</div>` +
            `<div class="weather-desc">${esc(data.description)}</div>` +
            `<div class="weather-details">` +
            `  💧 ${esc(String(data.humidity))}% &nbsp;|&nbsp; 💨 ${esc(String(data.wind_speed))} m/s` +
            `  &nbsp;|&nbsp; Feels ${esc(String(data.feels_like))}${esc(data.unit_symbol)}` +
            `</div>`;
    },

    compliments(data, el) {
        if (data.error) { renderError(el, data.error); return; }
        const existing = el.querySelector(".compliment-text");
        if (existing && existing.textContent === data.compliment) return;
        el.innerHTML = `<div class="compliment-text">${esc(data.compliment)}</div>`;
    },

    newsfeed(data, el) {
        if (data.error) { renderError(el, data.error, data.hint); return; }
        const items = data.items || [];
        if (!items.length) { renderError(el, "No news items loaded"); return; }

        const hash = items.map(i => i.title).join("|");
        if (el.dataset.hash === hash) return;
        el.dataset.hash = hash;

        el.innerHTML =
            `<div class="news-header">Latest News</div>` +
            items.map(item =>
                `<div class="news-item">` +
                (data.show_source && item.source ? `<div class="news-source">${esc(item.source)}</div>` : "") +
                `<div class="news-title">${esc(item.title)}</div>` +
                `</div>`
            ).join("");
    },

    calendar_module(data, el) {
        if (data.error) { renderError(el, data.error, data.hint); return; }
        const events = data.events || [];
        if (!events.length) { el.innerHTML = `<div class="module-error">No upcoming events</div>`; return; }
        el.innerHTML = events.map(e =>
            `<div class="calendar-event">` +
            `  <div class="calendar-event-date">${esc(e.date)}</div>` +
            `  <div class="calendar-event-title">${esc(e.title)}</div>` +
            `  <div class="calendar-event-cal">${esc(e.calendar)}</div>` +
            `</div>`
        ).join("");
    },

    alert(data, el) {
        const overlay = document.getElementById("alert-overlay");
        const box     = document.getElementById("alert-box");
        const titleEl = document.getElementById("alert-title");
        const msgEl   = document.getElementById("alert-message");

        if (data.active) {
            titleEl.textContent = data.title   || "";
            msgEl.textContent   = data.message || "";
            box.className = "alert-box " + (data.type || "");
            overlay.style.display = "flex";
        } else {
            overlay.style.display = "none";
        }
        el.style.display = "none";
    },

    helloworld(data, el) {
        el.innerHTML = `<div class="helloworld-text">${esc(data.text || "Hello World!")}</div>`;
    },

};

// Clock runs client-side so it stays accurate without constant server calls
function startClientClock() {
    function tick() {
        const now  = new Date();
        const h    = String(now.getHours()).padStart(2, "0");
        const m    = String(now.getMinutes()).padStart(2, "0");
        const timeEl = document.querySelector(".clock-time");
        if (timeEl) timeEl.textContent = `${h}:${m}`;
    }
    tick();
    setInterval(tick, 10000);
}

// Escape special HTML characters to prevent XSS
function esc(str) {
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function renderError(el, msg, hint = "") {
    el.innerHTML =
        `<div class="module-error">${esc(msg)}</div>` +
        (hint ? `<div class="module-hint">${esc(hint)}</div>` : "");
}

function getOrCreateModuleEl(module) {
    const region = document.getElementById(`region-${module.position}`);
    if (!region) return null;

    let wrapper = document.getElementById(`module-${module.name}`);
    if (!wrapper) {
        wrapper = document.createElement("div");
        wrapper.className = "module";
        wrapper.id = `module-${module.name}`;
        region.appendChild(wrapper);
    }
    return wrapper;
}

async function fetchJSON(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
}

async function updateModule(module) {
    const el = getOrCreateModuleEl(module);
    if (!el) return;
    try {
        const data     = await fetchJSON(`/api/${module.name}/data`);
        const renderer = RENDERERS[module.name];
        if (renderer) {
            renderer(data, el);
        } else {
            el.innerHTML = `<pre style="font-size:11px;color:rgba(255,255,255,0.4)">${esc(JSON.stringify(data, null, 2))}</pre>`;
        }
    } catch (err) {
        renderError(el, `${module.name}: ${err.message}`);
    }
}

const POLL_INTERVAL = 5 * 60 * 1000; // 5 minutes

async function init() {
    let modules;
    try {
        modules = await fetchJSON("/api/modules");
    } catch (err) {
        document.body.insertAdjacentHTML("beforeend",
            `<p style="color:red;padding:20px">Failed to load modules: ${err.message}</p>`);
        return;
    }

    // Initial render for all modules
    await Promise.allSettled(modules.map(m => updateModule(m)));

    // Poll every module every 5 minutes
    for (const module of modules) {
        setInterval(() => updateModule(module), POLL_INTERVAL);
    }

    // Clock updates itself every 10 seconds using the browser's own time
    startClientClock();
}

document.addEventListener("DOMContentLoaded", init);
