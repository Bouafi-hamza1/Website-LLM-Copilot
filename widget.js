// Embed with: <script src="https://YOUR_HOST/widget.js" data-api="https://YOUR_HOST"></script>
(function () {
  const api = document.currentScript.dataset.api || "";
  const box = document.createElement("div");
  box.style.cssText = "position:fixed;right:20px;bottom:20px;width:320px;font:14px system-ui;z-index:9999";
  box.innerHTML = `
    <div id="cp-log" style="display:none;height:260px;overflow:auto;background:#fff;border:1px solid #ddd;border-radius:12px 12px 0 0;padding:10px"></div>
    <div style="display:flex;background:#1f3a5f;border-radius:0 0 12px 12px;padding:6px;gap:6px">
      <input id="cp-in" maxlength="500" placeholder="Ask us anything..." style="flex:1;border:0;border-radius:8px;padding:8px">
      <button id="cp-go" style="border:0;border-radius:8px;padding:8px 12px;background:#2f6db5;color:#fff;cursor:pointer">Send</button>
    </div>`;
  document.body.appendChild(box);
  const log = box.querySelector("#cp-log"), input = box.querySelector("#cp-in");
  function add(who, text) {
    log.style.display = "block";
    const p = document.createElement("p");
    p.style.margin = "6px 0";
    p.textContent = who + ": " + text;   // textContent: no HTML injection
    log.appendChild(p); log.scrollTop = log.scrollHeight;
  }
  async function send() {
    const message = input.value.trim(); if (!message) return;
    input.value = ""; add("You", message);
    try {
      const r = await fetch(api + "/api/chat", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({message})});
      if (!r.ok) throw new Error(r.status);
      add("Copilot", (await r.json()).answer);
    } catch (e) { add("Copilot", "Sorry, something went wrong."); }
  }
  box.querySelector("#cp-go").onclick = send;
  input.addEventListener("keydown", e => { if (e.key === "Enter") send(); });
})();
