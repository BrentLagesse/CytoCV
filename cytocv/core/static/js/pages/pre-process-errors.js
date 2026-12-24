  // Upload-preparation validation errors are stored by experiment.js before the
  // redirect and rendered once on the preprocess page.
  document.addEventListener("DOMContentLoaded", () => {
    const raw = sessionStorage.getItem("dvErrors");
    if (!raw) return;
    let lines = [];
    try {
      lines = JSON.parse(raw) || [];
    } catch (err) {
      sessionStorage.removeItem("dvErrors");
      return;
    }
    sessionStorage.removeItem("dvErrors");
    if (!Array.isArray(lines) || lines.length === 0) return;

    let container = document.querySelector(".message-container.dv-overlay");
    if (!container) {
      container = document.createElement("div");
      container.className = "message-container dv-overlay";
      document.body.appendChild(container);
    }

    const key = lines.filter((line) => line).join("\n").trim() || "dv-errors";
    const existing = Array.from(
      container.querySelectorAll(".message.dv-error")
    ).some((msg) => msg.dataset.key === key);
    if (existing) return;

    const message = window.CytoCVUploadErrors.createMessage(lines, key);
    container.prepend(message);
    setTimeout(() => message.remove(), 60000);
  });
