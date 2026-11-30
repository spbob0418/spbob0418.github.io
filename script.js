const dock = document.querySelector(".dock");
const dockLinks = Array.from(dock.querySelectorAll('a[href^="#"]'));
const sections = dockLinks.map((link) => document.querySelector(link.hash));
let currentSection = 0;
let frameRequested = false;

function updateDock() {
  frameRequested = false;
  const activationLine = window.innerHeight * 0.38;
  const atBottom = Math.ceil(window.scrollY + window.innerHeight) >= document.documentElement.scrollHeight - 1;
  const active = atBottom ? sections.length - 1 :
    sections.findLastIndex((section) => section.getBoundingClientRect().top <= activationLine);
  if (active < 0 || active === currentSection) return;

  dockLinks[currentSection].removeAttribute("aria-current");
  dockLinks[active].setAttribute("aria-current", "location");
  currentSection = active;
}

function scheduleDockUpdate() {
  if (frameRequested) return;
  frameRequested = true;
  requestAnimationFrame(updateDock);
}

window.addEventListener("scroll", scheduleDockUpdate, { passive: true });
window.addEventListener("resize", scheduleDockUpdate);
window.addEventListener("pageshow", scheduleDockUpdate);
updateDock();

const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
if ("IntersectionObserver" in window && !prefersReducedMotion.matches) {
  const reveal = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("is-visible");
      reveal.unobserve(entry.target);
    }
  }, { rootMargin: "0px 0px -28px 0px" });

  for (const element of document.querySelectorAll("[data-reveal]")) {
    reveal.observe(element);
  }
}

const dialog = document.querySelector(".project-dialog");
const projectContent = dialog.querySelector(".project-dialog__content");
const markdownLink = dialog.querySelector(".project-dialog__markdown");
let projectTrigger;
let activeProjectKey;
if (typeof dialog.showModal === "function") {
  for (const link of document.querySelectorAll("[data-project]")) {
    const template = document.getElementById(`project-${link.dataset.project}`);
    if (!template) continue;

    link.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey ||
          event.ctrlKey || event.shiftKey || event.altKey) return;

      event.preventDefault();
      projectTrigger = link;
      activeProjectKey = link.dataset.project;
      projectContent.replaceChildren(template.content.cloneNode(true));
      markdownLink.href = link.href;
      dialog.showModal();
      projectContent.scrollTop = 0;
    });
  }

  dialog.addEventListener("click", (event) => {
    if (event.target !== dialog) return;
    const { left, top, right, bottom } = dialog.getBoundingClientRect();
    if (event.clientX < left || event.clientX > right ||
        event.clientY < top || event.clientY > bottom) {
      dialog.close();
    }
  });

  dialog.addEventListener("close", () => {
    projectTrigger?.focus({ preventScroll: true });
  });
}

// Keep the print-like artwork responsive to the cursor while text stays still.
const posterBanner = document.querySelector('.poster-banner');
const posterArt = posterBanner?.querySelector('.hero__art');
const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
if (posterBanner && posterArt) {
  let posterFrame = 0;
  let posterX = 0;
  let posterY = 0;
  function resetPoster() {
    cancelAnimationFrame(posterFrame);
    posterFrame = 0;
    posterArt.style.removeProperty('--art-x');
    posterArt.style.removeProperty('--art-y');
  }
  posterBanner.addEventListener('pointermove', (event) => {
    if (prefersReducedMotion.matches || !finePointer.matches || event.pointerType !== 'mouse') return;
    const box = posterBanner.getBoundingClientRect();
    posterX = ((event.clientX - box.left) / box.width - .5) * 18;
    posterY = ((event.clientY - box.top) / box.height - .5) * 14;
    if (posterFrame) return;
    posterFrame = requestAnimationFrame(() => {
      posterArt.style.setProperty('--art-x', posterX.toFixed(2) + 'px');
      posterArt.style.setProperty('--art-y', posterY.toFixed(2) + 'px');
      posterFrame = 0;
    });
  }, {passive:true});
  posterBanner.addEventListener('pointerleave', resetPoster);
  prefersReducedMotion.addEventListener('change', resetPoster);
  finePointer.addEventListener('change', resetPoster);
}


