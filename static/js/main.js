/* =====================================================
   KriptoClassical — main.js
   ===================================================== */

const algorithmSelect = document.getElementById('algorithmSelect');
const panels          = document.querySelectorAll('.key-panel');
const themeToggle     = document.getElementById('themeToggle');
const themeIcon       = document.getElementById('themeIcon');
const themeLabel      = document.getElementById('themeLabel');
const cipherForm      = document.getElementById('cipherForm');
const submitBtn       = document.getElementById('submitBtn');
const loadingOverlay  = document.getElementById('loadingOverlay');
const scrollTopBtn    = document.getElementById('scrollTop');

/* ──────────────────────────────────────────────
   PANEL SWITCHING — smooth animated transitions
   ────────────────────────────────────────────── */
let activePanelKey = null;

function syncPanels(animate = true) {
  const current = algorithmSelect.value;
  if (current === activePanelKey) return;
  activePanelKey = current;

  panels.forEach(panel => {
    const isTarget = panel.dataset.key === current;

    if (isTarget) {
      // Show with enter animation
      panel.classList.remove('d-none', 'panel-exit');
      if (animate) {
        panel.classList.add('panel-enter');
        panel.addEventListener('animationend', () => panel.classList.remove('panel-enter'), { once: true });
      }
    } else {
      if (!panel.classList.contains('d-none')) {
        if (animate) {
          panel.classList.add('panel-exit');
          panel.addEventListener('animationend', () => {
            panel.classList.add('d-none');
            panel.classList.remove('panel-exit');
          }, { once: true });
        } else {
          panel.classList.add('d-none');
        }
      }
    }
  });
}

algorithmSelect?.addEventListener('change', () => syncPanels(true));

/* ──────────────────────────────────────────────
   THEME (Dark / Light)
   ────────────────────────────────────────────── */
function setTheme(theme) {
  document.documentElement.setAttribute('data-bs-theme', theme);
  localStorage.setItem('theme', theme);
  if (theme === 'dark') {
    themeIcon.textContent  = '☀️';
    themeLabel.textContent = 'Light Mode';
  } else {
    themeIcon.textContent  = '🌙';
    themeLabel.textContent = 'Dark Mode';
  }
}

themeToggle?.addEventListener('click', () => {
  const current = document.documentElement.getAttribute('data-bs-theme') || 'light';
  setTheme(current === 'dark' ? 'light' : 'dark');
});

/* ──────────────────────────────────────────────
   LOADING OVERLAY on form submit
   ────────────────────────────────────────────── */
cipherForm?.addEventListener('submit', (e) => {
  // Basic HTML5 validation check
  if (!cipherForm.checkValidity()) return;

  // Show overlay
  loadingOverlay?.classList.add('show');

  // Animate button
  if (submitBtn) {
    submitBtn.classList.add('loading');
    submitBtn.innerHTML = '<span class="btn-spinner"></span> Menghitung...';
  }
});

/* ──────────────────────────────────────────────
   COPY TO CLIPBOARD
   ────────────────────────────────────────────── */
function copyResult(btn, text) {
  navigator.clipboard.writeText(text).then(() => {
    btn.textContent = '✅ Tersalin!';
    btn.classList.add('copied');
    setTimeout(() => {
      btn.textContent = '📋 Salin';
      btn.classList.remove('copied');
    }, 2000);
  }).catch(() => {
    // Fallback
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.cssText = 'position:fixed;opacity:0';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    btn.textContent = '✅ Tersalin!';
    btn.classList.add('copied');
    setTimeout(() => {
      btn.textContent = '📋 Salin';
      btn.classList.remove('copied');
    }, 2000);
  });
}
window.copyResult = copyResult;

// Delegate click for all copy buttons (no inline onclick to avoid escaping issues)
document.addEventListener('click', (e) => {
  const btn = e.target?.closest?.('.copy-btn');
  if (!btn) return;
  let text = btn.getAttribute('data-copy-text');
  if (text == null) {
    // Fallback: ambil teks hasil yang ditampilkan
    const box = btn.closest?.('.result-box');
    const src = box?.querySelector?.('.result-value');
    text = src?.textContent;
  }
  if (text == null) return;
  copyResult(btn, text);
});

/* ──────────────────────────────────────────────
   SCROLL TO TOP BUTTON
   ────────────────────────────────────────────── */
window.addEventListener('scroll', () => {
  if (window.scrollY > 300) {
    scrollTopBtn?.classList.add('visible');
  } else {
    scrollTopBtn?.classList.remove('visible');
  }
}, { passive: true });

scrollTopBtn?.addEventListener('click', () => {
  window.scrollTo({ top: 0, behavior: 'smooth' });
});

/* ──────────────────────────────────────────────
   STAGGERED TABLE ROW ANIMATION
   ────────────────────────────────────────────── */
function animateTableRows() {
  const rows = document.querySelectorAll('tbody tr');
  rows.forEach((row, i) => {
    row.style.animationDelay = `${i * 0.05}s`;
  });
}

/* ──────────────────────────────────────────────
   INIT
   ────────────────────────────────────────────── */
(function init() {
  setTheme(localStorage.getItem('theme') || 'light');
  syncPanels(false);
  animateTableRows();

  // Hide overlay in case back button is used
  window.addEventListener('pageshow', () => {
    loadingOverlay?.classList.remove('show');
    if (submitBtn) {
      submitBtn.classList.remove('loading');
      submitBtn.innerHTML = 'Hitung Sekarang';
    }
  });
})();
