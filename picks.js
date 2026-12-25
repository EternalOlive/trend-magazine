(() => {
  'use strict';

  const KEY = 'tm.picks.v1';
  const BUTTON_CLASS = 'tm-pick';

  const read = () => {
    try {
      const value = JSON.parse(localStorage.getItem(KEY) || '[]');
      return Array.isArray(value) ? value : [];
    } catch {
      return [];
    }
  };

  const write = (items) => {
    localStorage.setItem(KEY, JSON.stringify(items));
    if (window.parent !== window) {
      window.parent.postMessage('tm:picks', location.origin);
    }
  };

  const text = (root, selector) =>
    (root.querySelector(selector)?.textContent || '').trim();

  const isSaved = (id) => read().some((item) => item.id === id);

  const updateButton = (button, id) => {
    const saved = isSaved(id);
    button.classList.toggle('is-saved', saved);
    const label = saved ? '✓ 소재에 담음' : '+ 소재에 담기';
    if (button.textContent !== label) button.textContent = label;
    button.setAttribute('aria-pressed', String(saved));
  };

  const toggle = (item, button) => {
    const items = read();
    const index = items.findIndex((saved) => saved.id === item.id);
    if (index >= 0) items.splice(index, 1);
    else items.push({...item, added: new Date().toISOString()});
    write(items);
    document.querySelectorAll(`.${BUTTON_CLASS}`).forEach((candidate) => {
      if (candidate.dataset.id === item.id) updateButton(candidate, item.id);
    });
  };

  const addButton = (host, item, placement = 'append') => {
    if (!host) return;
    const existing = host.querySelector(`:scope > .${BUTTON_CLASS}`);
    if (existing && existing.dataset.id === item.id) {
      updateButton(existing, item.id);
      return;
    }
    existing?.remove();
    const button = document.createElement('button');
    button.type = 'button';
    button.className = BUTTON_CLASS;
    button.dataset.id = item.id;
    button.setAttribute('aria-label', `${item.title} 소재 저장`);
    ['pointerdown', 'mousedown', 'touchstart'].forEach((eventName) => {
      button.addEventListener(eventName, (event) => event.stopPropagation());
    });
    button.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      toggle(item, button);
    });
    updateButton(button, item.id);
    host[placement](button);
  };

  function instagramAuthor(card, link) {
    const account = text(card, '.acc');
    const match = link.pathname.match(/^\/([\w.]+)\/(?:p|reel|tv)\//);
    if (!match || account.replace(/^@/, '').toLowerCase() === match[1].toLowerCase()) return account;
    return account + ' · 링크 계정 @' + match[1] + ' (출처 확인 필요)';
  }

  const scanInstagramGrid = () => {
    document.querySelectorAll('.card').forEach((card) => {
      const link = card.querySelector('a.ph[href*="instagram.com"]');
      if (!link) return;
      const url = link.href;
      addButton(card.querySelector('.act'), {
        id: url,
        title: text(card, '.txt'),
        source: 'Instagram',
        url,
        author: instagramAuthor(card, link)
      });
    });
  };

  const scanInstagramSwipe = () => {
    document.querySelectorAll('.card:not(.back)').forEach((card) => {
      const link = card.querySelector('a.open[href*="instagram.com"]');
      if (!link) return;
      const url = link.href;
      addButton(card.querySelector('.info'), {
        id: url,
        title: text(card, '.txt'),
        source: 'Instagram',
        url,
        author: instagramAuthor(card, link)
      });
    });
  };

  const scanTwitter = () => {
    document.querySelectorAll('a[href*="x.com/"]').forEach((link) => {
      if (!link.textContent.includes('원본 보기')) return;
      const card = link.closest('div.rounded-xl');
      if (!card) return;
      const paragraphs = [...card.querySelectorAll('p')];
      const label = paragraphs.find((p) => p.textContent.trim() === 'BISCIT 활용 포인트');
      const summary = label?.nextElementSibling?.textContent.trim();
      const author = [...card.querySelectorAll('span')]
        .map((span) => span.textContent.trim())
        .find((value) => value.startsWith('@')) || '';
      const url = link.href;
      addButton(link.parentElement, {
        id: url,
        title: summary || paragraphs.at(-1)?.textContent.trim() || '트위터 트렌드',
        source: 'Twitter',
        url,
        author
      }, 'prepend');
    });
  };

  const scan = () => {
    scanInstagramGrid();
    scanInstagramSwipe();
    scanTwitter();
  };

  const style = document.createElement('style');
  style.textContent = `
    .${BUTTON_CLASS} {
      appearance: none; border: 1px solid #315dca; border-radius: 8px;
      background: #fff; color: #2455c4; cursor: pointer; font: 700 12px/1.2 system-ui, sans-serif;
      margin: 7px 8px; padding: 8px 10px; white-space: nowrap;
    }
    .${BUTTON_CLASS}:hover { background: #edf3ff; }
    .${BUTTON_CLASS}.is-saved { background: #2455c4; color: #fff; }
    .info > .${BUTTON_CLASS} { align-self: flex-start; margin: 8px 0 0; }
    div.rounded-xl .${BUTTON_CLASS} { background: #18181b; border-color: #52525b; color: #d4d4d8; margin: 0 8px 0 0; }
    div.rounded-xl .${BUTTON_CLASS}:hover { border-color: #a1a1aa; }
    div.rounded-xl .${BUTTON_CLASS}.is-saved { background: #fafafa; border-color: #fafafa; color: #18181b; }
  `;
  document.head.append(style);

  const observer = new MutationObserver(() => {
    observer.disconnect();
    scan();
    observer.observe(document.body, {childList: true, subtree: true});
  });
  observer.observe(document.body, {childList: true, subtree: true});
  window.addEventListener('storage', scan);
  scan();
})();
