
const DEFAULT=new Set([0,2,4]),corse=new Set([]); // Lun/Mer/Ven palestra; corsa non più fissa, "quando capita"
function loadSettings(){try{const s=localStorage.getItem('dieta_p');if(s)return new Set(JSON.parse(s));}catch(e){}return new Set(DEFAULT);}
function saveSettings(){try{localStorage.setItem('dieta_p',JSON.stringify([...palestraSet]));}catch(e){}}
let palestraSet=loadSettings(),tempSet=new Set(palestraSet);
function getType(set,i){return set.has(i)?'palestra':'riposo';}
function getIcon(set,i){return set.has(i)?'🏋️':corse.has(i)?'🏃':'🔵';}
function getBadge(i){return palestraSet.has(i)?'🏋️ Allenamento':corse.has(i)?'🏃 Riposo + Corsa':'🔵 Riposo';}
function updateMain(){
  document.querySelectorAll('.day-nav-btn').forEach((b,i)=>{const a=b.classList.contains('active');b.className='day-nav-btn '+getType(palestraSet,i)+(a?' active':'');});
  for(let i=0;i<7;i++){const b=document.getElementById('badge-'+i);if(b){b.className='badge '+getType(palestraSet,i);b.textContent=getBadge(i);}}
}
function updateSettingsPanel(){
  document.querySelectorAll('.settings-day-btn').forEach((b,i)=>{b.className='settings-day-btn '+getType(tempSet,i);document.getElementById('si'+i).textContent=getIcon(tempSet,i);});
  const nAllen = document.getElementById('sNAllen');
  const nRiposo = document.getElementById('sNRiposo');
  if(nAllen) nAllen.textContent=tempSet.size;
  if(nRiposo) nRiposo.textContent=7-tempSet.size;
}
function showDay(idx,btn){document.querySelectorAll('.day-panel').forEach(p=>p.classList.remove('active'));document.querySelectorAll('.day-nav-btn').forEach(b=>b.classList.remove('active'));document.getElementById('panel-'+idx).classList.add('active');btn.classList.add('active');}
function toggleGiornoSettings(idx){if(tempSet.has(idx))tempSet.delete(idx);else tempSet.add(idx);updateSettingsPanel();updateMain();markUnsaved();}
function applyPreset(p){if(p==='standard')tempSet=new Set([0,2,4]);updateSettingsPanel();updateMain();}
let hasUnsaved = false;
let pendingNavAction = null;

function markUnsaved() { hasUnsaved = true; }
function clearUnsaved() { hasUnsaved = false; }

function salvaImpostazioni(){
  palestraSet = new Set(tempSet);
  saveSettings();
  updateMain();
  const toggleEl = document.getElementById('toggleAutoDay');
  if(toggleEl) saveAutoDay(toggleEl.checked);
  clearUnsaved();
  const b = document.querySelector('#subpage-piano .apply-btn');
  if(b){b.textContent='✅ Salvato!'; setTimeout(()=>b.textContent='✅ Salva', 1500);}
}

function loadImpostazioniIntoUI(){
  // Ricarica dati da localStorage nella UI
  tempSet = new Set(palestraSet);
  updateSettingsPanel();
  updateMain();
  const toggleEl = document.getElementById('toggleAutoDay');
  if(toggleEl) toggleEl.checked = loadAutoDay();
  clearUnsaved();
}

function checkUnsavedAndGoBack(){
  if(hasUnsaved){
    pendingNavAction = () => hideSubpage();
    openModal();
  } else {
    hideSubpage();
  }
}

function checkUnsavedAndNav(name, btn){
  if(hasUnsaved){
    pendingNavAction = () => { hideSubpage(); showPage(name, btn); };
    openModal();
  } else {
    hideSubpage();
    showPage(name, btn);
  }
}

function openModal(){ document.getElementById('unsavedModal').classList.add('open'); }
function closeModal(){ document.getElementById('unsavedModal').classList.remove('open'); pendingNavAction = null; }
function confirmLeave(){
  document.getElementById('unsavedModal').classList.remove('open');
  loadImpostazioniIntoUI(); // ripristina UI ai valori salvati
  if(pendingNavAction){ pendingNavAction(); pendingNavAction = null; }
}
function resetSettings(){if(!confirm('Ripristinare le impostazioni predefinite?'))return;try{localStorage.removeItem('dieta_p');}catch(e){}palestraSet=new Set(DEFAULT);tempSet=new Set(DEFAULT);updateMain();updateSettingsPanel();}
function toggleDettagli(btn){const p=btn.nextElementSibling;p.classList.toggle('open');btn.querySelector('.det-arrow').textContent=p.classList.contains('open')?'▲':'▼';btn.querySelector('.det-label').textContent=p.classList.contains('open')?'Nascondi dettagli':'Dettagli alimenti';}
function toggleAlt(btn){const p=btn.nextElementSibling;p.classList.toggle('open');btn.querySelector('span:last-child').textContent=p.classList.contains('open')?'▲':'▼';}

function selectAlt(item) {
  const panel = item.parentElement;
  const card = panel.closest('.pasto-card');
  const wasSelected = item.classList.contains('selected');
  panel.querySelectorAll('.alt-item').forEach(i => i.classList.remove('selected'));
  if (wasSelected) { ripristinaAlt(card.querySelector('.ripristina-btn')); return; }
  item.classList.add('selected');
  const data = JSON.parse(item.dataset.alt);
  const alimentiEl = card.querySelector('.pasto-alimenti');
  const macroRow = card.querySelector('.pasto-macro-row');
  const detPanel = card.querySelector('.dettagli-panel');
  const prepBadge = card.querySelector('.prep-badge');
  if (!alimentiEl.dataset.original) alimentiEl.dataset.original = alimentiEl.innerHTML;
  if (!macroRow.dataset.original) macroRow.dataset.original = macroRow.innerHTML;
  if (detPanel && !detPanel.dataset.original) detPanel.dataset.original = detPanel.innerHTML;
  if (prepBadge && !prepBadge.dataset.origClass) {
    prepBadge.dataset.origClass = prepBadge.className;
    prepBadge.dataset.origText = prepBadge.textContent;
  }
  // Aggiorna prep-badge
  if (prepBadge) {
    prepBadge.className = 'prep-badge ' + data.prep_cls;
    prepBadge.textContent = '⏱ ' + data.prep_t;
  }
  // Aggiorna alimenti
  alimentiEl.innerHTML = data.ingredienti.map(i => `${i.n} <small>${i.d}</small>`).join(' · ');
  // Aggiorna macro pill
  macroRow.innerHTML = `<div class="pasto-macro-pill">K <span>${data.k}</span></div><div class="pasto-macro-pill">P <span>${data.p}</span></div><div class="pasto-macro-pill">C <span>${data.c}</span></div><div class="pasto-macro-pill">G <span>${data.g}</span></div><div class="pasto-macro-pill">F <span>${data.f}</span></div>`;
  // Aggiorna dettagli
  if (detPanel) {
    const hasEst = data.ingredienti.some(i => !i.r);
    detPanel.innerHTML = data.ingredienti.map(i => `
      <div class="det-item">
        <div class="det-nome-row"><span class="det-nome"><span class="${i.r?'real-data':'est-data'}">${i.r?'✓':'~'}</span> ${i.n}</span><span class="det-dose">${i.d}</span></div>
        <div class="det-valori">
          <span class="det-val"><span class="lbl">K</span><span class="num">${i.k}</span></span>
          <span class="det-val"><span class="lbl">P</span><span class="num">${i.p}</span></span>
          <span class="det-val"><span class="lbl">C</span><span class="num">${i.c}</span></span>
          <span class="det-val"><span class="lbl">G</span><span class="num">${i.g}</span></span>
          <span class="det-val"><span class="lbl">F</span><span class="num">${i.f}</span></span>
        </div>
      </div>`).join('') +
      `<div class="det-item total"><div class="det-nome-row"><span class="det-nome"><strong>Totale</strong></span></div><div class="det-valori"><span class="det-val"><span class="lbl">K</span><span class="num">${data.k}</span></span><span class="det-val"><span class="lbl">P</span><span class="num">${data.p}</span></span><span class="det-val"><span class="lbl">C</span><span class="num">${data.c}</span></span><span class="det-val"><span class="lbl">G</span><span class="num">${data.g}</span></span><span class="det-val"><span class="lbl">F</span><span class="num">${data.f}</span></span></div></div>` +
      (hasEst ? '<div class="det-note">~ Valori da fonti standard di riferimento</div>' : '');
  }
  card.querySelector('.ripristina-btn').classList.add('visible');
}

