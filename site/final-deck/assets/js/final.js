/* 최종 덱: 슬라이드 전환 + 슬라이드별 anime.js 모션
 * ?shot=1 → 애니메이션 끝 상태로 바로 (검증용) · #3 → 3번 슬라이드
 * 데이터: window.DECK_DATA (assets/js/data.js, 실제 데이터에서 자동 생성)
 */
(() => {
  const deck = document.getElementById('deck');
  const slides = [...deck.querySelectorAll('.slide')];
  const progress = document.getElementById('progress');
  const SHOT = new URLSearchParams(location.search).has('shot');
  const D = window.DECK_DATA;
  const NS = 'http://www.w3.org/2000/svg';
  let current = -1, running = [], finals = [];
  // 애니메이션 속도 (12/18 사용자: 한 번 더 2배): 기본 4배, 슬라이드마다 모든 움직임이 1초 안에 끝나게 자동으로 더 빠르게
  const SPEED = 4, MAX_MS = 1000;
  anime.speed = SPEED;

  slides.forEach((s, i) => s.querySelectorAll('.pageno').forEach(p => (p.textContent = `${i + 1} / ${slides.length}`)));
  const fit = () => { const k = Math.min(innerWidth / 1920, innerHeight / 1080); deck.style.transform = `translate(-50%, -50%) scale(${k})`; };
  addEventListener('resize', fit); fit();

  const fmt = n => Math.round(n).toLocaleString('ko-KR');
  const pct = v => `${v >= 0 ? '+' : '−'}${Math.round(Math.abs(v) * 100)}%`;
  const counter = (tl, el, from, to, at, render, step = 1, duration = 1300) => {
    const o = { v: from };
    el.textContent = render(from);
    finals.push(() => (el.textContent = render(to)));
    // anime.js의 round는 "곱했다 반올림" 방식 → 0.01 단위면 round: 100 (예전엔 step을 그대로 넣어서 −34%가 0%로 끝나는 버그)
    tl.add({ targets: o, v: [from, to], round: 1 / step, duration, easing: 'easeInOutCubic',
      update: () => (el.textContent = render(o.v)), complete: () => (el.textContent = render(to)) }, at);
  };
  const enterCommon = (s, tl) => {
    const ins = s.querySelectorAll('.a-in');
    if (ins.length) tl.add({ targets: ins, opacity: [0, 1], translateY: [24, 0], delay: anime.stagger(120), duration: 600, easing: 'easeOutCubic' }, 0);
  };
  const late = (s, tl, at) => {
    const els = s.querySelectorAll('.a-late');
    if (els.length) tl.add({ targets: els, opacity: [0, 1], translateY: [20, 0], delay: anime.stagger(220), duration: 600, easing: 'easeOutCubic' }, at);
  };
  const playVideos = s => s.querySelectorAll('video').forEach(v => {
    v.pause();
    if (SHOT) { v.currentTime = Math.max(0, (v.duration || 10) - 0.1); return; }
    v.currentTime = 0;
    if (v.id !== 'opening') v.playbackRate = +v.dataset.rate || SPEED;   // 오프닝(이야기·효과음)은 원래 속도 · 쿠지 영상은 data-rate(1.25배, 5.9초 → 약 4.7초, 글자 읽을 수 있게)
    // 소리 있는 영상: 브라우저가 소리 자동재생을 막으면 일단 음소거로 재생 (첫 키/클릭 때 소리 켜고 처음부터)
    v.play().catch(() => { v.muted = true; v.play().catch(() => {}); if (v.id === 'opening') document.getElementById('sound-hint').hidden = false; });
  });
  // 덱을 열고 처음 누르는 키(F 전체화면 등)로 오프닝 영상 소리를 켜고 처음부터 다시 재생
  const unlockSound = () => {
    const v = document.getElementById('opening');
    if (v.closest('.slide').classList.contains('active') && v.muted) { v.muted = false; v.currentTime = 0; v.play().catch(() => {}); document.getElementById('sound-hint').hidden = true; }
  };
  // 안전장치: 오프닝 영상(또는 안내 버튼)을 클릭하면 소리 켜고 처음부터 (수업 사이트처럼 자동재생 소리가 막힌 곳 대비)
  const soundOn = () => { const v = document.getElementById('opening'); v.muted = false; v.currentTime = 0; v.play().catch(() => {}); document.getElementById('sound-hint').hidden = true; };
  document.getElementById('opening').addEventListener('click', soundOn);
  document.getElementById('sound-hint').addEventListener('click', e => { e.stopPropagation(); soundOn(); });
  addEventListener('keydown', unlockSound, { once: true, capture: true });
  // (마우스는 영상·안내 버튼 클릭으로 처리 — 누르는 순간 버튼이 사라져 클릭이 '다음 장'으로 새지 않게)

  // 오프닝 영상이 아직 없으면 자리 표시를 그대로 둠
  const opening = document.getElementById('opening');
  const hidePh = () => (document.getElementById('opening-ph').hidden = true);
  if (opening.readyState >= 2) hidePh(); else opening.addEventListener('loadeddata', hidePh);

  // 3장: 가격 사다리 (실제 데이터)
  const LO = -1, HI = 0.25, X = v => ((v - LO) / (HI - LO)) * 100, Z = X(0);
  const ladderTypes = [['scale', '스케일', '정가 대비'], ['nendoroid', '넨도로이드', '정가 대비'], ['crane', '크레인 경품', '뽑는 평균 비용(추정 3,000엔) 대비'], ['kuji', '쿠지 상위상', '상자째 1개당 비용 대비']];
  document.getElementById('ladder').innerHTML = ladderTypes.map(([k, name, sub]) => {
    const v = D.types[k], up = v > 0, left = Math.min(X(v), Z), w = Math.abs(X(v) - Z);
    const pos = up ? `left:calc(${left + w}% + 18px)` : `right:calc(${100 - left}% + 18px)`;
    return `<div class="lrow"><div class="lab"><b>${name}</b><span>${sub}</span></div><div class="ltrack"><div class="lzero" style="left:${Z}%"></div><div class="lbar ${up ? 'up' : 'dn'}" style="left:${left}%;width:${w}%"></div><span class="lval num" data-v="${v}" style="${pos}">${pct(v)}</span></div></div>`;
  }).join('');
  document.getElementById('ladder-axis').innerHTML = [-1, -0.5, 0].map(v => `<i style="left:${X(v)}%">${v === 0 ? '기준가' : pct(v)}</i>`).join('');

  // 4장: 발매 후 경과 × 프리미엄율 산점도 (실제 데이터 80개)
  (() => {
    const svg = document.getElementById('age-svg');
    const W = 1000, H = 560, m = { l: 92, r: 20, t: 16, b: 48 };
    const xs = v => m.l + (v / 80) * (W - m.l - m.r), ys = v => m.t + ((2.25 - v) / 3.15) * (H - m.t - m.b);
    let h = '';
    [-0.5, 0, 0.5, 1, 1.5, 2].forEach(v => {
      h += `<line x1="${m.l}" x2="${W - m.r}" y1="${ys(v)}" y2="${ys(v)}" stroke="${v === 0 ? '#111' : '#e5e7eb'}" stroke-width="${v === 0 ? 2.5 : 1.5}" ${v === 0 ? 'stroke-dasharray="8 6"' : ''}/>`;
      h += `<text x="${m.l - 12}" y="${ys(v) + 7}" text-anchor="end">${v === 0 ? '정가' : pct(v)}</text>`;
    });
    [0, 12, 24, 36, 48, 60, 72].forEach(v => (h += `<text x="${xs(v)}" y="${H - 12}" text-anchor="middle">${v / 12}년</text>`));
    h += `<line x1="${xs(30)}" x2="${xs(30)}" y1="${m.t}" y2="${H - m.b}" stroke="#00b377" stroke-width="2" stroke-dasharray="4 6"/><text x="${xs(30) + 10}" y="${H - m.b - 12}" style="fill:#00b377;font-weight:600">2년 반</text>`;
    h += D.age.map(([mo, p, nd]) => `<circle class="pt" cx="${xs(mo)}" cy="${ys(p)}" r="9" fill="${nd ? '#f47230' : '#257de0'}" fill-opacity=".85" stroke="#fff" stroke-width="2"/>`).join('');
    h += `<path class="age-line" d="${D.ageLine.map(([mo, p], i) => `${i ? 'L' : 'M'}${xs(mo)},${ys(p)}`).join(' ')}" fill="none" stroke="#111" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>`;
    h += D.ageLine.map(([mo, p]) => `<circle class="lp" cx="${xs(mo)}" cy="${ys(p)}" r="7" fill="#111"/>`).join('');
    svg.innerHTML = h;
  })();

  // 9장(한 줄 정리): 티커
  const tick = [['스케일', D.types.scale], ['넨도로이드', D.types.nendoroid], ['크레인 경품', D.types.crane], ['쿠지 상위상', D.types.kuji], ['올려 둔 값 vs 팔린 값', 0.30], ['미개봉', 0.21], ['무료배송 총액', 0.01], ['발매 후 1년', -0.20], ['방영 직후 출시', -0.23]];
  const tickHtml = tick.map(([k, v]) => `<span>${k}<b class="${v < 0 ? 'neg' : ''}">${pct(v)}</b></span>`).join('');
  document.getElementById('ticker').innerHTML = tickHtml + tickHtml;

  let qr2Done = false;
  const QR_URL = 'https://yaho-yahu.github.io/figure-premium-analysis/final-deck/calculator/';
  const builders = {
    hook(s, tl) {
      counter(tl, document.getElementById('spent'), 0, 3000, 500, fmt, 100, 2600);
      tl.add({ targets: '#loss', opacity: [0, 1], scale: [0.4, 1], duration: 600, easing: 'easeOutBack' }, 3200);
      late(s, tl, 3700);
    },
    data(s, tl) {
      s.querySelectorAll('.kpi b').forEach((el, i) => counter(tl, el, 0, +el.dataset.count, 300 + i * 200, fmt));
      late(s, tl, 1800);
    },
    ladder(s, tl) {
      tl.add({ targets: s.querySelectorAll('.lrow'), opacity: [0, 1], translateX: [-24, 0], delay: anime.stagger(140), duration: 500, easing: 'easeOutCubic' }, 100)
        .add({ targets: s.querySelectorAll('.lbar'), scaleX: [0, 1], delay: anime.stagger(450), duration: 900, easing: 'easeOutCubic' }, 600);
      s.querySelectorAll('.lval').forEach((el, i) => counter(tl, el, 0, +el.dataset.v, 600 + i * 450, pct, 0.01, 900));
      late(s, tl, 2600);
    },
    age(s, tl) {
      tl.add({ targets: s.querySelectorAll('.pt'), opacity: [0, 1], r: [0, 9], delay: anime.stagger(12), duration: 300, easing: 'easeOutBack' }, 500)
        .add({ targets: s.querySelector('.age-line'), strokeDashoffset: [anime.setDashoffset, 0], duration: 1500, easing: 'easeInOutSine' }, 1500)
        .add({ targets: s.querySelectorAll('.lp'), opacity: [0, 1], delay: anime.stagger(200), duration: 200, easing: 'linear' }, 1500);
      late(s, tl, 2600);
      tl.add({ targets: '#stamp', scale: [3, 1], opacity: [0, 1], rotate: ['-40deg', '-12deg'], duration: 500, easing: 'easeOutBack' }, 3400);
    },
    kuji(s, tl) { late(s, tl, 1200); },   // 옆 글자는 바로 나오고, 영상은 계속 재생
    bottleneck(s, tl) {
      // +30% 배지가 튀어나오며 강조
      tl.add({ targets: '#bn-pct', scale: [0.4, 1], duration: 500, easing: 'easeOutBack' }, 300);
      late(s, tl, 700);
    },
    design(s, tl) {
      // B에만 있는 줄(실거래가·총액)을 민트로 번쩍 + "이것만 다름" 표시
      tl.add({ targets: s.querySelectorAll('.mock-info'), backgroundColor: ['#00f0a0', '#ecffe0'], delay: anime.stagger(150), duration: 600, easing: 'easeOutQuad' }, 400)
        .add({ targets: s.querySelector('.diff'), scale: [0.5, 1], opacity: [0, 1], duration: 400, easing: 'easeOutBack' }, 400);
      late(s, tl, 800);
    },
    propose(s, tl) {
      // 대학생 카드의 작은 QR (청중이 바로 폰으로 계산기 열기)
      if (!qr2Done && window.QRCode) {
        new QRCode(document.getElementById('qr2'), { text: QR_URL, width: 104, height: 104, colorDark: '#111111', colorLight: '#ffffff' });
        qr2Done = true;
      }
      late(s, tl, 600);
    },
    outro(s, tl) {
      tl.add({ targets: s.querySelectorAll('.oline'), opacity: [0, 1], translateY: [32, 0], delay: anime.stagger(450), duration: 700, easing: 'easeOutCubic' }, 200)
        .add({ targets: s.querySelector('.ticker'), opacity: [0, 1], duration: 600, easing: 'linear' }, 1500);
      const track = document.getElementById('ticker');
      return [anime({ targets: track, translateX: [0, -track.scrollWidth / 2], duration: 26000, easing: 'linear', loop: true, autoplay: !SHOT })];
    },
  };

  const go = i => {
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (i === current) return;
    running.forEach(a => a.pause()); running = []; finals = [];
    slides.forEach((s, k) => s.classList.toggle('active', k === i));
    current = i;
    progress.style.width = `${((i + 1) / slides.length) * 100}%`;
    try { history.replaceState(null, '', `${location.search}#${i + 1}`); } catch (e) {}   // 샌드박스(업로드 사이트)에선 막힐 수 있음
    const s = slides[i];
    document.querySelectorAll('video').forEach(v => v.pause());
    const tl = anime.timeline({ autoplay: !SHOT });
    enterCommon(s, tl);
    const loops = (builders[s.dataset.anim] || (() => {}))(s, tl) || [];
    // 이 슬라이드 타임라인이 1초를 넘으면 그만큼 더 빠르게 · data-speed가 있으면 그 속도(10장 마무리는 천천히)
    anime.speed = +s.dataset.speed || Math.max(SPEED, tl.duration / MAX_MS);
    playVideos(s);
    if (SHOT) { tl.seek(tl.duration); finals.forEach(f => f()); }
    running.push(tl, ...loops);
  };

  addEventListener('keydown', e => {
    if (['ArrowRight', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); go(current + 1); }
    else if (['ArrowLeft', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); go(current - 1); }
    else if (e.key === 'Home') go(0);
    else if (e.key === 'End') go(slides.length - 1);
    else if (e.key.toLowerCase() === 'f') {
      // 전체화면이 허용되지 않는 곳(샌드박스 iframe)에서도 오류 없이 넘어가게
      try { const r = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); if (r && r.catch) r.catch(() => {}); } catch (err) {}
    }
  });
  // 계산기(iframe) 안을 누를 때는 넘어가지 않음 (iframe 클릭은 여기로 오지 않음, 테두리 영역도 제외)
  addEventListener('click', e => { if (!e.target.closest('a, video, button, .calc-frame')) go(current + (e.clientX > innerWidth / 3 ? 1 : -1)); });
  addEventListener('hashchange', () => go((parseInt(location.hash.slice(1), 10) || 1) - 1));
  window.__deck = { go, count: slides.length };
  go((parseInt(location.hash.slice(1), 10) || 1) - 1);
})();
