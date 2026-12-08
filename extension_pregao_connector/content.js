// Conector Client-Side Prospect-On: observa novas mensagens no DOM do chat do pregão
// e envia apenas o texto público da mensagem para o endpoint /api/bidding/monitor/event.
(function () {
  const seen = new Set();

  function sendEvent(pncpId, sender, message) {
    chrome.storage.local.get(["prospectApiUrl", "prospectUserId"], (cfg) => {
      const apiUrl = cfg.prospectApiUrl || "http://localhost:8002";
      const userId = cfg.prospectUserId;
      if (!userId) return;
      fetch(`${apiUrl}/api/bidding/monitor/event`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-User-Id": String(userId),
        },
        body: JSON.stringify({
          pncp_id: pncpId || window.location.hostname,
          sender: sender || "Pregoeiro",
          message,
        }),
      }).catch(() => {});
    });
  }

  const observer = new MutationObserver(() => {
    const candidates = document.querySelectorAll("[class*='chat'], [class*='mensagem'], [role='log'] li");
    candidates.forEach((el) => {
      const txt = (el.textContent || "").trim();
      if (txt.length > 10 && !seen.has(txt)) {
        seen.add(txt);
        sendEvent(window.location.hostname, "Chat Portal", txt.slice(0, 400));
      }
    });
  });

  if (document.body) {
    observer.observe(document.body, { childList: true, subtree: true });
  }
})();