function ripristinaAlt(btn) {
  const card = btn.closest('.pasto-card');
  const alimentiEl = card.querySelector('.pasto-alimenti');
  const macroRow = card.querySelector('.pasto-macro-row');
  const detPanel = card.querySelector('.dettagli-panel');
  const prepBadge = card.querySelector('.prep-badge');
  if (prepBadge && prepBadge.dataset.origClass) {
    prepBadge.className = prepBadge.dataset.origClass;
    prepBadge.textContent = prepBadge.dataset.origText;
  }
  if (alimentiEl.dataset.original) alimentiEl.innerHTML = alimentiEl.dataset.original;
  if (macroRow.dataset.original) macroRow.innerHTML = macroRow.dataset.original;
  if (detPanel && detPanel.dataset.original) detPanel.innerHTML = detPanel.dataset.original;
  card.querySelectorAll('.alt-item').forEach(i => i.classList.remove('selected'));
  btn.classList.remove('visible');
}

function showPage(name, btn) {
  const anySubpageOpen = document.querySelector('.subpage.active');
  if(anySubpageOpen && hasUnsaved){
    checkUnsavedAndNav(name, btn);
    return;
  }
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(b => b.classList.remove('active'));
  document.getElementById('page-' + name).classList.add('active');
  btn.classList.add('active');
  hideSubpage();
  if(name === 'prodotti') prodottiInit();
}
function showSubpage(id) {
  document.getElementById('utente-main').style.display = 'none';
  document.querySelectorAll('.subpage').forEach(p => p.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  if(id === 'subpage-piano') loadImpostazioniIntoUI();
}
function hideSubpage() {
  document.querySelectorAll('.subpage').forEach(p => p.classList.remove('active'));
  const main = document.getElementById('utente-main');
  if (main) main.style.display = 'block';
}
// ── PRODOTTI NAV ──────────────────────────────────────────────────────────────
function showSecTab(tab, btn) {
  document.querySelectorAll('.sec-tab').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.sec-content').forEach(c => c.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('seccontent-' + tab).classList.add('active');
  if (tab === 'articoli') artInit();
}

function hideProdDetail() {
  document.getElementById('prod-detail').classList.remove('active');
  document.getElementById('prodotti-main').style.display = 'block';
}

// ── ARTICOLI ──────────────────────────────────────────────────────────────────
const _artFiltSel = {tipo:[], fonte:[], brand:[]};
let _artRaggrupp = 'categoria';
let _artFlat = null;

function getArtFlat() {
  if (!_artFlat) {
    _artFlat = ARTICOLI.map(a => ({
      ...a,
      _categoria: PRODOTTI_MAP[a.prodotto_ref]?.categoria || 'altro',
      _brand: a.brand || '—',
    }));
  }
  return _artFlat;
}

function artInit() {
  const fo = document.getElementById('fo-art-brand');
  if (fo && fo.children.length === 0) {
    const brands = [...new Set(getArtFlat().map(a => a._brand).filter(b => b !== '—'))].sort();
    fo.innerHTML = brands.map(b =>
      `<label><input type="checkbox" value="${b}" onchange="artUpdateCount('brand')"> ${b}</label>`
    ).join('');
  }
  aggiornaVistaArticoli();
}

function artUpdateCount(id) {
  const checks = [...document.querySelectorAll('#fo-art-' + id + ' input:checked')];
  const badge = document.getElementById('fc-art-' + id);
  const btn   = document.getElementById('fb-art-' + id);
  if (badge) { badge.textContent = checks.length; badge.classList.toggle('visible', checks.length > 0); }
  if (btn)   btn.classList.toggle('active', checks.length > 0);
  _artFiltSel[id] = checks.map(cb => cb.value);
  aggiornaVistaArticoli();
}

function artDeselectAll(id) {
  document.querySelectorAll('#fo-art-' + id + ' input[type=checkbox]').forEach(cb => cb.checked = false);
  _artFiltSel[id] = [];
  const badge = document.getElementById('fc-art-' + id);
  const btn   = document.getElementById('fb-art-' + id);
  if (badge) { badge.textContent='0'; badge.classList.remove('visible'); }
  if (btn)   btn.classList.remove('active');
  aggiornaVistaArticoli();
}

function artFilterOpts(id, q) {
  document.querySelectorAll('#fo-art-' + id + ' label').forEach(l => {
    l.style.display = l.textContent.toLowerCase().includes(q.toLowerCase()) ? '' : 'none';
  });
}

function resetArtFiltri() {
  ['tipo','fonte','brand'].forEach(id => artDeselectAll(id));
}

function _applicaArtFiltri(articoli) {
  if (_artFiltSel.tipo.length   > 0) articoli = articoli.filter(a => _artFiltSel.tipo.includes(a.tipo));
  if (_artFiltSel.fonte.length  > 0) articoli = articoli.filter(a => _artFiltSel.fonte.includes(a.fonte_dati));
  if (_artFiltSel.brand.length  > 0) articoli = articoli.filter(a => _artFiltSel.brand.includes(a._brand));
  return articoli;
}

function showBadgeTooltip(event, text) {
  event.stopPropagation();
  document.querySelectorAll('.badge-tooltip').forEach(t => t.remove());
  const tt = document.createElement('div');
  tt.className = 'badge-tooltip';
  tt.textContent = text;
  const rect = event.target.getBoundingClientRect();
  tt.style.top  = (rect.bottom + 6) + 'px';
  tt.style.left = rect.left + 'px';
  document.body.appendChild(tt);
  setTimeout(() => tt.remove(), 2000);
}
document.addEventListener('click', () => document.querySelectorAll('.badge-tooltip').forEach(t => t.remove()));

function renderArtChip(a) {
  const tipoInfo  = TIPO_ART_INFO[a.tipo] || {icon:'?', label:a.tipo};
  const fonteInfo = FONTE_INFO[a.fonte_dati] || {simbolo:'?', label:a.fonte_dati};
  const isDisc    = a.stato === 'discontinued';
  return `<div class="art-chip-wrap" onclick="showArtDetail('${a.id}')">
    <div class="art-chip${isDisc?' discontinued':''}">
      <div class="art-chip-top">
        <span class="art-tipo-badge ${a.tipo}" onclick="showBadgeTooltip(event,'${tipoInfo.label}')">${tipoInfo.icon}</span>
        <span class="art-fonte-badge ${a.fonte_dati}" onclick="showBadgeTooltip(event,'${fonteInfo.label} — ${fonteInfo.simbolo}')">${fonteInfo.simbolo}</span>
        ${isDisc ? '<span class="art-stato-badge" onclick="showBadgeTooltip(event,&#39;Discontinued&#39;)">🚫</span>' : ''}

      </div>
      <div class="art-chip-nome">${a.nome}</div>
      ${a.brand ? `<div class="art-chip-brand">${a.brand}</div>` : ''}
    </div>
  </div>`;
}

function renderArticoli(articoli) {
  if (!articoli || articoli.length === 0) return '<div class="no-results">Nessun articolo trovato</div>';
  if (_artRaggrupp === 'nessuno') {
    return `<div class="art-gruppo"><div style="display:flex;flex-wrap:wrap;gap:8px">${articoli.map(renderArtChip).join('')}</div></div>`;
  }
  const key = _artRaggrupp === 'tipo' ? 'tipo' : _artRaggrupp === 'brand' ? '_brand' : '_categoria';
  const gruppi = {};
  articoli.forEach(a => { if (!gruppi[a[key]]) gruppi[a[key]]=[]; gruppi[a[key]].push(a); });
  return Object.keys(gruppi).map(k => {
    let icon='📦', label=k;
    if (_artRaggrupp==='tipo') { icon=TIPO_ART_INFO[k]?.icon||'📦'; label=TIPO_ART_INFO[k]?.label||k; }
    if (_artRaggrupp==='categoria') { icon=CAT_INFO[k]?.icon||'📦'; label=CAT_INFO[k]?.label||k; }
    return `<div class="art-gruppo">
      <div class="art-gruppo-header"><span class="art-gruppo-icon">${icon}</span><span class="art-gruppo-title">${label}</span></div>
      <div style="display:flex;flex-wrap:wrap;gap:8px">${gruppi[k].map(renderArtChip).join('')}</div>
    </div>`;
  }).join('');
}

function aggiornaVistaArticoli() {
  const articoli = _applicaArtFiltri(getArtFlat());
  const countEl = document.getElementById('art-count');
  if (countEl) countEl.textContent = articoli.length + ' articol' + (articoli.length===1?'o':'i');
  const hasF = _artFiltSel.tipo.length>0||_artFiltSel.fonte.length>0||_artFiltSel.brand.length>0;
  const rb = document.getElementById('reset-art-btn');
  if (rb) rb.style.display = hasF?'inline':'none';
  const grid = document.getElementById('art-grid');
  if (grid) grid.innerHTML = renderArticoli(articoli);
}

function artFiltra(q) {
  const bar = document.getElementById('artSearchBar');
  if (bar) bar.classList.toggle('has-text', q.length>0);
  const grid = document.getElementById('art-grid');
  const results = document.getElementById('art-search-results');
  if (!q.trim()) { artClear(); return; }
  if (grid) grid.style.display='none';
  if (results) results.classList.add('active');
  const trovati = _applicaArtFiltri(getArtFlat()).filter(a => a.nome.toLowerCase().includes(q.toLowerCase()));
  if (results) results.innerHTML = renderArticoli(trovati);
}

function artClear() {
  const el = document.getElementById('artSearch');
  if (el) el.value='';
  const bar = document.getElementById('artSearchBar');
  if (bar) bar.classList.remove('has-text');
  const results = document.getElementById('art-search-results');
  if (results) results.classList.remove('active');
  const grid = document.getElementById('art-grid');
  if (grid) { grid.style.display='block'; aggiornaVistaArticoli(); }
}

function selectArtRaggrupp(val) {
  _artRaggrupp = val;
  const labels = {categoria:'Categoria', tipo:'Tipo', brand:'Brand', nessuno:'Nessuno'};
  const el = document.getElementById('art-raggrupp-label');
  if (el) el.textContent = labels[val];
  document.querySelectorAll('#fo-art-raggrupp label').forEach(l => {
    l.classList.toggle('rag-selected', l.dataset.val===val);
  });
  closeAllDropdowns();
  const q = document.getElementById('artSearch')?.value||'';
  if (q.trim()) artFiltra(q); else aggiornaVistaArticoli();
}

function showArtDetail(id) {
  const a = getArtFlat().find(x => x.id === id);
  if (!a) return;
  document.getElementById('prodotti-main').style.display='none';
  document.getElementById('art-detail').classList.add('active');
  document.getElementById('art-detail-nome').textContent = a.nome;
  const tipoInfo  = TIPO_ART_INFO[a.tipo]||{icon:'?',label:a.tipo};
  const fonteInfo = FONTE_INFO[a.fonte_dati]||{simbolo:'?',label:a.fonte_dati};
  const v = a.valori_per_100g || {};
  const ingHtml = a.ingredienti ? `
    <div class="utente-section" style="margin:0 0 12px">
      <div class="utente-section-title">Ingredienti</div>
      <div style="padding:10px 16px">
        ${a.ingredienti.map(ing => {
          const nome = ing.articolo_ref
            ? (ARTICOLI.find(x=>x.id===ing.articolo_ref)?.nome || ing.articolo_ref)
            : (PRODOTTI_MAP[ing.prodotto_ref]?.nome || ing.prodotto_ref);
          const badge = ing.articolo_ref
            ? '<span style="font-size:.68em;background:#ebf8ff;color:#2b6cb0;border-radius:8px;padding:1px 6px;font-weight:600">ART</span>'
            : '<span style="font-size:.68em;background:#f0fff4;color:#276749;border-radius:8px;padding:1px 6px;font-weight:600">PRD</span>';
          return `<div style="display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid #f7fafc;font-size:.82em">
            <span>${badge} ${nome}</span>
            <span style="color:#718096;font-weight:600">${ing.quantita_g}g</span>
          </div>`;
        }).join('')}
      </div>
    </div>` : '';
  const ricettaHtml = a.ricetta ? `
    <div class="utente-section" style="margin:0 0 12px">
      <div class="utente-section-title">Ricetta (${a.ricetta.porzioni} porzioni)</div>
      <div style="padding:10px 16px">
        ${a.ricetta.passi.map((p,i) => `<div style="display:flex;gap:10px;padding:7px 0;border-bottom:1px solid #f7fafc;font-size:.82em">
          <span style="color:#3182ce;font-weight:700;min-width:20px">${i+1}.</span>
          <span>${p}</span>
        </div>`).join('')}
      </div>
    </div>` : '';
  document.getElementById('art-detail-content').innerHTML = `
    <div style="padding:0 16px">
      <div style="display:flex;gap:6px;margin-bottom:16px;flex-wrap:wrap">
        <span style="background:#f7fafc;border:1.5px solid #e2e8f0;border-radius:20px;padding:4px 12px;font-size:.82em">${tipoInfo.icon} ${tipoInfo.label}</span>
        <span class="art-fonte-badge ${a.fonte_dati}" style="border-radius:20px;padding:4px 12px;border:1.5px solid #e2e8f0">${fonteInfo.simbolo} ${fonteInfo.label}</span>
        ${a.brand ? `<span style="background:#f7fafc;border:1.5px solid #e2e8f0;border-radius:20px;padding:4px 12px;font-size:.82em">🏭 ${a.brand}</span>` : ''}
        ${a.stato==='discontinued' ? '<span class="art-stato-badge" style="border-radius:20px;padding:4px 12px">🚫 Discontinued</span>' : ''}
      </div>
      <div class="utente-section" style="margin:0 0 12px">
        <div class="utente-section-title">Valori per 100g</div>
        <div style="padding:10px 16px">
          ${[['⚡ Kcal','kcal'],['💪 Proteine','proteine'],['🌾 Carboidrati','carboidrati'],['🥑 Grassi','grassi'],['🥬 Fibre','fibre']].map(([label,key]) =>
            `<div style="display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid #f7fafc;font-size:.82em">
              <span style="color:#718096">${label}</span>
              <span style="font-weight:700">${v[key] ?? '—'}${key==='kcal'?' kcal':'g'}</span>
            </div>`
          ).join('')}
        </div>
      </div>
      ${ingHtml}
      ${ricettaHtml}
    </div>`;
}

function hideArtDetail() {
  document.getElementById('art-detail').classList.remove('active');
  document.getElementById('prodotti-main').style.display='block';
}

// ── PRODOTTI FILTRI ────────────────────────────────────────────────────────────
const _filtSel = {categoria:[], macro:[], stagione:[]}; let _raggrupp = 'categoria';
let _prodFlat = null;

function buildProdFlat() {
  const map = {};
  ['primavera','estate','autunno','inverno'].forEach(stagione => {
    STAGIONALE[stagione].prodotti.forEach(p => {
      const key = p.id;
      if (!map[key]) map[key] = {id:p.id, nome:p.nome, categoria:p.categoria, macro:p.macro, stagioni:[stagione], mesi:p.mesi};
      else if (!map[key].stagioni.includes(stagione)) map[key].stagioni.push(stagione);
    });
  });
  return Object.values(map);
}

function getProdFlat() {
  if (!_prodFlat) _prodFlat = buildProdFlat();
  return _prodFlat;
}

function toggleDropdown(id) {
  const panel = document.getElementById('fp-' + id);
  if (!panel) return;
  const isOpen = panel.classList.contains('open');
  closeAllDropdowns();
  if (!isOpen) panel.classList.add('open');
}
function closeAllDropdowns() {
  document.querySelectorAll('.filt-panel').forEach(p => p.classList.remove('open'));
}
function filterOpts(id, q) {
  document.querySelectorAll('#fo-' + id + ' label').forEach(l => {
    l.style.display = l.textContent.toLowerCase().includes(q.toLowerCase()) ? '' : 'none';
  });
}
function updateCount(id) {
  const checks = [...document.querySelectorAll('#fo-' + id + ' input:checked')];
  const badge = document.getElementById('fc-' + id);
  const btn = document.getElementById('fb-' + id);
  if (badge) { badge.textContent = checks.length; badge.classList.toggle('visible', checks.length > 0); }
  if (btn) btn.classList.toggle('active', checks.length > 0);
  // Auto-apply
  _filtSel[id] = checks.map(cb => cb.value);
  aggiornaVistaProdotti();
}
function deselectAll(id) {
  document.querySelectorAll('#fo-' + id + ' input[type=checkbox]').forEach(cb => cb.checked = false);
  _filtSel[id] = [];
  const badge = document.getElementById('fc-' + id);
  const btn = document.getElementById('fb-' + id);
  if (badge) { badge.textContent = '0'; badge.classList.remove('visible'); }
  if (btn) btn.classList.remove('active');
  aggiornaVistaProdotti();
}
function applyFilt(id) {
  _filtSel[id] = [...document.querySelectorAll('#fo-' + id + ' input:checked')].map(cb => cb.value);
  closeAllDropdowns();
  aggiornaVistaProdotti();
}
function resetFiltri() {
  ['categoria','macro','stagione'].forEach(id => {
    document.querySelectorAll('#fo-' + id + ' input[type=checkbox]').forEach(cb => cb.checked = false);
    _filtSel[id] = [];
    const badge = document.getElementById('fc-' + id);
    const btn = document.getElementById('fb-' + id);
    if (badge) { badge.textContent = '0'; badge.classList.remove('visible'); }
    if (btn) btn.classList.remove('active');
  });
  const toggle = document.getElementById('filtroNow');
  if (toggle) toggle.checked = false;
  aggiornaVistaProdotti();
}
function selectRaggrupp(val) {
  _raggrupp = val;
  const labels = {categoria:'Categoria', macro:'Macro', nessuno:'Nessuno'};
  const el = document.getElementById('raggrupp-label');
  if (el) el.textContent = labels[val];
  document.querySelectorAll('#fo-raggrupp label').forEach(l => {
    l.classList.toggle('rag-selected', l.dataset.val === val);
  });
  closeAllDropdowns();
  const q = document.getElementById('stagSearch')?.value || '';
  if (q.trim()) {
    prodFiltra(q);
  } else {
    aggiornaVistaProdotti();
  }
}
document.addEventListener('click', e => { if (!e.target.closest('.filt-wrap')) closeAllDropdowns(); });

function _leggenda() {
  return `<div class="stag-leggenda">
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#63b3ed"></span>Tutto l'anno</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#38a169"></span>In stagione</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#d69e2e"></span>Inizio stagione</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#dd6b20"></span>Fine stagione</div>
    <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#cbd5e0"></span>Fuori stagione</div>
  </div>`;
}

function renderProdotti(prodotti) {
  if (!prodotti || prodotti.length === 0) return '<div class="no-results">Nessun prodotto trovato</div>';
  if (_raggrupp === 'nessuno') {
    return `<div class="stag-categoria"><div class="stag-products">${prodotti.map(p => renderChip(p)).join('')}</div></div>` + _leggenda();
  }
  const groupKey = _raggrupp === 'macro' ? 'macro' : 'categoria';
  const infoObj  = _raggrupp === 'macro' ? MACRO_INFO : CAT_INFO;
  const gruppi = {};
  prodotti.forEach(p => {
    const k = p[groupKey];
    if (!gruppi[k]) gruppi[k] = [];
    gruppi[k].push(p);
  });
  const chiavi = Object.keys(gruppi);
  return chiavi.map(k => {
    const info = infoObj[k] || {icon: '📦', label: k};
    return `<div class="stag-categoria">
      <div class="stag-cat-header"><span class="stag-cat-icon">${info.icon}</span><span class="stag-cat-title">${info.label}</span></div>
      <div class="stag-products">${gruppi[k].map(p => renderChip(p)).join('')}</div>
    </div>`;
  }).join('') + _leggenda();
}

function _applicaFiltri(prodotti) {
  const now = new Date().getMonth() + 1;
  const soloOra = document.getElementById('filtroNow')?.checked;
  if (_filtSel.stagione.length > 0) prodotti = prodotti.filter(p => p.stagioni.some(s => _filtSel.stagione.includes(s)));
  if (_filtSel.categoria.length > 0) prodotti = prodotti.filter(p => _filtSel.categoria.includes(p.categoria));
  if (_filtSel.macro.length > 0) prodotti = prodotti.filter(p => _filtSel.macro.includes(p.macro));
  if (soloOra) prodotti = prodotti.filter(p => {
    const nums = p.mesi.map(s => typeof s === 'string' ? MESI_NUM[s] : s);
    return nums.includes(now);
  });
  return prodotti;
}

function aggiornaVistaProdotti() {
  const prodotti = _applicaFiltri(getProdFlat());
  const countEl = document.getElementById('prod-count');
  if (countEl) countEl.textContent = prodotti.length + ' prodott' + (prodotti.length === 1 ? 'o' : 'i');
  const hasFilters = _filtSel.categoria.length > 0 || _filtSel.macro.length > 0 || _filtSel.stagione.length > 0 || document.getElementById('filtroNow')?.checked;
  const resetBtn = document.getElementById('reset-filtri-btn');
  if (resetBtn) resetBtn.style.display = hasFilters ? 'inline' : 'none';
  const grid = document.getElementById('prod-grid');
  if (grid) grid.innerHTML = renderProdotti(prodotti);
}

function prodFiltra(q) {
  const bar = document.getElementById('stagSearchBar');
  if (bar) bar.classList.toggle('has-text', q.length > 0);
  const grid = document.getElementById('prod-grid');
  const results = document.getElementById('prod-search-results');
  if (!q.trim()) { prodClear(); return; }
  if (grid) grid.style.display = 'none';
  if (results) results.classList.add('active');
  const qLow = q.toLowerCase();
  const trovati = _applicaFiltri(getProdFlat()).filter(p => p.nome.toLowerCase().includes(qLow));
  if (results) results.innerHTML = renderProdotti(trovati);
}

function prodClear() {
  const el = document.getElementById('stagSearch');
  if (el) el.value = '';
  const bar = document.getElementById('stagSearchBar');
  if (bar) bar.classList.remove('has-text');
  const results = document.getElementById('prod-search-results');
  if (results) results.classList.remove('active');
  const grid = document.getElementById('prod-grid');
  if (grid) { grid.style.display = 'block'; aggiornaVistaProdotti(); }
}

function showProdDetail(pJson) {
  const p = typeof pJson === 'string' ? JSON.parse(pJson) : pJson;
  document.getElementById('prodotti-main').style.display = 'none';
  document.getElementById('prod-detail').classList.add('active');
  document.getElementById('prod-detail-nome').textContent = p.nome;
  const cat = CAT_INFO[p.categoria];
  const cls = chipClass(p.mesi);
  const clsLabel = {'in-stagione':'In stagione','inizio-stagione':'Inizio stagione','fine-stagione':'Fine stagione','fuori-stagione':'Fuori stagione','tutto-anno':'Tutto l\'anno'}[cls];
  const stagLabel = p.stagioni.map(s => STAGIONALE[s].label).join(' · ');

  const prd = PRODOTTI_MAP[p.id] || {};
  const nutr = PRODOTTI_NUTRIENTI[p.id];
  const generico = nutr ? nutr.valori_per_100g : null;
  const genFonte = nutr ? nutr.fonte_dati : null;
  const collegati = prd.articoli_collegati || [];

  // lista unica: valore generico + ogni articolo collegato, sola lettura.
  // quello davvero usato nel Piano (default_articolo_ref, o il generico se non impostato) è evidenziato.
  const opzioni = [];
  if (generico) {
    const fInfo = FONTE_INFO[genFonte] || {simbolo:'~', label:'Standard'};
    opzioni.push({
      isDefault: !prd.default_articolo_ref,
      clickable: false,
      html: `
        <div class="opt-top">
          <span class="fonte-pill standard">${fInfo.simbolo} ${fInfo.label}</span>
          <span class="opt-nome">${p.nome} (valore generico)</span>
          ${!prd.default_articolo_ref ? '<span class="opt-default-tag">★ Default nel Piano</span>' : ''}
        </div>
        <div class="opt-vals"><b>${fmtK(generico.kcal)}</b> kcal · <b>${fmtG(generico.proteine)}g</b> P · <b>${fmtG(generico.carboidrati)}g</b> C · <b>${fmtG(generico.grassi)}g</b> G · <b>${fmtG(generico.fibre)}g</b> F</div>`
    });
  }
  collegati.forEach(aid => {
    const a = ARTICOLI_MAP[aid];
    if (!a) return;
    const isDef = aid === prd.default_articolo_ref;
    const fInfo = FONTE_INFO[a.fonte_dati] || {simbolo:'?', label:a.fonte_dati};
    opzioni.push({
      isDefault: isDef,
      clickable: true,
      aid,
      html: `
        <div class="opt-top">
          <span class="fonte-pill etichetta">${fInfo.simbolo} ${fInfo.label}</span>
          <span class="opt-nome">${a.nome}</span>
          ${a.brand ? `<span class="opt-brand">${a.brand}</span>` : ''}
          ${isDef ? '<span class="opt-default-tag">★ Default nel Piano</span>' : ''}
        </div>
        <div class="opt-vals"><b>${fmtK(a.valori_per_100g.kcal)}</b> kcal · <b>${fmtG(a.valori_per_100g.proteine)}g</b> P · <b>${fmtG(a.valori_per_100g.carboidrati)}g</b> C · <b>${fmtG(a.valori_per_100g.grassi)}g</b> G · <b>${fmtG(a.valori_per_100g.fibre)}g</b> F</div>`
    });
  });

  const nutriHtml = opzioni.length ? `
    <div class="optlist">
      ${opzioni.map(o => `<div class="opt-card${o.isDefault?' is-default':''}${o.clickable?' clickable':''}"${o.clickable?` onclick="showArtDetail('${o.aid}')"`:''}>${o.html}</div>`).join('')}
    </div>
    ${collegati.length === 0 ? '<div class="empty-hint">Nessun articolo collegato ancora<br><span class="add-hint">＋ collega una marca</span></div>' : ''}
  ` : `<div style="padding:14px 16px;font-size:.8em;color:#a0aec0;font-style:italic">Nessun valore nutrizionale disponibile</div>`;

  document.getElementById('prod-detail-content').innerHTML = `
    <div style="padding:0 16px">
      <div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap">
        <span style="background:#f7fafc;border:1.5px solid #e2e8f0;border-radius:20px;padding:4px 12px;font-size:.82em">${cat.icon} ${cat.label}</span>
        <span class="stag-chip ${cls}" style="border-radius:20px;padding:4px 12px;font-size:.82em">${clsLabel}</span>
        <span style="background:#f7fafc;border:1.5px solid #e2e8f0;border-radius:20px;padding:4px 12px;font-size:.82em">${MACRO_INFO[p.macro]?.icon} ${MACRO_INFO[p.macro]?.label}</span>
      </div>
      <div class="utente-section" style="margin:0 0 12px">
        <div class="utente-section-title">Stagionalità</div>
        <div style="padding:12px 16px;display:flex;flex-direction:column;gap:10px">
          <div>${renderChip(p)}</div>
          <div style="font-size:.78em;color:#718096">${stagLabel}</div>
        </div>
      </div>
      <div class="utente-section" style="margin:0">
        <div class="utente-section-title">Valori nutrizionali (per 100g)</div>
        ${nutriHtml}
      </div>
    </div>`;
}

function prodottiInit() {
  aggiornaVistaProdotti();
  document.getElementById('ptab-prodotti').click();
}
function saveAutoDay(val) {
  try { localStorage.setItem('dieta_autoday', val ? '1' : '0'); } catch(e) {}
}
function loadAutoDay() {
  try {
    const v = localStorage.getItem('dieta_autoday');
    if (v === null) return false; // default: OFF
    return v === '1';
  } catch(e) { return false; }
}
// ── STAGIONALITÀ ─────────────────────────────────────────────────────────────


function getStagioneCorrente() {
  const m = new Date().getMonth() + 1;
  if (m >= 3 && m <= 5) return 'primavera';
  if (m >= 6 && m <= 8) return 'estate';
  if (m >= 9 && m <= 11) return 'autunno';
  return 'inverno';
}

function chipClass(mesi) {
  if (!mesi || mesi.length === 12) return 'tutto-anno';
  const m = new Date().getMonth() + 1;
  const nums = mesi.map(s => typeof s === 'string' ? MESI_NUM[s] : s);
  if (!nums.includes(m)) return 'fuori-stagione';
  const idx = nums.indexOf(m);
  if (idx === 0) return 'inizio-stagione';
  if (idx === nums.length - 1) return 'fine-stagione';
  return 'in-stagione';
}

function mesiStr(mesi) {
  if (!mesi || mesi.length === 0 || mesi.length === 12) return '';
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  if (typeof mesi[0] === 'string') {
    const primo = cap(mesi[0]), ultimo = cap(mesi[mesi.length-1]);
    return primo === ultimo ? primo : `${primo} · ${ultimo}`;
  }
  const primo = MESI_NOMI[mesi[0]-1], ultimo = MESI_NOMI[mesi[mesi.length-1]-1];
  return primo === ultimo ? primo : `${primo} · ${ultimo}`;
}

function renderChip(p) {
  const cls = chipClass(p.mesi);
  return `<div class="stag-chip-wrap" onclick='showProdDetail(${JSON.stringify({id:p.id,nome:p.nome,categoria:p.categoria,stagioni:p.stagioni,mesi:p.mesi,macro:p.macro})})'>
    <span class="stag-chip ${cls}">
      <span class="stag-chip-nome">${p.nome}</span>
      <span class="stag-chip-mesi">${mesiStr(p.mesi)}</span>
    </span>
  </div>`;
}

function stagBuildSeasons() {
  ['primavera','estate','autunno','inverno'].forEach(stagione => {
    const el = document.getElementById('stag-' + stagione);
    if (!el) return;
    const tab = document.getElementById('stab-' + stagione);
    if (tab) tab.textContent = STAGIONALE[stagione].label;
    const bycat = {};
    STAGIONALE[stagione].prodotti.forEach(p => {
      if (!bycat[p.categoria]) bycat[p.categoria] = [];
      bycat[p.categoria].push(p);
    });
    el.innerHTML = CAT_ORDER.filter(cat => bycat[cat]).map(cat => {
      const info = CAT_INFO[cat];
      return `<div class="stag-categoria">
        <div class="stag-cat-header"><span class="stag-cat-icon">${info.icon}</span><span class="stag-cat-title">${info.label}</span></div>
        <div class="stag-products">${bycat[cat].map(p => renderChip(p)).join('')}</div>
      </div>`;
    }).join('') + `<div class="stag-leggenda">
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#63b3ed"></span>Tutto l'anno</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#38a169"></span>In stagione</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#d69e2e"></span>Inizio stagione</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#dd6b20"></span>Fine stagione</div>
      <div class="stag-leg-item"><span class="stag-leg-dot" style="background:#cbd5e0"></span>Fuori stagione</div>
    </div>`;
  });
}

function stagShowSeason(stagione, btn) {
  document.querySelectorAll('.stag-season').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.stag-tab').forEach(b => b.classList.remove('active'));
  document.getElementById('stag-' + stagione).classList.add('active');
  btn.classList.add('active');
  document.getElementById('stag-seasons').style.display = 'block';
  document.getElementById('stag-search-results').classList.remove('active');
}

function stagFiltra(q) {
  const bar = document.getElementById('stagSearchBar');
  bar.classList.toggle('has-text', q.length > 0);
  if (!q.trim()) { stagClear(); return; }
  document.getElementById('stag-seasons').style.display = 'none';
  const resultsEl = document.getElementById('stag-search-results');
  resultsEl.classList.add('active');
  const qLow = q.toLowerCase();
  let html = '', found = 0;
  ['primavera','estate','autunno','inverno'].forEach(stagione => {
    let stagHtml = '';
    ['frutta','verdura','pesce'].forEach(cat => {
      const matches = STAGIONALE[stagione][cat].filter(p => p.nome.toLowerCase().includes(qLow));
      if (matches.length) {
        const info = CAT_INFO[cat];
        stagHtml += `<div style="margin-bottom:8px">
          <div style="font-size:.72em;color:#a0aec0;margin-bottom:6px">${info.icon} ${info.label}</div>
          <div class="stag-products">${matches.map(p => renderChip(p)).join('')}</div>
        </div>`;
        found += matches.length;
      }
    });
    if (stagHtml) {
      html += `<div class="search-group">
        <div class="search-group-title">${STAGIONALE[stagione].label}</div>
        ${stagHtml}
      </div>`;
    }
  });
  resultsEl.innerHTML = found ? html : '<div class="no-results">Nessun prodotto trovato</div>';
}

function stagClear() {
  document.getElementById('stagSearch').value = '';
  document.getElementById('stagSearchBar').classList.remove('has-text');
  document.getElementById('stag-search-results').classList.remove('active');
  document.getElementById('stag-seasons').style.display = 'block';
}

function stagInit() {
  stagBuildSeasons();
  const stagione = getStagioneCorrente();
  const tab = document.getElementById('stab-' + stagione);
  if (tab) stagShowSeason(stagione, tab);
}
// ── PIANO (render dinamico da JSON: piani.json + pasti.json + articoli/prodotti) ──
const ARTICOLI_MAP = Object.fromEntries(ARTICOLI.map(a => [a.id, a]));
const GIORNO_LABEL = {lunedi:'Lunedì', martedi:'Martedì', mercoledi:'Mercoledì', giovedi:'Giovedì', venerdi:'Venerdì', sabato:'Sabato', domenica:'Domenica'};

// ── scambio articolo per singola occorrenza (giorno+momento+prodotto), salvato lato client ──
function overrideKey(giorno, momento, prodottoRef) { return `${giorno}|${momento}|${prodottoRef}`; }
function getOverrides() {
  try { return JSON.parse(localStorage.getItem('dieta_swap_override') || '{}'); } catch(e) { return {}; }
}
function getOverride(giorno, momento, prodottoRef) {
  if (!giorno || !momento) return undefined;
  return getOverrides()[overrideKey(giorno, momento, prodottoRef)];
}
function setOverride(giorno, momento, prodottoRef, value) {
  const map = getOverrides();
  const key = overrideKey(giorno, momento, prodottoRef);
  if (value === null || value === undefined) delete map[key]; else map[key] = value;
  try { localStorage.setItem('dieta_swap_override', JSON.stringify(map)); } catch(e) {}
}

function nutrienteComponente(c, giorno, momento) {
  let nome, fonte, v100;
  const prd = PRODOTTI_MAP[c.prodotto_ref] || {};
  const ov = getOverride(giorno, momento, c.prodotto_ref);
  // 0) scambio impostato dall'utente per questo giorno/pasto ('generico' o un ART####)
  // 1) altrimenti override esplicito sul componente del pasto (deroga scritta nei dati)
  // 2) altrimenti il default dichiarato sul prodotto (default_articolo_ref)
  // 3) altrimenti i valori generici del prodotto (valori_per_100g)
  let artRef;
  if (ov === 'generico') artRef = null;
  else if (ov) artRef = ov;
  else artRef = c.articolo_ref || prd.default_articolo_ref || null;
  const art = artRef ? ARTICOLI_MAP[artRef] : null;
  if (art) {
    nome = art.nome; fonte = art.fonte_dati; v100 = art.valori_per_100g;
  } else {
    const nutr = PRODOTTI_NUTRIENTI[c.prodotto_ref];
    nome = prd.nome || c.prodotto_ref;
    fonte = nutr ? nutr.fonte_dati : null;
    v100 = nutr ? nutr.valori_per_100g : null;
  }
  const q = c.quantita_g, f = q / 100;
  const vals = v100
    ? { kcal: v100.kcal * f, proteine: v100.proteine * f, carboidrati: v100.carboidrati * f, grassi: v100.grassi * f, fibre: v100.fibre * f }
    : { kcal: 0, proteine: 0, carboidrati: 0, grassi: 0, fibre: 0 };
  return { nome, quantita_g: q, fonte, vals, mancante: !v100 };
}

function sommaValori(lista) {
  const tot = { kcal: 0, proteine: 0, carboidrati: 0, grassi: 0, fibre: 0 };
  lista.forEach(v => { for (const k in tot) tot[k] += (v[k] || 0); });
  return tot;
}

function difficoltaClass(min) {
  const r = DIFFICOLTA_RULES.find(d => min >= d.min && (d.max === null || min <= d.max));
  return r ? r.nome : 'giallo';
}

function fmtK(n) { return Math.round(n); }
function fmtG(n) { return (Math.round(n * 10) / 10).toFixed(1); }

function coloreTarget(val, target) {
  if (!target) return '#2d3748';
  const delta = Math.abs(val - target) / target;
  return delta <= 0.10 ? '#38a169' : '#d69e2e';
}

function calcTotalePasto(pasto, giorno, momento) {
  const righe = pasto.componenti.map(c => nutrienteComponente(c, giorno, momento));
  return sommaValori(righe.map(r => r.vals));
}

function renderAlimentiChips(pasto, giorno, momento) {
  return pasto.componenti.map(c => {
    const r = nutrienteComponente(c, giorno, momento);
    const cls = r.fonte === 'etichetta' ? 'real-data' : (r.fonte === 'calcolato' ? 'calc-data' : 'est-data');
    const info = FONTE_INFO[r.fonte] || { simbolo: '~', label: 'Standard' };
    return `<button class="alimento-chip" onclick="showSwapDetail('${c.prodotto_ref}','${giorno}','${momento}')" title="${info.label}: ${r.nome}">
      <span class="${cls}">${info.simbolo}</span> ${r.nome} <small>${r.quantita_g}g</small>
    </button>`;
  }).join('');
}

function renderMealCard(momento, entry, giorno) {
  const mInfo = MOMENTI_INFO[momento] || { icon: '🍽️', label: momento };
  if (entry.pasto_ref === null) {
    return {
      tot: { kcal: 0, proteine: 0, carboidrati: 0, grassi: 0, fibre: 0 },
      html: `<div class="pasto-card">
    <div class="pasto-header">
      <span class="pasto-icon">${mInfo.icon}</span>
      <div class="pasto-info"><div class="pasto-title">${mInfo.label} libero</div></div>
      <span class="prep-badge verde">⏱ 0 min</span>
    </div>
    <div class="pasto-macro-row">
      <div class="pasto-macro-pill">K <span>—</span></div>
      <div class="pasto-macro-pill">P <span>—</span></div>
      <div class="pasto-macro-pill">C <span>—</span></div>
      <div class="pasto-macro-pill">G <span>—</span></div>
      <div class="pasto-macro-pill">F <span>—</span></div>
    </div>
    ${entry.note ? `<div class="note-box">🍴 ${entry.note}</div>` : ''}
    <div class="pasto-alimenti"></div>
  </div>`
    };
  }
  const pasto = PASTI[entry.pasto_ref];
  if (!pasto) return { tot: { kcal: 0, proteine: 0, carboidrati: 0, grassi: 0, fibre: 0 }, html: '' };
  const diffCls = difficoltaClass(pasto.tempo_prep_min);
  let tot, alimentiHtml = '';
  if (pasto.componenti.length) {
    tot = calcTotalePasto(pasto, giorno, momento);
    alimentiHtml = renderAlimentiChips(pasto, giorno, momento);
  } else {
    tot = pasto.valori_totali;
  }
  const noteHtml = pasto.note ? `<div class="note-box">🔁 ${pasto.note}</div>` : '';
  return {
    tot,
    html: `<div class="pasto-card">
    <div class="pasto-header">
      <span class="pasto-icon">${mInfo.icon}</span>
      <div class="pasto-info"><div class="pasto-title">${mInfo.label}</div></div>
      <span class="prep-badge ${diffCls}">⏱ ${pasto.tempo_prep_min} min</span>
    </div>
    <div class="pasto-macro-row">
      <div class="pasto-macro-pill">K <span>${fmtK(tot.kcal)}</span></div>
      <div class="pasto-macro-pill">P <span>${fmtG(tot.proteine)}g</span></div>
      <div class="pasto-macro-pill">C <span>${fmtG(tot.carboidrati)}g</span></div>
      <div class="pasto-macro-pill">G <span>${fmtG(tot.grassi)}g</span></div>
      <div class="pasto-macro-pill">F <span>${fmtG(tot.fibre)}g</span></div>
    </div>
    ${noteHtml}
    ${alimentiHtml ? `<div class="pasto-alimenti">${alimentiHtml}</div>` : ''}
  </div>`
  };
}

function renderGiornoPanel(giorno, idx) {
  const tInfo = TIPI_GIORNATA_INFO[giorno.tipo] || { icon: '🔵', label: giorno.tipo };
  const badgeCls = giorno.tipo === 'allenamento' ? 'palestra' : 'riposo';
  const target = PIANO.target[giorno.tipo === 'allenamento' ? 'allenamento' : 'riposo'];
  const mealsOut = giorno.pasti.map(p => renderMealCard(p.momento, p, giorno.giorno));
  const totGiorno = sommaValori(mealsOut.map(m => m.tot));
  const label = GIORNO_LABEL[giorno.giorno] || giorno.giorno;
  return `<div class="day-panel" id="panel-${idx}">
  <div class="day-header"><h2>${label}</h2><span class="badge ${badgeCls}" id="badge-${idx}">${tInfo.icon} ${tInfo.label}</span></div>
  <div class="macros-bar">
    <div class="macro"><div class="val" style="color:${coloreTarget(totGiorno.kcal, target.kcal)}">${fmtK(totGiorno.kcal)}</div><div class="lbl">Kcal</div></div>
    <div class="macro"><div class="val" style="color:${coloreTarget(totGiorno.proteine, target.proteine_g)}">${fmtG(totGiorno.proteine)}g</div><div class="lbl">Prot</div></div>
    <div class="macro"><div class="val" style="color:${coloreTarget(totGiorno.carboidrati, target.carboidrati_g)}">${fmtG(totGiorno.carboidrati)}g</div><div class="lbl">Carbo</div></div>
    <div class="macro"><div class="val" style="color:${coloreTarget(totGiorno.grassi, target.grassi_g)}">${fmtG(totGiorno.grassi)}g</div><div class="lbl">Grassi</div></div>
  </div>
  ${mealsOut.map(m => m.html).join('\n  ')}
</div>`;
}

function renderPiano() {
  const cont = document.getElementById('piano-giorni');
  if (!cont || !PIANO) return;
  cont.innerHTML = PIANO.giorni.map((g, i) => renderGiornoPanel(g, i)).join('\n');
}

// ── scheda "scambia articolo" dal Piano (stessa scheda usata da Prodotti/Articoli) ──
let _swapCtx = null; // {prodottoRef, giorno, momento, returnDayIdx}

function showSwapDetail(prodottoRef, giorno, momento) {
  const activeBtn = document.querySelector('.day-nav-btn.active');
  const returnDayIdx = activeBtn ? parseInt(activeBtn.id.replace('nb', ''), 10) : 0;
  _swapCtx = { prodottoRef, giorno, momento, returnDayIdx };
  document.getElementById('piano-main').style.display = 'none';
  document.getElementById('swap-detail').classList.add('active');
  renderSwapOptions();
}

function hideSwapDetail() {
  document.getElementById('swap-detail').classList.remove('active');
  document.getElementById('piano-main').style.display = '';
  const ctx = _swapCtx;
  renderPiano();
  if (ctx) {
    const btn = document.getElementById('nb' + ctx.returnDayIdx);
    if (btn) showDay(ctx.returnDayIdx, btn);
  }
  _swapCtx = null;
}

function renderSwapOptions() {
  const { prodottoRef, giorno, momento } = _swapCtx;
  const prd = PRODOTTI_MAP[prodottoRef] || {};
  const nutr = PRODOTTI_NUTRIENTI[prodottoRef];
  const generico = nutr ? nutr.valori_per_100g : null;
  const genFonte = nutr ? nutr.fonte_dati : null;
  const collegati = prd.articoli_collegati || [];
  const ov = getOverride(giorno, momento, prodottoRef);

  let currentArtRef;
  if (ov === 'generico') currentArtRef = null;
  else if (ov) currentArtRef = ov;
  else currentArtRef = prd.default_articolo_ref || null;

  document.getElementById('swap-detail-nome').textContent = prd.nome || prodottoRef;

  const opzioni = [];
  if (generico) {
    const fInfo = FONTE_INFO[genFonte] || { simbolo: '~', label: 'Standard' };
    const isCurrent = !currentArtRef;
    opzioni.push(`<div class="opt-card selectable${isCurrent ? ' is-default' : ''}" onclick="selectSwapOption(null)">
      <div class="opt-top">
        <span class="fonte-pill standard">${fInfo.simbolo} ${fInfo.label}</span>
        <span class="opt-nome">${prd.nome} (valore generico)</span>
        ${isCurrent ? '<span class="opt-current-tag">✓ In uso ora</span>' : ''}
      </div>
      <div class="opt-vals"><b>${fmtK(generico.kcal)}</b> kcal · <b>${fmtG(generico.proteine)}g</b> P · <b>${fmtG(generico.carboidrati)}g</b> C · <b>${fmtG(generico.grassi)}g</b> G · <b>${fmtG(generico.fibre)}g</b> F</div>
    </div>`);
  }
  collegati.forEach(aid => {
    const a = ARTICOLI_MAP[aid];
    if (!a) return;
    const isCurrent = aid === currentArtRef;
    const fInfo = FONTE_INFO[a.fonte_dati] || { simbolo: '?', label: a.fonte_dati };
    opzioni.push(`<div class="opt-card selectable${isCurrent ? ' is-default' : ''}" onclick="selectSwapOption('${aid}')">
      <div class="opt-top">
        <span class="fonte-pill etichetta">${fInfo.simbolo} ${fInfo.label}</span>
        <span class="opt-nome">${a.nome}</span>
        ${a.brand ? `<span class="opt-brand">${a.brand}</span>` : ''}
        ${isCurrent ? '<span class="opt-current-tag">✓ In uso ora</span>' : ''}
      </div>
      <div class="opt-vals"><b>${fmtK(a.valori_per_100g.kcal)}</b> kcal · <b>${fmtG(a.valori_per_100g.proteine)}g</b> P · <b>${fmtG(a.valori_per_100g.carboidrati)}g</b> C · <b>${fmtG(a.valori_per_100g.grassi)}g</b> G · <b>${fmtG(a.valori_per_100g.fibre)}g</b> F</div>
    </div>`);
  });

  document.getElementById('swap-detail-content').innerHTML = `
    <div style="padding:0 16px">
      <div class="utente-section" style="margin:0">
        <div class="utente-section-title">Scegli quale usare per questo pasto, oggi</div>
        <div class="optlist">${opzioni.join('')}</div>
      </div>
      <p style="font-size:.74em;color:#a0aec0;padding:10px 4px">La scelta vale solo per questo pasto, in questo giorno del piano — resta salvata su questo dispositivo.</p>
    </div>`;
}

function selectSwapOption(artRefOrNull) {
  const { prodottoRef, giorno, momento } = _swapCtx;
  const prd = PRODOTTI_MAP[prodottoRef] || {};
  if (artRefOrNull === null) {
    setOverride(giorno, momento, prodottoRef, prd.default_articolo_ref ? 'generico' : null);
  } else if (artRefOrNull === prd.default_articolo_ref) {
    setOverride(giorno, momento, prodottoRef, null);
  } else {
    setOverride(giorno, momento, prodottoRef, artRefOrNull);
  }
  renderSwapOptions();
}

renderPiano();
updateMain(); updateSettingsPanel();
const map={0:6,1:0,2:1,3:2,4:3,5:4,6:5};
const autoDay = loadAutoDay();
const toggleEl = document.getElementById('toggleAutoDay');
if (toggleEl) {
  toggleEl.checked = autoDay;
  toggleEl.addEventListener('change', markUnsaved);
}
if (autoDay) {
  const todayIdx=map[new Date().getDay()];
  const todayBtn=document.getElementById('nb'+todayIdx);
  if(todayBtn)showDay(todayIdx,todayBtn);else showDay(0,document.getElementById('nb0'));
} else {
  showDay(0, document.getElementById('nb0'));
}

