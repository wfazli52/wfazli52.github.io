(() => {
  'use strict';
  if (window.__AF_CINEMATIC_A11Y__) return;
  window.__AF_CINEMATIC_A11Y__ = true;

  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let previousFocus = null;
  let directorWasOpen = false;

  function sync(reel) {
    if (!reel) return;

    const scenes = Array.from(reel.querySelectorAll('.cinematic-scene'));
    const progress = Array.from(reel.querySelectorAll('[data-scene-jump]'));
    const pause = reel.querySelector('.cinematic-toggle');
    const exit = reel.querySelector('.cinematic-director-exit');
    const activeIndex = Math.max(0, scenes.findIndex((scene) => scene.classList.contains('is-active')));

    scenes.forEach((scene, index) => {
      const active = index === activeIndex;
      scene.setAttribute('aria-hidden', active ? 'false' : 'true');
      scene.toggleAttribute('inert', !active);
    });

    progress.forEach((button, index) => {
      if (index === activeIndex) button.setAttribute('aria-current', 'step');
      else button.removeAttribute('aria-current');
    });

    if (pause) {
      const paused = pause.textContent?.trim().toUpperCase() === 'PLAY';
      pause.setAttribute('aria-label', paused ? 'Play cinematic autoplay' : 'Pause cinematic autoplay');
      pause.setAttribute('aria-pressed', paused ? 'true' : 'false');
    }

    const directorOpen = reel.classList.contains('is-director');
    if (directorOpen) {
      reel.setAttribute('role', 'dialog');
      reel.setAttribute('aria-modal', 'true');
      reel.setAttribute('aria-label', 'Cinematic portfolio Director Cut');
      if (!directorWasOpen) {
        previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
        requestAnimationFrame(() => exit?.focus({ preventScroll: true }));
      }
    } else {
      reel.removeAttribute('role');
      reel.removeAttribute('aria-modal');
      reel.setAttribute('aria-label', 'Cinematic portfolio summary');
      if (directorWasOpen && previousFocus?.isConnected) {
        requestAnimationFrame(() => previousFocus?.focus({ preventScroll: true }));
      }
    }
    directorWasOpen = directorOpen;
  }

  function attach() {
    const reel = document.querySelector('.cinematic-reel');
    if (!reel) return requestAnimationFrame(attach);

    const pause = reel.querySelector('.cinematic-toggle');
    if (reduce.matches && pause) pause.textContent = 'PLAY';

    sync(reel);
    new MutationObserver(() => sync(reel)).observe(reel, {
      attributes: true,
      subtree: true,
      attributeFilter: ['class'],
      childList: true,
    });

    reduce.addEventListener?.('change', (event) => {
      if (event.matches && pause) pause.textContent = 'PLAY';
      sync(reel);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', attach, { once: true });
  else attach();
})();
