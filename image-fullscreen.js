/* image-fullscreen.js v1 (Mantra, 30.11.2026) - MANTRA_MANIFEST kits/image-full-screen. No dependencies.
   Include once, anywhere in the page. Every picture opens full screen on click, tap, Enter or Space.
   Escape, a click/tap, or the X returns to the same place. Left/Right (buttons, swipe) move between pictures.
   Automatic: <img> and inline <svg> shown at 48 px / 200 px or more, not inside a link or button.
   data-fs            on any element: include it (a CSS background picture, a small or linked image)
   data-fs="off"      leave this element and everything in it alone
   data-fs-src="url"  open this larger file instead
   data-fs-from="sel" open the picture of another element already in the page (no second copy of the data) */
(function () {
  "use strict";
  if (window.imageFullScreen) return;
  var CONTROL = "a[href],button,summary,label,[onclick]";
  var dlg, stage, count, prevB, nextB, list = [], at = 0, origin = null, place = null, oldOverflow = "", touch = null, swiped = false;

  function bgUrl(el) {
    var m = /url\(\s*(["']?)(.*?)\1\s*\)/.exec(getComputedStyle(el).backgroundImage || "");
    return m ? m[2] : "";
  }
  function isPic(el) { var t = el.tagName.toLowerCase(); return t === "img" || t === "svg"; }
  function eligible(el) {
    if (el.closest('[data-fs="off"],.ifs')) return false;
    if (!el.getClientRects().length) return false;
    if (el.hasAttribute("data-fs") || el.hasAttribute("data-fs-src") || el.hasAttribute("data-fs-from")) return true;
    if (!isPic(el) || el.closest(CONTROL) || el.parentElement.closest("svg")) return false;
    var r = el.getBoundingClientRect(), min = el.tagName.toLowerCase() === "svg" ? 200 : 48;
    return r.width >= min && r.height >= min;
  }
  function all() {
    return Array.prototype.filter.call(document.querySelectorAll("img,svg,[data-fs],[data-fs-src],[data-fs-from]"), eligible);
  }
  function label(el) {
    var img = el.querySelector && !isPic(el) ? el.querySelector("img") : null;
    return el.getAttribute("data-fs-label") || el.getAttribute("alt") || el.getAttribute("aria-label") || (img && img.alt) || "picture";
  }
  function picture(el, depth) {
    var from = el.getAttribute("data-fs-from"), src = el.getAttribute("data-fs-src"), other = from && document.querySelector(from), n;
    if (other && !depth) return picture(other, 1);
    if (!src) {
      var tag = el.tagName.toLowerCase();
      if (tag === "svg") {
        n = el.cloneNode(true);
        if (!n.getAttribute("viewBox")) { var r = el.getBoundingClientRect(); n.setAttribute("viewBox", "0 0 " + r.width + " " + r.height); }
        ["width", "height", "style", "class", "tabindex", "role"].forEach(function (a) { n.removeAttribute(a); });
        n.setAttribute("role", "img");
        n.setAttribute("aria-label", label(el));
        return n;
      }
      src = tag === "img" ? (el.currentSrc || el.src) : bgUrl(el) || (el.querySelector("img") || {}).src;
    }
    n = new Image();
    n.src = src || "";
    n.alt = label(el);
    return n;
  }
  function show(i) {
    at = (i + list.length) % list.length;
    stage.textContent = "";
    stage.appendChild(picture(list[at]));
    count.textContent = list.length > 1 ? (at + 1) + " / " + list.length : "";
    prevB.hidden = nextB.hidden = list.length < 2;
  }
  function open(el) {
    list = all();
    var i = list.indexOf(el);
    if (i < 0) { list = [el]; i = 0; }
    origin = el;
    place = { x: window.scrollX, y: window.scrollY };
    oldOverflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = "hidden";
    show(i);
    dlg.showModal();
    dlg.focus();
  }
  function close() { if (dlg.open) dlg.close(); }
  function closed() {
    document.documentElement.style.overflow = oldOverflow;
    stage.textContent = "";
    if (origin && origin.focus) {
      var f = origin.hasAttribute("tabindex") ? origin : origin.querySelector(":scope > .ifs-open");
      if (f) f.focus({ preventScroll: true });
    }
    var back = function () { window.scrollTo({ left: place.x, top: place.y, behavior: "instant" }); };
    back();
    requestAnimationFrame(back);
  }
  function button(cls, text, name, fn) {
    var b = document.createElement("button");
    b.type = "button"; b.className = cls; b.textContent = text; b.setAttribute("aria-label", name); b.title = name;
    b.addEventListener("click", function (e) { e.stopPropagation(); fn(); });
    return b;
  }
  function decorate() {
    all().forEach(function (el) {
      if (el.__ifs) return;
      el.__ifs = true;
      el.classList.add("ifs-can");
      if (isPic(el)) {
        if (el.closest(CONTROL)) return;
        el.setAttribute("tabindex", "0");
        el.setAttribute("role", "button");
        el.setAttribute("aria-label", "Open full screen: " + label(el));
      } else {
        /* a block with text on a picture keeps its meaning; it gets its own visible button */
        if (getComputedStyle(el).position === "static") el.style.position = "relative";
        var b = button("ifs-open", "⛶", "Open full screen: " + label(el), function () { open(el); });
        el.appendChild(b);
      }
    });
  }
  function init() {
    var css = document.createElement("style");
    css.textContent =
      ".ifs-can{cursor:zoom-in}" +
      ".ifs-can:focus-visible,.ifs-open:focus-visible{outline:3px solid #e0a64b;outline-offset:2px}" +
      ".ifs-open{position:absolute;top:12px;right:12px;z-index:3;width:44px;height:44px;border:0;border-radius:50%;background:rgba(0,0,0,.55);color:#fff;font:22px/44px sans-serif;padding:0;cursor:zoom-in}" +
      ".ifs{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;background:rgba(0,0,0,.96);color:#fff;overflow:hidden;cursor:zoom-out;outline:0;touch-action:pinch-zoom}" +
      ".ifs::backdrop{background:#000}" +
      ".ifs-stage{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}" +
      ".ifs-stage>img,.ifs-stage>svg{display:block;width:100%;height:100%;max-width:none;object-fit:contain;border:0;border-radius:0;margin:0}" +
      ".ifs button:not([hidden]){position:absolute;z-index:1;display:block;width:48px;height:48px;padding:0;border:0;border-radius:50%;background:rgba(20,20,20,.65);color:#fff;font:26px/48px -apple-system,Helvetica,Arial,sans-serif;text-align:center;cursor:pointer}" +
      ".ifs button:focus-visible{outline:3px solid #e0a64b}" +
      ".ifs .ifs-x{top:calc(12px + env(safe-area-inset-top,0px));right:12px}" +
      ".ifs .ifs-prev{left:10px;top:calc(50% - 24px)}.ifs .ifs-next{right:10px;top:calc(50% - 24px)}" +
      ".ifs-count{position:absolute;left:14px;top:calc(26px + env(safe-area-inset-top,0px));font:13px/1 -apple-system,Helvetica,Arial,sans-serif;opacity:.75;text-shadow:0 0 4px #000;z-index:1}" +
      "@media print{.ifs-open{display:none}}";
    document.head.appendChild(css);
    dlg = document.createElement("dialog");
    dlg.className = "ifs";
    dlg.tabIndex = -1;
    dlg.setAttribute("aria-label", "Picture, full screen. Escape closes, arrows move.");
    stage = document.createElement("div"); stage.className = "ifs-stage";
    count = document.createElement("div"); count.className = "ifs-count"; count.setAttribute("aria-live", "polite");
    prevB = button("ifs-prev", "‹", "Previous picture", function () { show(at - 1); });
    nextB = button("ifs-next", "›", "Next picture", function () { show(at + 1); });
    [stage, count, prevB, nextB, button("ifs-x", "✕", "Close (Escape)", close)].forEach(function (n) { dlg.appendChild(n); });
    document.body.appendChild(dlg);
    dlg.addEventListener("close", closed);
    dlg.addEventListener("click", function () { if (swiped) { swiped = false; return; } close(); });
    dlg.addEventListener("touchstart", function (e) {
      swiped = false;
      touch = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
    }, { passive: true });
    dlg.addEventListener("touchend", function (e) {
      if (!touch || (window.visualViewport && window.visualViewport.scale > 1.05)) return;
      var dx = e.changedTouches[0].clientX - touch.x, dy = e.changedTouches[0].clientY - touch.y;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5 && list.length > 1) { swiped = true; show(at + (dx < 0 ? 1 : -1)); }
      touch = null;
    }, { passive: true });
    /* capture phase on window: page shortcuts stay quiet while a picture is open */
    window.addEventListener("keydown", function (e) {
      if (dlg.open) {
        if (e.key === "Escape") close();
        else if (e.key === "ArrowLeft" && list.length > 1) show(at - 1);
        else if (e.key === "ArrowRight" && list.length > 1) show(at + 1);
        else if (e.key === "Tab" || e.key === "Enter" || e.key === " ") { e.stopPropagation(); return; }
        else return;
        e.preventDefault(); e.stopPropagation();
        return;
      }
      var el = e.target;
      if ((e.key === "Enter" || e.key === " ") && !e.metaKey && !e.ctrlKey && !e.altKey && el.classList && el.classList.contains("ifs-can") && isPic(el)) {
        e.preventDefault(); open(el);
      }
    }, true);
    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || dlg.contains(e.target)) return;
      var el = e.target;
      while (el && el !== document.body && el !== document.documentElement) {
        if (el.matches("img,svg,[data-fs],[data-fs-src],[data-fs-from]") && eligible(el)) {
          e.preventDefault(); open(el); return;
        }
        if (el.matches(CONTROL + ",input,select,textarea,video,audio")) return;
        el = el.parentElement;
      }
    });
    decorate();
    window.addEventListener("load", decorate);
    var wait = 0;
    new MutationObserver(function () { clearTimeout(wait); wait = setTimeout(decorate, 200); }).observe(document.body, { childList: true, subtree: true });
    document.addEventListener("load", function (e) { if (e.target.tagName === "IMG") decorate(); }, true);
  }
  window.imageFullScreen = { open: function (el) { open(el); }, close: function () { close(); }, refresh: function () { decorate(); } };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
