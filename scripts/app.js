/* 月影工坊 · 铝型材家具图录交互脚本 */
(() => {
  const catalog = window.ATELIER_CATALOG;
  if (!catalog || !Array.isArray(catalog.pieces) || catalog.pieces.length === 0) return;

  // Merge finished pieces and planned pieces into one unified selectable roster
  const allEntries = [
    ...catalog.pieces.map((piece, idx) => ({
      kind: 'built',
      pieceIndex: idx,
      number: piece.number,
      title: piece.title,
      shortTitle: piece.title,
      badge: piece.badge || `已完工 · ${piece.version}`,
      piece,
    })),
    ...(catalog.upcomingSlots || []).map((slot) => ({
      kind: 'planned',
      pieceIndex: -1,
      number: slot.number,
      title: slot.title,
      shortTitle: slot.title,
      badge: '规划中',
      slot,
    })),
  ];

  let activeEntryIndex = 0;
  let activeLightboxIndex = 0;

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const announcer = $('#live-announcer');
  function announce(msg) {
    if (!announcer) return;
    announcer.textContent = '';
    requestAnimationFrame(() => {
      announcer.textContent = msg;
    });
  }

  function showToast(msg) {
    const toast = $('#copy-toast');
    if (toast) {
      toast.textContent = msg;
      toast.classList.add('is-visible');
      clearTimeout(showToast._timer);
      showToast._timer = setTimeout(() => toast.classList.remove('is-visible'), 2200);
    }
    announce(msg);
  }

  async function copyText(text, label) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(`已复制 ${label || text}`);
    } catch {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      showToast(`已复制 ${label || text}`);
    }
  }

  function isExternalUrl(path) {
    return /^https?:\/\//i.test(String(path || ''));
  }

  function encodeAssetPath(path) {
    if (!path) return '';
    if (isExternalUrl(path)) return path;
    return path.split('/').map(seg => encodeURIComponent(seg)).join('/');
  }

  function escapeHtml(str) {
    return String(str ?? '')
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;');
  }

  function getActiveBuiltPiece() {
    const entry = allEntries[activeEntryIndex];
    return entry && entry.kind === 'built' ? entry.piece : catalog.pieces[0];
  }

  /* =========================================================
     1. UNIFIED PIECE SWITCHERS (Hero Top Bar, Sticky Bar, Roster)
     ========================================================= */
  function selectEntry(nextIdx, options = {}) {
    const len = allEntries.length;
    const targetIdx = ((nextIdx % len) + len) % len;
    const changed = targetIdx !== activeEntryIndex;
    activeEntryIndex = targetIdx;
    renderActiveEntry();
    if (changed && !options.silent) {
      const item = allEntries[activeEntryIndex];
      const suffix = item.kind === 'planned' ? '（规划中）' : '';
      showToast(`已切换至 ${item.number} ${item.title}${suffix}`);
    }
    if (options.scrollToTop) {
      $('#catalog-top')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function renderPieceSwitchers(options = {}) {
    const heroPills = $('#hero-piece-pills');
    const stickyPills = $('#sticky-piece-pills');
    const active = allEntries[activeEntryIndex];

    const pillsHtml = allEntries.map((entry, idx) => {
      const isSelected = idx === activeEntryIndex;
      const isPlanned = entry.kind === 'planned';
      return `
        <button
          type="button"
          class="piece-pill ${isSelected ? 'is-active' : ''} ${isPlanned ? 'is-planned' : 'is-built'}"
          data-select-entry="${idx}"
          aria-pressed="${isSelected}"
        >
          <span class="pill-dot" aria-hidden="true"></span>
          <span class="pill-num">${escapeHtml(entry.number)}</span>
          <span class="pill-title">${escapeHtml(entry.shortTitle)}</span>
        </button>
      `;
    }).join('');

    if (heroPills) heroPills.innerHTML = pillsHtml;
    if (stickyPills) stickyPills.innerHTML = pillsHtml;

    const stickyName = $('#sticky-piece-name');
    const stickyBadge = $('#sticky-piece-badge');
    if (stickyName) stickyName.textContent = `${active.number} ${active.title}`;
    if (stickyBadge) {
      stickyBadge.textContent = active.badge;
      stickyBadge.classList.toggle('is-planned', active.kind === 'planned');
    }

    // Keep active pill smoothly visible when user switches pieces (avoid initial load scroll churn)
    if (!options.isInitial) {
      const activeHeroBtn = heroPills?.querySelector('.piece-pill.is-active');
      activeHeroBtn?.scrollIntoView({ block: 'nearest', inline: 'nearest', container: 'nearest' });
    }
  }

  function renderHeroDimensions(piece) {
    const svg = $('#hero-dim-svg');
    const canvas = $('.center-stage');
    const rackWrap = $('#hero-rack-wrap');
    const rackImg = $('#hero-rack-img');
    if (!svg || !canvas || !rackWrap) return;

    if (!piece || !piece.dimAnchors) {
      svg.hidden = true;
      svg.innerHTML = '';
      return;
    }

    svg.hidden = false;
    const canvasRect = canvas.getBoundingClientRect();
    const wrapRect = rackWrap.getBoundingClientRect();
    if (canvasRect.width < 100 || canvasRect.height < 100 || wrapRect.width < 40 || getComputedStyle(svg).display === 'none') {
      return;
    }

    const natW = piece.heroPlateSize?.[0] || rackImg?.naturalWidth || 719;
    const natH = piece.heroPlateSize?.[1] || rackImg?.naturalHeight || 1065;
    const scale = Math.min(wrapRect.width / natW, wrapRect.height / natH);
    const drawW = natW * scale;
    const drawH = natH * scale;
    const drawX = (wrapRect.left - canvasRect.left) + (wrapRect.width - drawW) / 2;
    const drawY = (wrapRect.top - canvasRect.top) + (wrapRect.height - drawH);

    const a = piece.dimAnchors;
    const pt = (u, v) => ({ x: drawX + u * drawW, y: drawY + v * drawH });
    const fl = pt(a.fl[0], a.fl[1]);
    const fr = pt(a.fr[0], a.fr[1]);
    const rr = pt(a.rr[0], a.rr[1]);

    const cw = canvasRect.width;
    const ch = canvasRect.height;
    const gapY = Math.max(15, Math.min(24, ch * 0.034));
    const footClear = Math.max(6, ch * 0.011);
    const tickOver = 4;
    const labelDrop = Math.max(13, Math.min(18, ch * 0.026));

    const w1 = { x: fl.x, y: fl.y + gapY };
    const midCorner = { x: fr.x, y: fr.y + gapY };
    const d2 = { x: rr.x, y: rr.y + gapY };

    const wAngle = Math.atan2(midCorner.y - w1.y, midCorner.x - w1.x);
    const wDeg = (wAngle * 180) / Math.PI;
    const wMid = {
      x: (w1.x + midCorner.x) / 2 - Math.sin(wAngle) * labelDrop,
      y: (w1.y + midCorner.y) / 2 + Math.cos(wAngle) * labelDrop
    };

    const dAngle = Math.atan2(d2.y - midCorner.y, d2.x - midCorner.x);
    const dDeg = (dAngle * 180) / Math.PI;
    const dMid = {
      x: (midCorner.x + d2.x) / 2 - Math.sin(dAngle) * labelDrop,
      y: (midCorner.y + d2.y) / 2 + Math.cos(dAngle) * labelDrop
    };

    const gapX = Math.max(18, Math.min(30, cw * 0.025));
    const xH = Math.min(cw - 24, drawX + a.rightX * drawW + gapX);
    const yTop = drawY + a.topY * drawH;
    const yBot = rr.y;
    const topAnchorX = drawX + a.topX * drawW + 6;
    const botAnchorX = rr.x + 10;
    const hLabelX = Math.min(cw - 10, xH + Math.max(13, cw * 0.016));
    const hLabelY = (yTop + yBot) / 2;

    const f = (n) => n.toFixed(1);
    svg.setAttribute('viewBox', `0 0 ${f(cw)} ${f(ch)}`);
    svg.innerHTML = `
      <g class="dim-group">
        <!-- Vertical witness ticks from exact foot centers -->
        <line class="dim-witness" x1="${f(fl.x)}" y1="${f(fl.y + footClear)}" x2="${f(w1.x)}" y2="${f(w1.y + tickOver)}"/>
        <line class="dim-witness" x1="${f(fr.x)}" y1="${f(fr.y + footClear)}" x2="${f(midCorner.x)}" y2="${f(midCorner.y + tickOver)}"/>
        <line class="dim-witness" x1="${f(rr.x)}" y1="${f(rr.y + footClear)}" x2="${f(d2.x)}" y2="${f(d2.y + tickOver)}"/>

        <!-- Bottom width & depth lines strictly parallel to foot vectors -->
        <line class="dim-line" x1="${f(w1.x)}" y1="${f(w1.y)}" x2="${f(midCorner.x)}" y2="${f(midCorner.y)}"/>
        <line class="dim-line" x1="${f(midCorner.x)}" y1="${f(midCorner.y)}" x2="${f(d2.x)}" y2="${f(d2.y)}"/>
        <circle class="dim-node" cx="${f(w1.x)}" cy="${f(w1.y)}" r="1.6"/>
        <circle class="dim-node" cx="${f(midCorner.x)}" cy="${f(midCorner.y)}" r="1.8"/>
        <circle class="dim-node" cx="${f(d2.x)}" cy="${f(d2.y)}" r="1.6"/>

        <!-- Width & depth labels -->
        <text class="dim-text" x="${f(wMid.x)}" y="${f(wMid.y)}" transform="rotate(${f(wDeg)} ${f(wMid.x)} ${f(wMid.y)})">${escapeHtml(String(piece.envelopeMm.w))} mm</text>
        <text class="dim-text" x="${f(dMid.x)}" y="${f(dMid.y)}" transform="rotate(${f(dDeg)} ${f(dMid.x)} ${f(dMid.y)})">${escapeHtml(String(piece.envelopeMm.d))} mm</text>

        <!-- Right height elevation line & horizontal witness hairlines -->
        <line class="dim-witness-dashed" x1="${f(topAnchorX)}" y1="${f(yTop)}" x2="${f(xH - 6)}" y2="${f(yTop)}"/>
        <line class="dim-witness-dashed" x1="${f(botAnchorX)}" y1="${f(yBot)}" x2="${f(xH - 6)}" y2="${f(yBot)}"/>
        <line class="dim-line" x1="${f(xH)}" y1="${f(yTop)}" x2="${f(xH)}" y2="${f(yBot)}"/>
        <line class="dim-cap" x1="${f(xH - 5)}" y1="${f(yTop)}" x2="${f(xH + 5)}" y2="${f(yTop)}"/>
        <line class="dim-cap" x1="${f(xH - 5)}" y1="${f(yBot)}" x2="${f(xH + 5)}" y2="${f(yBot)}"/>
        <text class="dim-text" x="${f(hLabelX)}" y="${f(hLabelY)}" transform="rotate(90 ${f(hLabelX)} ${f(hLabelY)})">${escapeHtml(String(piece.envelopeMm.h))} mm</text>
      </g>
    `;
  }

  function renderHeroStage(entry, options = {}) {
    const stage = $('#catalog-top');
    const headline = $('#hero-headline');
    const specs = $('#hero-specs');
    const cta = $('#hero-cta');
    const ctaLabel = $('#hero-cta-label');
    const backBtn = $('#hero-back-built');
    const nav3d = $('#hero-nav-3d');
    const mobileNav3d = $('#mobile-nav-3d');
    const footer3d = $('#footer-link-3d');
    const footerBom = $('#footer-link-bom');
    const rackWrap = $('#hero-rack-wrap');
    const rackImg = $('#hero-rack-img');
    const rackSource = $('#hero-rack-source');
    const plannedStage = $('#hero-planned-stage');
    const scaleRuler = $('#hero-scale-ruler');
    const dimSvg = $('#hero-dim-svg');
    const statusDot = $('#hero-status-dot');
    const statusTitle = $('#hero-status-title');
    const statusDims = $('#hero-status-dims');
    const statusMeta = $('#hero-status-meta');
    const ticketsStack = $('#hero-tickets-stack');

    const isPlanned = entry.kind === 'planned';
    if (options.isInitial && !isPlanned && activeEntryIndex === 0) {
      renderHeroDimensions(entry.piece);
      return;
    }
    stage?.classList.toggle('is-planned-view', isPlanned);

    if (!isPlanned) {
      const piece = entry.piece;
      const tutHref = encodeAssetPath(piece.tutorialUrl);
      const stepFile = piece.productionFiles.find(f => f.format === 'STEP');
      const bomFile = piece.productionFiles.find(f => f.format === 'XLSX');

      if (headline) headline.textContent = `${piece.number} ${piece.title}`;
      if (specs) {
        specs.innerHTML = `${piece.envelopeMm.w}×${piece.envelopeMm.d}×${piece.envelopeMm.h} mm · ${escapeHtml(piece.summary.profileSystem)}<br>嘉立创 <strong class="spec-price">${escapeHtml(piece.summary.jlcfaTotal)}</strong> <span class="spec-ver">· ${escapeHtml(piece.version)}</span>`;
      }
      if (cta) {
        cta.hidden = false;
        cta.href = tutHref;
      }
      if (ctaLabel) ctaLabel.textContent = '打开 3D 安装教程';
      if (backBtn) backBtn.hidden = true;

      if (nav3d) nav3d.href = tutHref;
      if (mobileNav3d) mobileNav3d.href = tutHref;
      if (footer3d) footer3d.href = tutHref;
      if (footerBom && bomFile) footerBom.href = encodeAssetPath(bomFile.path);

      if (rackWrap) rackWrap.hidden = false;
      if (plannedStage) plannedStage.hidden = true;
      if (scaleRuler) scaleRuler.hidden = false;

      if (rackImg && piece.heroPlate) {
        const nextSrc = encodeAssetPath(piece.heroPlate);
        const nextWebp = piece.heroPlateWebp ? encodeAssetPath(piece.heroPlateWebp) : '';
        if (piece.heroPlateSize) {
          rackImg.width = piece.heroPlateSize[0];
          rackImg.height = piece.heroPlateSize[1];
        }
        if (rackSource) {
          const curWebp = rackSource.getAttribute('srcset') || '';
          if (curWebp !== nextWebp) {
            if (nextWebp) rackSource.setAttribute('srcset', nextWebp);
            else rackSource.removeAttribute('srcset');
          }
        }
        if (rackImg.getAttribute('src') !== nextSrc) {
          rackImg.src = nextSrc;
        }
        const nextAlt = `${piece.number} ${piece.title} ${piece.version} 整机装配模型`;
        if (rackImg.alt !== nextAlt) {
          rackImg.alt = nextAlt;
        }
      }
      renderHeroDimensions(piece);

      statusDot?.classList.remove('is-planned');
      if (statusTitle) statusTitle.textContent = `${piece.version} · ${piece.summary.oemParts} 件无碰撞`;
      if (statusDims) statusDims.textContent = `${piece.envelopeMm.w}×${piece.envelopeMm.d}×${piece.envelopeMm.h} mm`;
      if (statusMeta) statusMeta.textContent = `${piece.summary.profileSystem}型材`;

      // Right archival tickets for built piece + direct switch ticket to next entry
      const nextIdx = (activeEntryIndex + 1) % allEntries.length;
      const nextEntry = allEntries[nextIdx];
      const stepHref = encodeAssetPath(stepFile?.path || '');
      const stepAttrs = isExternalUrl(stepFile?.path)
        ? `href="${stepHref}" target="_blank" rel="noopener"`
        : `href="${stepHref}" download`;
      const dxfFiles = piece.productionFiles.filter(f => f.format === 'DXF');
      const stepShort = piece.summary.stepShort || (stepFile?.size ? stepFile.size.split(' ')[0] : 'STEP');
      const dxfMeta = piece.summary.dxfMeta || `${dxfFiles.length} 份 1:1 激光/CNC 图纸`;
      const nextIsBuilt = nextEntry.kind === 'built';
      if (ticketsStack) {
        ticketsStack.innerHTML = `
          <a class="ticket-card ticket-step" ${stepAttrs}>
            <span class="ticket-stub">
              <strong>STEP</strong>
              <span class="stub-dot" aria-hidden="true">·</span>
              <small>${escapeHtml(stepShort)}</small>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">整机 STEP ${escapeHtml(stepShort)}</span>
              <span class="ticket-meta">${escapeHtml(piece.summary.profileSystem)}装配体 · ${escapeHtml(piece.version)}</span>
            </span>
          </a>

          <a class="ticket-card ticket-dxf" href="#fabrication-section">
            <span class="ticket-stub">
              <strong>DXF</strong>
              <span class="stub-dot" aria-hidden="true">·</span>
              <small>${dxfFiles.length} 张</small>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">DXF 下料图 ×${dxfFiles.length}</span>
              <span class="ticket-meta">${escapeHtml(dxfMeta)}</span>
            </span>
          </a>

          <a class="ticket-card ticket-bom" href="${encodeAssetPath(bomFile?.path || '')}" download>
            <span class="ticket-stub">
              <strong>XLSX</strong>
              <span class="stub-dot" aria-hidden="true">·</span>
              <small>BOM</small>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">嘉立创 BOM.xlsx</span>
              <span class="ticket-meta">${piece.summary.oemParts} 件 · ${escapeHtml(piece.summary.jlcfaTotal)}</span>
            </span>
          </a>

          <button type="button" class="ticket-card ticket-slot02 ${nextIsBuilt ? 'is-return-built' : 'is-dashed-ticket'}" data-select-entry="${nextIdx}">
            <span class="ticket-stub ${nextIsBuilt ? '' : 'is-empty'}">
              <small lang="en">NEXT</small>
              <strong>${escapeHtml(nextEntry.number)}</strong>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">${escapeHtml(nextEntry.number)} ${escapeHtml(nextEntry.title)}</span>
              <span class="ticket-meta">${nextIsBuilt ? '已完工 · 点击切换查看' : '规划中 · 点击切换预览'}</span>
            </span>
          </button>
        `;
      }
    } else {
      const slot = entry.slot;
      if (headline) headline.textContent = `${slot.number} ${slot.title}`;
      if (specs) {
        specs.innerHTML = `${escapeHtml(slot.profile)} · <strong class="spec-price">规划中</strong><br>${escapeHtml(slot.note)}`;
      }
      if (cta) cta.hidden = true;
      if (backBtn) backBtn.hidden = false;

      if (rackWrap) rackWrap.hidden = true;
      if (plannedStage) plannedStage.hidden = false;
      if (scaleRuler) scaleRuler.hidden = true;
      if (dimSvg) dimSvg.hidden = true;

      const stageNum = $('#planned-stage-num');
      const stageProfile = $('#planned-stage-profile');
      if (stageNum) stageNum.textContent = slot.number;
      if (stageProfile) stageProfile.textContent = slot.profile;

      statusDot?.classList.add('is-planned');
      if (statusTitle) statusTitle.textContent = `${slot.number} 号 · 规划中`;
      if (statusDims) statusDims.textContent = slot.profile;
      if (statusMeta) statusMeta.textContent = '建模与图纸待整理';

      if (ticketsStack) {
        ticketsStack.innerHTML = `
          <div class="ticket-card ticket-step is-dashed-ticket is-disabled" aria-disabled="true">
            <span class="ticket-stub is-empty">
              <small>STEP</small>
              <strong>—</strong>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">整机 STEP 待导出</span>
              <span class="ticket-meta">${escapeHtml(slot.profile)}</span>
            </span>
          </div>

          <div class="ticket-card ticket-dxf is-dashed-ticket is-disabled" aria-disabled="true">
            <span class="ticket-stub is-empty">
              <small>DXF</small>
              <strong>—</strong>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">板材下料图待整理</span>
              <span class="ticket-meta">确定外廓尺寸后补齐</span>
            </span>
          </div>

          <div class="ticket-card ticket-bom is-dashed-ticket is-disabled" aria-disabled="true">
            <span class="ticket-stub is-empty">
              <small>BOM</small>
              <strong>—</strong>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">嘉立创 BOM 待核算</span>
              <span class="ticket-meta">完成配单后开放下载</span>
            </span>
          </div>

          <button type="button" class="ticket-card ticket-slot02 is-return-built" data-select-entry="0">
            <span class="ticket-stub">
              <strong>01</strong>
              <span class="stub-dot" aria-hidden="true">·</span>
              <small>已完工</small>
            </span>
            <span class="ticket-body">
              <span class="ticket-name">回到 01 咖啡角</span>
              <span class="ticket-meta">查看完整 3D 教程与 BOM</span>
            </span>
          </button>
        `;
      }
    }
  }

  function renderCatalogGrid() {
    const container = $('#pieces-roster');
    const metaEl = $('#catalog-meta-readout');
    if (!container) return;

    const builtCount = catalog.pieces.length;
    const plannedCount = (catalog.upcomingSlots || []).length;
    if (metaEl) {
      metaEl.textContent = `已完工 ${builtCount} 件 · 规划中 ${plannedCount} 件 · 点击任意卡片切换展示`;
    }

    container.innerHTML = allEntries.map((entry, idx) => {
      const isSelected = idx === activeEntryIndex;
      if (entry.kind === 'built') {
        const p = entry.piece;
        return `
          <article class="roster-card is-built ${isSelected ? 'is-selected' : ''}">
            <div class="roster-thumb-wrap">
              <img
                src="${encodeAssetPath(p.renders[0]?.src || p.heroPlate)}"
                alt="${escapeHtml(p.number + ' ' + p.title + ' 整机渲染')}"
                loading="lazy"
                width="480"
                height="360"
              >
              <span class="roster-stamp">${isSelected ? '正在查看' : escapeHtml(p.badge)}</span>
            </div>
            <div class="roster-content">
              <div class="roster-head">
                <span class="roster-num">${escapeHtml(p.number)}</span>
                <h3 class="roster-name">${escapeHtml(p.title)}</h3>
                <span class="roster-ver">${escapeHtml(p.version)}</span>
              </div>
              <p class="roster-desc">${escapeHtml(p.subtitle)}</p>
              <dl class="roster-metrics">
                <div><dt>外廓尺寸</dt><dd>${p.envelopeMm.w}×${p.envelopeMm.d}×${p.envelopeMm.h} mm</dd></div>
                <div><dt>零件数量</dt><dd>${p.summary.oemParts} 件 · 无碰撞</dd></div>
                <div><dt>嘉立创含税</dt><dd>${escapeHtml(p.summary.jlcfaTotal)}</dd></div>
              </dl>
              <div class="roster-actions">
                <a class="btn-brass-sm" href="${encodeAssetPath(p.tutorialUrl)}" target="_blank" rel="noopener">打开 3D 安装教程</a>
                <button type="button" class="btn-outline-sm" data-select-entry="${idx}" aria-pressed="${isSelected}">
                  ${isSelected ? '当前正在展示' : '切换到这件作品'}
                </button>
              </div>
            </div>
          </article>
        `;
      }

      const slot = entry.slot;
      return `
        <article class="roster-card is-slot ${isSelected ? 'is-selected' : ''}">
          <button
            type="button"
            class="slot-card-trigger"
            data-select-entry="${idx}"
            aria-pressed="${isSelected}"
          >
            <div class="slot-visual">
              <span class="slot-index">${escapeHtml(slot.number)} · ${isSelected ? '正在预览计划' : '规划中'}</span>
              <span class="slot-profile">${escapeHtml(slot.profile)}</span>
            </div>
            <div class="roster-content">
              <div class="roster-head">
                <span class="roster-num is-muted">${escapeHtml(slot.number)}</span>
                <h3 class="roster-name">${escapeHtml(slot.title)}</h3>
              </div>
              <p class="roster-desc">${escapeHtml(slot.note)}</p>
              <span class="slot-switch-cue">${isSelected ? '当前选中' : '点击切换预览'}</span>
            </div>
          </button>
        </article>
      `;
    }).join('');
  }

  /* =========================================================
     2. MATERIALS & 10-ANGLE RENDER GALLERY + NATIVE DIALOG LIGHTBOX
     ========================================================= */
  function renderMaterials(piece) {
    const list = $('#materials-list');
    if (!list) return;
    list.innerHTML = piece.materials.map(m => `
      <li class="material-item">
        <span class="material-swatch swatch-${escapeHtml(m.tone)}" aria-hidden="true"></span>
        <div class="material-copy">
          <strong>${escapeHtml(m.name)}</strong>
          <span>${escapeHtml(m.spec)}</span>
        </div>
      </li>
    `).join('');
  }

  function renderGallery(piece) {
    const grid = $('#render-gallery-grid');
    if (!grid) return;

    grid.innerHTML = piece.renders.map((r, i) => `
      <figure class="gallery-tile${r.tag.includes('下料') ? ' is-blueprint' : ''}">
        <button
          type="button"
          class="gallery-trigger"
          data-render-idx="${i}"
          aria-label="放大查看：${escapeHtml(r.title)}"
        >
          <img
            src="${encodeAssetPath(r.src)}"
            alt="${escapeHtml(r.title + ' — ' + r.caption)}"
            loading="lazy"
            width="640"
            height="480"
          >
          <span class="gallery-tag">${escapeHtml(r.tag)}</span>
        </button>
        <figcaption class="gallery-caption">
          <strong>${escapeHtml(r.title)}</strong>
          <span>${escapeHtml(r.caption)}</span>
        </figcaption>
      </figure>
    `).join('');

    $$('.gallery-trigger', grid).forEach(btn => {
      btn.addEventListener('click', () => openLightbox(Number(btn.dataset.renderIdx)));
    });
  }

  function openLightbox(idx) {
    const dialog = $('#render-lightbox');
    if (!dialog) return;
    const piece = getActiveBuiltPiece();
    activeLightboxIndex = ((idx % piece.renders.length) + piece.renders.length) % piece.renders.length;
    updateLightboxContent();
    if (!dialog.open) {
      dialog.showModal();
    }
  }

  function updateLightboxContent() {
    const piece = getActiveBuiltPiece();
    const item = piece.renders[activeLightboxIndex];
    if (!item) return;
    const img = $('#lightbox-img');
    const title = $('#lightbox-title');
    const caption = $('#lightbox-caption');
    const counter = $('#lightbox-counter');
    if (img) {
      img.src = encodeAssetPath(item.src);
      img.alt = `${item.title} — ${item.caption}`;
    }
    if (title) title.textContent = `${piece.number} ${piece.title} · ${item.title}`;
    if (caption) caption.textContent = item.caption;
    if (counter) counter.textContent = `${activeLightboxIndex + 1} / ${piece.renders.length}`;
  }

  function initLightboxDialog() {
    const dialog = $('#render-lightbox');
    if (!dialog) return;

    $('#lightbox-prev')?.addEventListener('click', () => {
      const len = getActiveBuiltPiece().renders.length;
      activeLightboxIndex = (activeLightboxIndex - 1 + len) % len;
      updateLightboxContent();
    });
    $('#lightbox-next')?.addEventListener('click', () => {
      const len = getActiveBuiltPiece().renders.length;
      activeLightboxIndex = (activeLightboxIndex + 1) % len;
      updateLightboxContent();
    });

    dialog.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        $('#lightbox-prev')?.click();
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        $('#lightbox-next')?.click();
      }
    });

    dialog.addEventListener('close', () => {
      dialog.returnValue = '';
    });

    if (!('closedBy' in HTMLDialogElement.prototype)) {
      const isOutside = (e) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      let pressedOutside = false;
      dialog.addEventListener('pointerdown', (e) => {
        pressedOutside = isOutside(e);
      });
      dialog.addEventListener('pointerup', (e) => {
        if (pressedOutside && isOutside(e)) dialog.close();
      });
    }
  }

  /* =========================================================
     3. PRODUCTION FILES, CUT/TAP TABLE, JLCFA BOM & ARCHIVE NOTES
     ========================================================= */
  function renderProductionFiles(piece) {
    const grid = $('#production-files-grid');
    if (!grid) return;
    grid.innerHTML = piece.productionFiles.map(f => {
      const href = encodeAssetPath(f.path);
      const attrs = f.action === 'download' && !isExternalUrl(f.path)
        ? `href="${href}" download`
        : `href="${href}" target="_blank" rel="noopener"`;
      const actionLabel = f.action === 'download' ? '下载' : '打开';
      return `
        <a class="ledger-ticket" ${attrs}>
          <span class="ledger-stub">
            <strong>${escapeHtml(f.format)}</strong>
            <small>${escapeHtml(f.code)}</small>
          </span>
          <span class="ledger-info">
            <span class="ledger-name">${escapeHtml(f.name)}</span>
            <span class="ledger-desc">${escapeHtml(f.desc)}</span>
            <span class="ledger-foot">
              <span class="ledger-size">${escapeHtml(f.size)}</span>
              <span class="ledger-action">${actionLabel}</span>
            </span>
          </span>
        </a>
      `;
    }).join('');
  }

  function renderCutTable(piece, filterText = '', groupFilter = 'all') {
    const tbody = $('#cut-table-body');
    const countEl = $('#cut-count-summary');
    if (!tbody) return;
    const q = filterText.trim().toLowerCase();
    const rows = piece.cutList.filter(r => {
      const okGroup = groupFilter === 'all' || r.group === groupFilter ||
        (groupFilter === 'machined' && (r.startOp !== '直切' || r.endOp !== '直切' || r.sideOp !== '无'));
      if (!okGroup) return false;
      if (!q) return true;
      return `${r.id} ${r.sku} ${r.purpose} ${r.lengthMm} ${r.startOp} ${r.endOp} ${r.sideOp}`.toLowerCase().includes(q);
    });

    const groupNames = { frame: '主框架/灯框', lower: '下层抽屉', middle: '中层抽屉' };

    if (countEl) {
      const totalMm = rows.reduce((acc, r) => acc + Number(r.lengthMm || 0), 0);
      countEl.textContent = `显示 ${rows.length} / ${piece.cutList.length} 根 · 合计 ${(totalMm / 1000).toFixed(3)} m`;
    }

    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-cell">没有匹配的型材，换个关键词或切回“全部型材”试试。</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => {
      const hasOp = r.startOp !== '直切' || r.endOp !== '直切' || r.sideOp !== '无';
      return `
        <tr class="${hasOp ? 'has-machining' : ''}">
          <th scope="row">${escapeHtml(r.id)}</th>
          <td><span class="group-pill">${escapeHtml(groupNames[r.group] || r.group)}</span></td>
          <td><button type="button" class="sku-copy-btn" data-copy-sku="${escapeHtml(r.sku)}" title="点击复制料号">${escapeHtml(r.sku)}</button></td>
          <td class="num-cell">${r.lengthMm} mm</td>
          <td>${escapeHtml(r.startOp)} / ${escapeHtml(r.endOp)}</td>
          <td>${escapeHtml(r.sideOp)}</td>
          <td>${escapeHtml(r.purpose)}</td>
        </tr>
      `;
    }).join('');
  }

  function renderBomTable(piece, filterText = '', catFilter = 'all') {
    const tbody = $('#bom-table-body');
    const countEl = $('#bom-count-summary');
    if (!tbody) return;
    const q = filterText.trim().toLowerCase();
    const rows = piece.bomList.filter(r => {
      const okCat = catFilter === 'all' || r.category === catFilter;
      if (!okCat) return false;
      if (!q) return true;
      return `${r.code} ${r.sku} ${r.name} ${r.category} ${r.leadTime}`.toLowerCase().includes(q);
    });

    if (countEl) {
      const sub = rows.reduce((acc, r) => acc + Number(r.subtotal || 0), 0);
      countEl.textContent = `显示 ${rows.length} / ${piece.bomList.length} 项 · 小计 ¥${sub.toFixed(2)}`;
    }

    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-cell">没有匹配的配件，可以试试搜 TPEA、DHJY 或 M5。</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <th scope="row">${escapeHtml(r.code)}</th>
        <td><button type="button" class="sku-copy-btn" data-copy-sku="${escapeHtml(r.sku)}">${escapeHtml(r.sku)}</button></td>
        <td>${escapeHtml(r.name)}</td>
        <td class="num-cell">${r.qty}</td>
        <td class="num-cell">¥${Number(r.unitPrice).toFixed(r.unitPrice < 1 ? 4 : 2)}</td>
        <td class="num-cell strong-num">¥${Number(r.subtotal).toFixed(2)}</td>
        <td>${escapeHtml(r.leadTime)}</td>
      </tr>
    `).join('');
  }

  function renderExternalAndArchived(piece) {
    const extList = $('#external-buys-list');
    if (extList) {
      extList.innerHTML = piece.externalBuys.map((e, idx) => `
        <li class="ext-card">
          <span class="ext-idx">0${idx + 1}</span>
          <div>
            <h4>${escapeHtml(e.item)}</h4>
            <p class="ext-spec">${escapeHtml(e.spec)}</p>
            <p class="ext-note">${escapeHtml(e.note)}</p>
          </div>
        </li>
      `).join('');
    }

    const archList = $('#archived-files-list');
    if (archList) {
      if (!piece.archivedFiles || piece.archivedFiles.length === 0) {
        archList.innerHTML = '';
      } else {
        archList.innerHTML = piece.archivedFiles.map(a => `
          <li class="archive-row">
            <span class="archive-stamp">已停用</span>
            <div class="archive-info">
              <a href="${encodeAssetPath(a.path)}" target="_blank" rel="noopener">${escapeHtml(a.name)}</a>
              <p>${escapeHtml(a.reason)}</p>
            </div>
          </li>
        `).join('');
      }
    }
  }

  /* =========================================================
     4. ACCESSIBLE TABS
     ========================================================= */
  function initTabs() {
    const tablist = $('#ledger-tablist');
    if (!tablist) return;
    const tabs = $$('[role="tab"]', tablist);
    const panels = tabs.map(t => document.querySelector(`[aria-labelledby="${t.id}"]`));

    function syncPanelFocusability(panel, isSelected) {
      if (!panel) return;
      if (!isSelected) {
        panel.removeAttribute('tabindex');
        return;
      }
      const hasFocusable = Boolean(
        panel.querySelector('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])')
      );
      if (hasFocusable) {
        panel.removeAttribute('tabindex');
      } else {
        panel.tabIndex = 0;
      }
    }

    function selectTab(targetTab, shouldFocus = false) {
      tabs.forEach((tab, idx) => {
        const isSelected = tab === targetTab;
        tab.setAttribute('aria-selected', String(isSelected));
        tab.toggleAttribute('focusgroupstart', isSelected);
        tab.tabIndex = isSelected ? 0 : -1;
        const panel = panels[idx];
        if (panel) {
          if (isSelected) {
            panel.removeAttribute('hidden');
          } else {
            panel.hidden = 'until-found';
          }
          syncPanelFocusability(panel, isSelected);
        }
      });
      targetTab.scrollIntoView({ block: 'nearest', inline: 'nearest', container: 'nearest' });
      if (shouldFocus) targetTab.focus();
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener('click', () => selectTab(tab, false));
      tab.addEventListener('keydown', (e) => {
        let next = null;
        if (e.key === 'ArrowRight') next = tabs[(idx + 1) % tabs.length];
        else if (e.key === 'ArrowLeft') next = tabs[(idx - 1 + tabs.length) % tabs.length];
        else if (e.key === 'Home') next = tabs[0];
        else if (e.key === 'End') next = tabs[tabs.length - 1];
        if (next) {
          e.preventDefault();
          selectTab(next, true);
        }
      });
    });

    panels.forEach((panel, idx) => {
      if (!panel) return;
      panel.addEventListener('beforematch', () => {
        selectTab(tabs[idx], false);
      });
    });

    if (!CSS.supports('animation-timeline', 'scroll()') && tabs.length > 1) {
      const first = tabs[0];
      const last = tabs[tabs.length - 1];
      const obs = new IntersectionObserver((entries) => {
        for (const { target, intersectionRatio } of entries) {
          tablist.classList.toggle(target === first ? 'more-start' : 'more-end', intersectionRatio < 1);
        }
      }, { root: tablist, threshold: 1, rootMargin: '1px' });
      obs.observe(first);
      obs.observe(last);
    }
  }

  /* =========================================================
     5. INTERACTIONS & DELEGATED EVENTS
     ========================================================= */
  function initInteractions() {
    const cutSearch = $('#cut-search-input');
    const cutGroup = $('#cut-group-filter');
    const bomSearch = $('#bom-search-input');
    const bomCat = $('#bom-cat-filter');

    const updateCut = () => renderCutTable(getActiveBuiltPiece(), cutSearch?.value || '', cutGroup?.value || 'all');
    const updateBom = () => renderBomTable(getActiveBuiltPiece(), bomSearch?.value || '', bomCat?.value || 'all');

    cutSearch?.addEventListener('input', updateCut);
    cutGroup?.addEventListener('change', updateCut);
    bomSearch?.addEventListener('input', updateBom);
    bomCat?.addEventListener('change', updateBom);

    // Unified click delegation: piece switchers + SKU copy buttons
    document.addEventListener('click', (e) => {
      const selectBtn = e.target.closest('[data-select-entry]');
      if (selectBtn) {
        const nextIdx = Number(selectBtn.dataset.selectEntry);
        if (!Number.isNaN(nextIdx)) {
          selectEntry(nextIdx);
        }
        return;
      }

      const skuBtn = e.target.closest('[data-copy-sku]');
      if (skuBtn) {
        copyText(skuBtn.dataset.copySku, `料号 ${skuBtn.dataset.copySku}`);
      }
    });

    $('#hero-prev-piece')?.addEventListener('click', () => selectEntry(activeEntryIndex - 1));
    $('#hero-next-piece')?.addEventListener('click', () => selectEntry(activeEntryIndex + 1));
    $('#hero-back-built')?.addEventListener('click', () => selectEntry(0));
    $('#planned-return-btn')?.addEventListener('click', () => selectEntry(0, { scrollToTop: false }));

    $('#copy-jlcfa-paste')?.addEventListener('click', () => {
      const piece = getActiveBuiltPiece();
      const lines = piece.bomList.map(r => `${r.sku}\t${r.qty}`).join('\n');
      copyText(lines, `${piece.bomList.length} 项嘉立创 BOM 粘贴文本`);
    });

    const mobileMenu = $('#mobile-nav-menu');
    if (mobileMenu) {
      $$('a', mobileMenu).forEach(link => {
        link.addEventListener('click', () => {
          if (mobileMenu.matches && mobileMenu.matches(':popover-open')) {
            mobileMenu.hidePopover();
          }
        });
      });
    }

    $$('a[href="#bom-section"]').forEach(link => {
      link.addEventListener('click', () => {
        if (allEntries[activeEntryIndex]?.kind === 'planned') {
          selectEntry(0, { silent: true });
        }
        $('#tab-bom')?.click();
      });
    });

    $$('a[href="#gallery-section"], a[href="#fabrication-section"]').forEach(link => {
      link.addEventListener('click', () => {
        if (allEntries[activeEntryIndex]?.kind === 'planned') {
          selectEntry(0, { silent: true });
        }
      });
    });

    $('#jump-archived-tab')?.addEventListener('click', () => {
      const archTab = $('#tab-archived');
      if (archTab) {
        archTab.click();
        archTab.focus();
      }
    });

    if (
      !CSS.supports('(animation-timeline: view()) and (animation-range: entry)') &&
      window.matchMedia('(prefers-reduced-motion: no-preference)').matches
    ) {
      const sections = $$('.reveal-section');
      const obs = new IntersectionObserver((entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-inview');
            obs.unobserve(entry.target);
          }
        }
      }, { threshold: 0.08 });
      sections.forEach(sec => {
        sec.classList.add('needs-reveal');
        obs.observe(sec);
      });
    }
  }

  function renderActiveEntry(options = {}) {
    const entry = allEntries[activeEntryIndex];
    renderPieceSwitchers(options);
    renderHeroStage(entry, options);
    renderCatalogGrid();

    const gallerySection = $('#gallery-section');
    const fabricationSection = $('#fabrication-section');
    const plannedNotice = $('#planned-detail-notice');

    if (entry.kind === 'planned') {
      if (gallerySection) gallerySection.hidden = true;
      if (fabricationSection) fabricationSection.hidden = true;
      if (plannedNotice) {
        plannedNotice.hidden = false;
        const titleEl = $('#planned-notice-title');
        const descEl = $('#planned-notice-desc');
        const specEl = $('#planned-notice-spec');
        if (titleEl) titleEl.textContent = `${entry.slot.number} ${entry.slot.title}还在规划中`;
        if (descEl) descEl.textContent = `${entry.slot.note} 等模型、渲染图和嘉立创 BOM 整理完成后，会直接更新在这里。`;
        if (specEl) specEl.textContent = `计划型材：${entry.slot.profile}`;
      }
      return;
    }

    const piece = entry.piece;
    if (gallerySection) gallerySection.hidden = false;
    if (fabricationSection) fabricationSection.hidden = false;
    if (plannedNotice) plannedNotice.hidden = true;

    const setTxt = (id, val) => { const el = $(id); if (el) el.textContent = val; };
    const setHtml = (id, val) => { const el = $(id); if (el) el.innerHTML = val; };
    const archCount = (piece.archivedFiles || []).length;
    setTxt('#count-files', String(piece.productionFiles.length));
    setTxt('#count-cut', String(piece.cutList.length));
    setTxt('#count-bom', String(piece.bomList.length));
    setTxt('#count-ext', String(piece.externalBuys.length));
    setTxt('#count-arch', String(archCount));
    setTxt('#gallery-meta-readout', `${piece.renders.length} 张整机与节点渲染图 · 点击放大查看`);
    setTxt('#ledger-meta-readout', `${piece.summary.profileBars} 根型材 · ${piece.summary.machiningOps} 处加工 · ${piece.bomList.length} 项 BOM · ${piece.summary.jlcfaDate} ${piece.summary.jlcfaTotal}`);
    setTxt('#cut-table-caption', `${piece.number} ${piece.title} ${piece.cutList.length} 根铝型材切料长度与端面攻牙沉孔明细`);
    setTxt('#bom-table-caption', `${piece.number} ${piece.title} 嘉立创 FA ${piece.bomList.length} 项标准件批量导入清单与含税参考价`);

    // Dynamic piece-specific caution, budget labels, external alert, archive notice, and table filters
    if (piece.cautionHtml) setHtml('#caution-text', piece.cautionHtml);
    const jumpArchBtn = $('#jump-archived-tab');
    if (jumpArchBtn) {
      jumpArchBtn.hidden = archCount === 0;
      jumpArchBtn.textContent = `查看 ${archCount} 份旧版文件`;
    }
    setHtml('#panel-files-lead', `以下 ${piece.productionFiles.length} 份文件均对应现行 <strong>${escapeHtml(piece.version)}</strong> 版本，可直接用于嘉立创 FA 下单、板材与亚克力切割，或打开 3D 安装教程按步骤拼装。`);
    setTxt('#budget-lbl-extrusion', `铝型材（${piece.summary.profileBars} 根 + ${piece.summary.machiningOps} 处加工）`);
    setTxt('#budget-lbl-hardware', `标准件与紧固件（${piece.bomList.length} 项）`);
    setTxt('#budget-lbl-acrylic', piece.summary.acrylicLabel || '亚克力板件');
    setTxt('#budget-lbl-total', `${piece.summary.jlcfaDate} 嘉立创参考`);
    setTxt('#budget-extrusion', piece.summary.extrusionCost);
    setTxt('#budget-hardware', piece.summary.hardwareCost);
    setTxt('#budget-acrylic', piece.summary.acrylicCost);
    const totalEl = $('#budget-total');
    if (totalEl) {
      totalEl.innerHTML = `${escapeHtml(piece.summary.jlcfaTotal)} <small>${escapeHtml(piece.summary.jlcfaTotalAlt || '')}</small>`;
    }
    if (piece.externalAlertHtml) setHtml('#external-alert-text', piece.externalAlertHtml);
    if (archCount === 0) {
      setTxt('#archive-banner-stamp', '无旧稿');
      setTxt('#archive-banner-title', `当前 ${piece.version} 为首个正式版，暂无停用旧稿`);
      setTxt('#archive-banner-desc', '本作品所有图纸、DXF 与 BOM 均为现行有效版本，可直接按清单采购拼装。');
    } else {
      setTxt('#archive-banner-stamp', '已停用');
      setTxt('#archive-banner-title', `以下 ${archCount} 份是早期历史旧稿`);
      setTxt('#archive-banner-desc', '仅作设计演进留底，尺寸与结构件与现行版本不兼容，下单时请跳过。');
    }

    // Refresh cut-list & BOM dropdown options for the active piece
    const cutSearch = $('#cut-search-input');
    const cutGroup = $('#cut-group-filter');
    const bomSearch = $('#bom-search-input');
    const bomCat = $('#bom-cat-filter');
    if (cutSearch) cutSearch.value = '';
    if (bomSearch) bomSearch.value = '';
    if (cutGroup) {
      const groupNames = { frame: '主框架 / 承重梁', lower: '下层抽屉（2020）', middle: '中层抽屉（2020）' };
      const uniqueGroups = Array.from(new Set(piece.cutList.map(r => r.group)));
      cutGroup.innerHTML = [
        `<option value="all">全部 ${piece.cutList.length} 根型材</option>`,
        `<option value="machined">只看需要攻牙或沉孔</option>`,
        ...uniqueGroups.map(g => `<option value="${escapeHtml(g)}">${escapeHtml(groupNames[g] || g)}</option>`),
      ].join('');
    }
    if (bomCat) {
      const uniqueCats = Array.from(new Set(piece.bomList.map(r => r.category)));
      bomCat.innerHTML = [
        `<option value="all">全部 ${piece.bomList.length} 项 BOM</option>`,
        ...uniqueCats.map(c => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`),
      ].join('');
    }

    renderMaterials(piece);
    renderGallery(piece);
    renderProductionFiles(piece);
    renderCutTable(piece);
    renderBomTable(piece);
    renderExternalAndArchived(piece);
  }

  document.addEventListener('DOMContentLoaded', () => {
    renderActiveEntry({ isInitial: true });
    initTabs();
    initLightboxDialog();
    initInteractions();

    const heroCanvas = $('.center-stage');
    if (heroCanvas && 'ResizeObserver' in window) {
      const ro = new ResizeObserver(() => {
        const cur = allEntries[activeEntryIndex];
        if (cur && cur.kind === 'built') {
          renderHeroDimensions(cur.piece);
        }
      });
      ro.observe(heroCanvas);
    }
  });
})();
