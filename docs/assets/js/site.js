/* 시계 · 슬라이드쇼 · 확대 보기 (외부 라이브러리 없음) */
(function(){
  'use strict';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Mail: 이메일 주소 복사 ---------- */
  var mailBtn = document.querySelector('.head-mail');
  if(mailBtn){
    var tip = mailBtn.querySelector('.mail-tip'), addr = mailBtn.getAttribute('data-email'), tm = null;
    var done = function(ok){
      tip.textContent = ok ? '복사되었습니다' : addr + ' (직접 복사해 주세요)';
      mailBtn.classList.add('show'); mailBtn.classList.toggle('copied', ok);
      clearTimeout(tm);
      tm = setTimeout(function(){ mailBtn.classList.remove('show', 'copied'); tip.textContent = addr; }, 2000);
    };
    var legacy = function(){
      var ta = document.createElement('textarea'); ta.value = addr; ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0'; document.body.appendChild(ta); ta.select();
      var ok = false; try{ ok = document.execCommand('copy'); }catch(e){}
      document.body.removeChild(ta); return ok;
    };
    mailBtn.addEventListener('click', function(e){
      e.preventDefault();
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(addr).then(function(){ done(true); }, function(){ done(legacy()); });
      } else done(legacy());
    });
  }

  /* ---------- 푸터 시계 ---------- */
  var clock = document.querySelector('[data-clock]');
  if(clock){
    var pad = function(n){ return (n < 10 ? '0' : '') + n; };
    var tick = function(){ var d = new Date(); clock.textContent = pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds()); };
    tick(); setInterval(tick, 1000);
  }

  /* ---------- 유튜브: 썸네일을 누르면 영상으로 바뀜 ---------- */
  [].forEach.call(document.querySelectorAll('.nyt-yt'), function(box){
    var im = box.querySelector('img');
    if(im) im.addEventListener('error', function(){
      var id = box.getAttribute('data-yt');
      if(im.src.indexOf('hqdefault') < 0) im.src = 'https://i.ytimg.com/vi/' + id + '/hqdefault.jpg';
    });
    box.addEventListener('click', function(){
      if(location.protocol === 'file:'){ window.open('https://youtu.be/' + box.getAttribute('data-yt'), '_blank', 'noopener'); return; }   /* 컴퓨터에서 파일로 열면 유튜브가 임베드를 막음 */
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + box.getAttribute('data-yt') + '?autoplay=1&rel=0';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
      f.title = im ? im.alt : 'YouTube';
      box.innerHTML = ''; box.appendChild(f);
    });
  });

  /* ---------- 그래프 아래 목록: 유형이 아래 줄로 내려가면 가운데 점 숨김 ---------- */
  function markWrapped(){
    [].forEach.call(document.querySelectorAll('.g-m'), function(m){
      var v = m.querySelector('.g-nw'), t = m.querySelector('.g-ty');
      if(!v || !t) return;
      m.classList.remove('is-wrapped');
      if(t.offsetTop > v.offsetTop + 4) m.classList.add('is-wrapped');
    });
  }
  markWrapped(); window.addEventListener('resize', markWrapped); window.addEventListener('load', markWrapped);
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(markWrapped);

  /* ---------- 그래프: 아래 목록에 마우스를 올리면 해당 점 강조 ---------- */
  var dots = document.querySelectorAll('.g-dot');
  [].forEach.call(document.querySelectorAll('.g-cols li'), function(li, i){
    var on = function(v){ return function(){ if(dots[i]) dots[i].classList.toggle('on', v); }; };
    li.addEventListener('mouseenter', on(true)); li.addEventListener('mouseleave', on(false));
    li.addEventListener('focusin', on(true)); li.addEventListener('focusout', on(false));
  });

  /* ---------- 확대 보기 ---------- */
  var lb, stage, thumbs, lbCount, lbCap, built = null, list = [], idx = 0, lbOpen = false;

  function buildLB(){
    if(lb) return;
    lb = document.createElement('div'); lb.className = 'nyt-lb';
    lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<span class="lb-count"></span><button class="lb-close" aria-label="닫기">&times;</button>' +
      '<button class="lb-nav lb-prev" aria-label="이전"><svg viewBox="0 0 24 24"><path d="M15 4l-8 8 8 8"/></svg></button>' +
      '<div class="lb-stage"></div>' +
      '<button class="lb-nav lb-next" aria-label="다음"><svg viewBox="0 0 24 24"><path d="M9 4l8 8-8 8"/></svg></button>' +
      '<div class="lb-cap"></div><div class="lb-thumbs"></div>';
    document.body.appendChild(lb);
    thumbs = lb.querySelector('.lb-thumbs'); stage = lb.querySelector('.lb-stage'); lbCount = lb.querySelector('.lb-count'); lbCap = lb.querySelector('.lb-cap');
    lb.addEventListener('click', function(e){
      var t = e.target;
      var th = t.closest('.lb-th'); if(th) return lbGo(+th.getAttribute('data-i'));
      if(t.closest('.lb-prev')) return lbGo(idx - 1);
      if(t.closest('.lb-next')) return lbGo(idx + 1);
      if(t.closest('.lb-close') || t === lb || t === stage) lbClose();
    });
    var sx = null;
    lb.addEventListener('touchstart', function(e){ sx = e.touches[0].clientX; }, {passive:true});
    lb.addEventListener('touchend', function(e){
      if(sx === null) return;
      var dx = e.changedTouches[0].clientX - sx; sx = null;
      if(Math.abs(dx) > 40) lbGo(idx + (dx < 0 ? 1 : -1));
    }, {passive:true});
  }
  function lbShow(){
    var im = list.imgs[idx], node = document.createElement('img');
    stage.innerHTML = '';
    node.alt = im.alt || '';
    var full = im.getAttribute('data-full'), orig = im.currentSrc || im.src;
    if(full && full !== orig){ node.onerror = function(){ node.onerror = null; node.src = orig; }; node.src = full; }
    else node.src = orig;
    stage.appendChild(node);
    lbCount.textContent = (idx + 1) + ' / ' + list.imgs.length;
    lbCap.textContent = (list.capFn ? list.capFn(idx) : list.cap) || '';
    lb.classList.toggle('single', list.imgs.length < 2);
    if(built !== list.imgs){                                   /* 오른쪽 썸네일 목록 (슬라이드쇼가 바뀔 때만 다시 만듦) */
      built = list.imgs; thumbs.innerHTML = '';
      list.imgs.forEach(function(src, i){
        var b = document.createElement('button'), ti = document.createElement('img');
        b.type = 'button'; b.className = 'lb-th'; b.setAttribute('data-i', i); b.setAttribute('aria-label', (i + 1) + '번째 사진');
        ti.src = src.currentSrc || src.src; ti.alt = ''; b.appendChild(ti); thumbs.appendChild(b);
      });
    }
    [].forEach.call(thumbs.children, function(b, i){ b.classList.toggle('on', i === idx); });
    var cur = thumbs.children[idx]; if(cur && cur.scrollIntoView) cur.scrollIntoView({block:'nearest', inline:'nearest'});
  }
  function lbGo(n){ idx = (n + list.imgs.length) % list.imgs.length; lbShow(); if(list.sync) list.sync(idx); }
  function lbOpenAt(imgs, i, capFn, sync){
    buildLB(); list = {imgs: imgs, capFn: capFn, sync: sync}; idx = i; lbShow();
    lb.classList.add('open'); lbOpen = true;
    document.documentElement.style.overflow = 'hidden';
  }
  function lbClose(){
    if(!lb) return;
    lb.classList.remove('open'); lbOpen = false;
    document.documentElement.style.overflow = '';
  }
  document.addEventListener('keydown', function(e){
    if(!lbOpen) return;
    if(e.key === 'Escape') lbClose();
    else if(e.key === 'ArrowLeft') lbGo(idx - 1);
    else if(e.key === 'ArrowRight') lbGo(idx + 1);
  });

  function fitFacts(){          /* 건축개요가 썸네일 줄 높이 안에 들어오도록 글자 크기를 조절 */
    var box = document.querySelector('.nyt-facts-box'), inn = box && box.querySelector('.nyt-facts-in');
    if(!box) return;
    box.style.removeProperty('--k');
    if(window.matchMedia('(max-width: 900px)').matches) return;
    for(var k = 1.0; k >= 0.5; k -= 0.02){
      box.style.setProperty('--k', k.toFixed(2));
      if(inn.scrollHeight <= inn.clientHeight + 1) break;
    }
  }
  fitFacts(); window.addEventListener('resize', fitFacts); window.addEventListener('load', fitFacts);
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(fitFacts);

  /* ---------- Research: 책처럼 넘겨 보는 보고서 ---------- */
  [].forEach.call(document.querySelectorAll('.research'), function(root){
    var book = root.querySelector('.book'), leaves = [].slice.call(root.querySelectorAll('.leaf'));
    var total = +root.getAttribute('data-pages'), N = leaves.length;      /* N = 책장(앞뒤 2쪽) 수 */
    var countEl = root.querySelector('.bk-count'), goInput = root.querySelector('.bk-go input');
    var single = root.querySelector('.book-single'), sImg = single.querySelector('img');
    var cur = 0, sp = 1, busy = false;                                     /* cur: 넘겨진 책장 수 / sp: 한 쪽 보기에서 현재 쪽 */
    var mq = window.matchMedia('(max-width: 700px)');
    var dir = root.getAttribute('data-dir');
    function src(p){ return dir + '/' + ('00' + p).slice(-3) + '.webp'; }
    function isActive(){            /* 화면 가운데에 가장 가까운 책이 키보드 입력을 받음 */
      var best = null, bd = 1e9, mid = window.innerHeight / 2;
      [].forEach.call(document.querySelectorAll('.research'), function(r){ var b = r.getBoundingClientRect(), d = Math.abs((b.top + b.bottom) / 2 - mid); if(b.bottom > 0 && b.top < window.innerHeight && d < bd){ bd = d; best = r; } });
      return best === root;
    }
    function load(k){ var l = leaves[k]; if(!l) return; [].forEach.call(l.querySelectorAll('img[data-src]'), function(im){ im.src = im.getAttribute('data-src'); im.removeAttribute('data-src'); }); }
    function preload(){ for(var k = cur - 3; k <= cur + 3; k++) if(k >= 0 && k < N) load(k); }
    function label(){
      if(mq.matches) return sp + ' / ' + total;
      if(cur === 0) return '1 / ' + total;
      if(cur >= N) return total + ' / ' + total;
      return (2 * cur) + '\u2013' + (2 * cur + 1) + ' / ' + total;
    }
    function paint(){
      leaves.forEach(function(l, k){
        var f = k < cur;
        l.classList.toggle('flipped', f);
        if(!l.classList.contains('turning')) l.style.zIndex = f ? (k + 1) : (N - k);
      });
      book.setAttribute('data-state', cur === 0 ? 'closed-start' : (cur >= N ? 'closed-end' : 'open'));
      countEl.textContent = label(); preload();
    }
    function turn(dir){
      if(mq.matches){ show(sp + (dir > 0 ? 1 : -1)); return; }
      var to = cur + dir; if(to < 0 || to > N || busy) return;
      var l = leaves[dir > 0 ? cur : cur - 1]; busy = true;
      l.classList.add('turning'); l.style.zIndex = N + 5;
      cur = to; paint();
      setTimeout(function(){ l.classList.remove('turning'); paint(); busy = false; }, 920);
    }
    function show(p){
      p = Math.max(1, Math.min(total, p)); sp = p;
      sImg.src = src(p); sImg.alt = p + '쪽'; countEl.textContent = label();
      var nx = new Image(); nx.src = src(Math.min(total, p + 1));
    }
    function goTo(p){
      p = Math.max(1, Math.min(total, p || 1));
      if(mq.matches){ show(p); return; }
      var to = (p % 2 === 1) ? (p - 1) / 2 : p / 2;
      book.classList.add('no-anim'); cur = Math.min(N, to); paint();
      void book.offsetWidth; book.classList.remove('no-anim');
    }
    leaves.forEach(function(l, k){
      l.addEventListener('click', function(){ turn(k < cur ? -1 : 1); });
      l.addEventListener('mousedown', function(e){ e.preventDefault(); });
    });
    root.querySelector('.bk-prev').addEventListener('click', function(){ turn(-1); });
    root.querySelector('.bk-next').addEventListener('click', function(){ turn(1); });
    goInput.addEventListener('keydown', function(e){ if(e.key === 'Enter'){ goTo(parseInt(goInput.value, 10)); goInput.blur(); } e.stopPropagation(); });
    document.addEventListener('keydown', function(e){
      if(zoomOpen || e.target.tagName === 'INPUT' || !isActive()) return;
      if(e.key === 'ArrowRight') turn(1); else if(e.key === 'ArrowLeft') turn(-1);
    });
    var tx = null;
    root.querySelector('.book-stage').addEventListener('touchstart', function(e){ tx = e.touches[0].clientX; }, {passive:true});
    root.querySelector('.book-stage').addEventListener('touchend', function(e){
      if(tx === null) return; var dx = e.changedTouches[0].clientX - tx; tx = null;
      if(Math.abs(dx) > 40) turn(dx < 0 ? 1 : -1);
    }, {passive:true});
    /* 확대 보기: 한 쪽씩 원래 크기로 */
    var zoomOpen = false, zp = 1, zv = document.createElement('div');
    zv.className = 'bk-zoomview';
    zv.innerHTML = '<div class="zv-top"><span class="zv-count"></span></div><button class="zv-close" aria-label="닫기">&times;</button><button class="zv-prev" aria-label="이전 쪽">&#8249;</button><button class="zv-next" aria-label="다음 쪽">&#8250;</button><div class="zv-scroll"><img alt=""></div>';
    document.body.appendChild(zv);
    var zImg = zv.querySelector('img'), zCount = zv.querySelector('.zv-count'), zScroll = zv.querySelector('.zv-scroll');
    function zshow(p){ zp = Math.max(1, Math.min(total, p)); zImg.src = src(zp); zImg.alt = zp + '쪽'; zCount.textContent = zp + ' / ' + total; zScroll.scrollTop = 0; }
    function zclose(){ zv.classList.remove('open'); zoomOpen = false; document.documentElement.style.overflow = ''; goTo(zp); }
    root.querySelector('.bk-zoom').addEventListener('click', function(){
      var p = mq.matches ? sp : (cur === 0 ? 1 : (cur >= N ? total : 2 * cur + 1));
      zoomOpen = true; zv.classList.add('open'); document.documentElement.style.overflow = 'hidden'; zshow(p);
    });
    zv.querySelector('.zv-close').addEventListener('click', zclose);
    zv.querySelector('.zv-prev').addEventListener('click', function(){ zshow(zp - 1); });
    zv.querySelector('.zv-next').addEventListener('click', function(){ zshow(zp + 1); });
    document.addEventListener('keydown', function(e){
      if(!zoomOpen) return;
      if(e.key === 'Escape') zclose(); else if(e.key === 'ArrowRight') zshow(zp + 1); else if(e.key === 'ArrowLeft') zshow(zp - 1);
    });
    function layout(){ single.hidden = !mq.matches; if(mq.matches) show(sp); else paint(); }
    if(mq.addEventListener) mq.addEventListener('change', layout);
    paint(); layout();
  });

  /* ---------- 슬라이드쇼 ---------- */
  function initSlideshow(ss){
    var frame = ss.querySelector('.ss-frame');
    var imgs = [].slice.call(frame.querySelectorAll('img'));
    var count = ss.querySelector('.ss-count');
    var zoom = ss.querySelector('.ss-zoom');
    var delay = parseFloat(ss.getAttribute('data-autoplay')) || 0;
    var cur = 0, timer = null;
    if(imgs.length < 2) ss.classList.add('single');

    function ratio(im){
      if(im.naturalWidth) frame.style.setProperty('--ar', im.naturalWidth + ' / ' + im.naturalHeight);
    }
    imgs.forEach(function(im, i){
      im.addEventListener('load', function(){ if(i === cur) ratio(im); });
      im.addEventListener('error', function(){
        if(im.getAttribute('data-tried')) return im.classList.add('is-broken');
        im.setAttribute('data-tried', '1');                      /* 추측 주소가 틀렸을 때 확장자를 바꿔 한 번 더 시도 */
        var alt = im.getAttribute('data-alt-src');
        if(alt){ im.src = alt; } else im.classList.add('is-broken');
      });
      if(im.complete && im.naturalWidth && i === cur) ratio(im);
    });

    var capEl = ss.parentNode.querySelector('.nyt-cap'), caps = null;
    if(capEl && capEl.getAttribute('data-caps')){ try{ caps = JSON.parse(capEl.getAttribute('data-caps')); }catch(e){} }
    var lbcaps = null;
    try{ lbcaps = JSON.parse(ss.getAttribute('data-lbcaps') || 'null'); }catch(e){}
    function lbCapOf(i){ if(lbcaps) return lbcaps[i] || ''; var t = document.createElement('div'); t.innerHTML = capOf(i); return t.textContent; }
    function capOf(i){ return caps ? (caps[i] || '') : ((capEl || {}).textContent || ''); }
    function paint(){
      if(count) count.textContent = (cur + 1) + ' / ' + imgs.length;
      if(caps && capEl) capEl.innerHTML = capOf(cur);
    }
    function show(n, fromLB){
      imgs[cur].classList.remove('is-active');
      cur = (n + imgs.length) % imgs.length;
      imgs[cur].classList.add('is-active');
      if(imgs[cur].loading === 'lazy') imgs[cur].loading = 'eager';
      ratio(imgs[cur]); paint();
    }
    ss.querySelector('.ss-prev') && ss.querySelector('.ss-prev').addEventListener('click', function(e){ e.stopPropagation(); show(cur - 1); restart(); });
    ss.querySelector('.ss-next') && ss.querySelector('.ss-next').addEventListener('click', function(e){ e.stopPropagation(); show(cur + 1); restart(); });
    if(zoom && !ss.classList.contains('nozoom')){
      zoom.addEventListener('click', function(){
        stop();
        lbOpenAt(imgs, cur, lbCapOf, function(i){ show(i); });
      });
    }
    var sx = null;
    frame.addEventListener('touchstart', function(e){ sx = e.touches[0].clientX; }, {passive:true});
    frame.addEventListener('touchend', function(e){
      if(sx === null) return;
      var dx = e.changedTouches[0].clientX - sx; sx = null;
      if(Math.abs(dx) > 40){ show(cur + (dx < 0 ? 1 : -1)); restart(); }
    }, {passive:true});

    function start(){ if(delay && !reduce && imgs.length > 1 && !timer) timer = setInterval(function(){ if(!lbOpen) show(cur + 1); }, delay * 1000); }
    function stop(){ if(timer){ clearInterval(timer); timer = null; } }
    function restart(){ stop(); }
    ss.addEventListener('mouseleave', function(){ if(!lbOpen) start(); });
    ss.addEventListener('mouseenter', stop);
    document.addEventListener('visibilitychange', function(){ document.hidden ? stop() : start(); });
    [].forEach.call((ss.parentNode || document).querySelectorAll('.nyt-th'), function(b){          /* 아래 썸네일: 눌러서 확대 */
      b.addEventListener('click', function(){
        stop();
        lbOpenAt(imgs, +b.getAttribute('data-i'), lbCapOf, function(i){ show(i); });
      });
    });
    paint(); start();
  }
  [].forEach.call(document.querySelectorAll('.nyt-ss'), initSlideshow);

  /* ---------- 전체 폭 미디어(이미지/영상) 실패 시 표시 ---------- */
  [].forEach.call(document.querySelectorAll('.nyt-fig img'), function(im){
    im.addEventListener('error', function(){
      var alt = im.getAttribute('data-alt-src');
      if(alt && !im.getAttribute('data-tried')){ im.setAttribute('data-tried', '1'); im.src = alt; return; }
      im.style.minHeight = '12rem'; im.alt = im.getAttribute('data-hash') || '';
    });
  });
})();