// Duplicate only the live display; the saved document keeps one editable label per edge.
for (const rail of document.querySelectorAll('.hero-flow')) {
  const track = rail.querySelector('.hero-flow__track');
  const group = track?.querySelector('.hero-flow__group');
  const label = group?.querySelector('[data-flow-source]');
  if (!track || !group || !label) continue;
  let flowFrame = 0;
  function buildFlow() {
    flowFrame = 0;
    rail.removeAttribute('data-flow-ready');
    track.querySelectorAll('[data-flow-clone]').forEach(node => node.remove());
    if (prefersReducedMotion.matches) return;
    const height = label.getBoundingClientRect().height;
    if (!height || !rail.clientHeight) return;
    const copies = Math.max(1, Math.ceil(rail.clientHeight / height));
    for (let i = 1; i < copies; i++) {
      const copy = label.cloneNode(true);
      copy.removeAttribute('data-flow-source');
      copy.removeAttribute('id');
      copy.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
      copy.setAttribute('data-flow-clone', '');
      copy.setAttribute('aria-hidden', 'true');
      group.append(copy);
    }
    const repeated = group.cloneNode(true);
    repeated.querySelectorAll('[data-flow-source]').forEach(node => node.removeAttribute('data-flow-source'));
    repeated.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
    repeated.setAttribute('data-flow-clone', '');
    repeated.setAttribute('aria-hidden', 'true');
    track.append(repeated);
    rail.style.setProperty('--flow-duration', (group.getBoundingClientRect().height / 19).toFixed(2) + 's');
    rail.setAttribute('data-flow-ready', '');
  }
  function scheduleFlow() {
    if (!flowFrame) flowFrame = requestAnimationFrame(buildFlow);
  }
  if ('ResizeObserver' in window) {
    const observer = new ResizeObserver(scheduleFlow);
    observer.observe(rail);
    observer.observe(label);
  } else window.addEventListener('resize', scheduleFlow, {passive:true});
  prefersReducedMotion.addEventListener('change', scheduleFlow);
  document.fonts.ready.then(scheduleFlow);
  scheduleFlow();
}


// The local preview regenerates this portable feed whenever Markdown changes.
// A classic script also keeps file:// snapshots usable without fetch/CORS.
const projectVersions = new Map();
const updateStatus = document.createElement('span');
updateStatus.className = 'project-update-status';
updateStatus.setAttribute('role', 'status');
updateStatus.hidden = true;
dialog.querySelector('.project-dialog__toolbar').insertBefore(updateStatus, dialog.querySelector('form'));
window.portfolioApplyProjects = ({projects = {}, errors = {}}) => {
  for (const [key, item] of Object.entries(projects)) {
    const template = document.getElementById(`project-${key}`);
    if (!template || projectVersions.get(key) === item.version) continue;
    template.innerHTML = item.html;
    projectVersions.set(key, item.version);
    if (dialog.open && activeProjectKey === key) {
      const previousScroll = projectContent.scrollTop;
      const expanded = new Set([...projectContent.querySelectorAll('details[open]')].map(item => item.querySelector('summary')?.textContent));
      projectContent.replaceChildren(template.content.cloneNode(true));
      for (const item of projectContent.querySelectorAll('details')) {
        if (expanded.has(item.querySelector('summary')?.textContent)) item.open = true;
      }
      projectContent.scrollTop = previousScroll;
    }
  }
  updateStatus.hidden = !errors[activeProjectKey];
  updateStatus.textContent = errors[activeProjectKey] ? 'Update paused: check the Markdown image paths.' : '';
};
let projectFeedPending = false;
function refreshProjectFeed() {
  if (projectFeedPending || document.hidden) return;
  projectFeedPending = true;
  const feed = document.createElement('script');
  feed.src = `project-data.js?v=${Date.now()}`;
  const finish = () => { projectFeedPending = false; feed.remove(); };
  feed.onload = finish;
  feed.onerror = finish;
  document.body.append(feed);
}
refreshProjectFeed();
if (['localhost', '127.0.0.1', '[::1]'].includes(location.hostname)) setInterval(refreshProjectFeed, 1000);
document.addEventListener('visibilitychange', refreshProjectFeed);
