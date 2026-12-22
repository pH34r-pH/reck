// Before first paint, so a chosen theme does not flash.
try { const t = localStorage.getItem("reck-light"); if (t) document.documentElement.dataset.theme = t } catch {}
