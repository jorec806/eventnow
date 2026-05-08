(function () {
  const widget = document.querySelector("[data-ai-assistant]");
  if (!widget) {
    return;
  }

  const toggle = widget.querySelector("[data-ai-toggle]");
  const panel = widget.querySelector("[data-ai-panel]");
  const closeButton = widget.querySelector("[data-ai-close]");
  const input = widget.querySelector("#aiAssistantInput");
  const body = widget.querySelector("#aiAssistantBody");
  const messages = widget.querySelector("#aiAssistantMessages");

  function setPanelOpen(isOpen) {
    panel.hidden = !isOpen;
    toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");

    if (isOpen) {
      input.focus();
      body.scrollTop = body.scrollHeight;
    } else {
      toggle.focus();
    }
  }

  toggle.addEventListener("click", function () {
    setPanelOpen(panel.hidden);
  });

  closeButton.addEventListener("click", function () {
    setPanelOpen(false);
  });

  document.body.addEventListener("htmx:afterSwap", function (event) {
    if (event.detail.target !== messages) {
      return;
    }

    body.scrollTop = body.scrollHeight;
    input.focus();
  });
})();
