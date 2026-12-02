/* GitHub Pages project-path navigation, without Framer hosting or editor services. */
(() => {
  const base = "/daydreamer-site";
  const sourceHost = "abundant-customers-510927.framer.app";
  const download = "https://github.com/hellojulian/daydreamer-releases/releases/download/v0.1.3/daydreamer-0.1.3-arm64.dmg";
  const normalise = (href) => {
    if (!href || /^(mailto:|tel:|javascript:)/i.test(href)) return null;
    // Framer emits ./privacy from extensionless routes; Pages uses directories.
    const url = new URL(href, href.startsWith("./") ? location.origin + base + "/" : location.href);
    if (url.origin !== location.origin && url.hostname !== sourceHost) return null;
    if (!url.pathname.startsWith(base + "/") && url.pathname !== base) {
      url.pathname = base + (url.pathname.startsWith("/") ? url.pathname : "/" + url.pathname);
    }
    url.protocol = location.protocol;
    url.host = location.host;
    if (!/\.[a-z0-9]+$/i.test(url.pathname) && !url.pathname.endsWith("/")) url.pathname += "/";
    return url;
  };

  // Keep Motion's pointer-up routing from racing with native page navigation.
  for (const type of ["pointerdown", "pointerup"]) {
    window.addEventListener(type, (event) => {
      const a = event.target.closest?.("a[href]");
      if (a && normalise(a.getAttribute("href"))) event.stopImmediatePropagation();
    }, true);
  }

  document.addEventListener("click", (event) => {
    const a = event.target.closest?.("a[href]");
    if (!a) return;
    const url = normalise(a.getAttribute("href"));
    if (!url) return;
    a.href = url.href;
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || a.target === "_blank" || a.hasAttribute("download")) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (url.pathname === location.pathname && url.hash) {
      const target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      history.pushState(null, "", url.href);
      target?.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });
    } else {
      location.assign(url.href);
    }
  }, true);

  // GitHub Pages has no Framer form backend. Let the visitor send via their email app.
  document.addEventListener("submit", (event) => {
    if (!location.pathname.startsWith(base + "/contact")) return;
    const form = event.target;
    if (!(form instanceof HTMLFormElement) || !form.reportValidity()) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    const field = (name) => form.querySelector(`[name="${name}"]:not([tabindex="-1"])`)?.value || "";
    const body = [field("message"), "", `Name: ${field("name")}`, `Email: ${field("email")}`, `Website: ${field("website")}`].join("\n");
    location.href = "mailto:hi@studiohola.au?subject=" + encodeURIComponent("Daydreamer enquiry") + "&body=" + encodeURIComponent(body);
  }, true);

  const repair = () => {
    if (document.title.includes("Tidemark Framer SaaS Template")) {
      document.title = document.title.replace("Tidemark Framer SaaS Template", "Daydreamer");
    }
    document.querySelectorAll("a[href]").forEach((a) => {
      if (/^(Download Daydreamer for Mac|Download for Mac|Start free today)$/i.test(a.textContent.trim())) {
        if (a.href !== download) a.href = download;
        return;
      }
      const url = normalise(a.getAttribute("href"));
      if (url && a.href !== url.href) a.href = url.href;
    });
    document.getElementById("__framer-badge-container")?.remove();
    if (location.pathname.startsWith(base + "/contact")) {
      document.querySelectorAll('button[type="submit"]').forEach((button) => {
        const label = button.querySelector("p") || button;
        if (label.textContent !== "Open email app") label.textContent = "Open email app";
      });
      document.querySelectorAll("p").forEach((p) => {
        if (p.textContent.startsWith("Questions about plans, a demo for your team")) {
          p.textContent = "Questions about Daydreamer? Write to hi@studiohola.au, or use this form to open a message in your email app.";
        }
      });
    }
  };
  document.addEventListener("DOMContentLoaded", () => {
    repair();
    let scheduled = false;
    new MutationObserver(() => {
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(() => { scheduled = false; repair(); });
    }).observe(document.body, { childList: true, subtree: true });
  });
})();
