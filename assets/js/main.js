/* BN Environmental Solutions — site behaviour (vanilla JS, no dependencies) */
(function () {
  'use strict';

  var doc = document;
  var DATA = window.BN_DATA || { projects: {}, news: {} };
  var reduceMotion = window.matchMedia
    ? window.matchMedia('(prefers-reduced-motion: reduce)').matches
    : false;

  function $(selector, root) {
    return (root || doc).querySelector(selector);
  }

  function $all(selector, root) {
    return Array.prototype.slice.call((root || doc).querySelectorAll(selector));
  }

  function safeReplaceUrl(url) {
    try {
      window.history.replaceState(null, '', url);
    } catch (err) {
      /* history API can be restricted on file:// — filtering still works */
    }
  }

  function el(tag, className, text) {
    var node = doc.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  /* ------------------------------------------------------------------------
     Header, back to top
     ------------------------------------------------------------------------ */
  var header = $('[data-header]');
  var toTop = $('[data-to-top]');

  function onScroll() {
    var y = window.scrollY || window.pageYOffset || 0;
    if (header) header.classList.toggle('is-scrolled', y > 60);
    if (toTop) toTop.classList.toggle('is-visible', y > 720);
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  if (toTop) {
    toTop.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' });
    });
  }

  /* ------------------------------------------------------------------------
     Mobile navigation
     ------------------------------------------------------------------------ */
  var nav = $('[data-nav]');
  var navToggle = $('[data-nav-toggle]');
  var scrim = $('[data-nav-scrim]');

  function setNav(open) {
    if (!nav || !navToggle) return;
    nav.classList.toggle('is-open', open);
    navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    navToggle.setAttribute('aria-label', open ? 'Đóng menu' : 'Mở menu');
    if (scrim) scrim.classList.toggle('is-open', open);
    doc.body.classList.toggle('no-scroll', open);
    if (!open) {
      $all('.nav-item.is-open', nav).forEach(function (item) {
        item.classList.remove('is-open');
        var toggle = $('.sub-toggle', item);
        if (toggle) toggle.setAttribute('aria-expanded', 'false');
      });
    }
  }

  if (navToggle && nav) {
    navToggle.addEventListener('click', function () {
      setNav(!nav.classList.contains('is-open'));
    });
    $all('a', nav).forEach(function (link) {
      link.addEventListener('click', function () {
        setNav(false);
      });
    });
  }

  if (scrim) {
    scrim.addEventListener('click', function () {
      setNav(false);
    });
  }

  doc.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && nav && nav.classList.contains('is-open')) {
      setNav(false);
      if (navToggle) navToggle.focus();
    }
  });

  $all('.sub-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.nav-item');
      if (!item) return;
      var open = item.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });

  if (window.matchMedia) {
    var desktopQuery = window.matchMedia('(min-width: 1121px)');
    var onBreakpoint = function (e) {
      if (e.matches) setNav(false);
    };
    if (desktopQuery.addEventListener) desktopQuery.addEventListener('change', onBreakpoint);
    else if (desktopQuery.addListener) desktopQuery.addListener(onBreakpoint);
  }

  /* ------------------------------------------------------------------------
     Reveal on scroll
     ------------------------------------------------------------------------ */
  var revealEls = $all('[data-reveal]');

  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealEls.forEach(function (node) {
      node.classList.add('is-visible');
    });
  } else {
    var revealObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            revealObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1, rootMargin: '0px 0px -36px 0px' }
    );
    revealEls.forEach(function (node) {
      revealObserver.observe(node);
    });
  }

  /* ------------------------------------------------------------------------
     Counters
     ------------------------------------------------------------------------ */
  var counters = $all('[data-count]');
  var numberFormat = new Intl.NumberFormat('vi-VN');

  if (!reduceMotion && 'IntersectionObserver' in window && counters.length) {
    var animateCounter = function (node) {
      var target = parseFloat(node.getAttribute('data-count'));
      if (!isFinite(target)) return;
      var duration = 1500;
      var startTime = null;

      var step = function (now) {
        if (startTime === null) startTime = now;
        var progress = Math.min((now - startTime) / duration, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        node.textContent = numberFormat.format(Math.round(target * eased));
        if (progress < 1) {
          window.requestAnimationFrame(step);
        } else {
          node.textContent = numberFormat.format(target);
        }
      };

      window.requestAnimationFrame(step);
    };

    var counterObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            animateCounter(entry.target);
            counterObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.4 }
    );

    counters.forEach(function (node) {
      counterObserver.observe(node);
    });
  }

  /* ------------------------------------------------------------------------
     Filters (projects list + news list)
     ------------------------------------------------------------------------ */
  var countWords = { projects: 'dự án', news: 'bài viết' };

  $all('[data-filter-group]').forEach(function (bar) {
    var group = bar.getAttribute('data-filter-group');
    var container = $('[data-filter-items="' + group + '"]');
    if (!container) return;

    var buttons = $all('[data-filter]', bar);
    var items = $all('[data-cat]', container);
    var statusEl = $('[data-filter-status="' + group + '"]');
    var emptyEl = $('[data-filter-empty="' + group + '"]');
    var total = items.length;
    var word = countWords[group] || 'mục';

    var apply = function (filter, fromUrl) {
      var visible = 0;
      items.forEach(function (item) {
        var show = filter === 'all' || item.getAttribute('data-cat') === filter;
        item.hidden = !show;
        if (show) visible += 1;
      });

      buttons.forEach(function (btn) {
        var active = btn.getAttribute('data-filter') === filter;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      });

      if (statusEl) {
        statusEl.textContent = 'Hiển thị ' + visible + ' / ' + total + ' ' + word;
      }
      if (emptyEl) emptyEl.hidden = visible !== 0;

      if (!fromUrl) {
        var url = new URL(window.location.href);
        if (filter === 'all') url.searchParams.delete('cat');
        else url.searchParams.set('cat', filter);
        safeReplaceUrl(url.toString());
      }
    };

    var initial = new URLSearchParams(window.location.search).get('cat') || 'all';
    var valid = buttons.some(function (btn) {
      return btn.getAttribute('data-filter') === initial;
    });
    if (!valid) initial = 'all';
    apply(initial, true);

    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        apply(btn.getAttribute('data-filter'), false);
      });
    });
  });

  /* ------------------------------------------------------------------------
     Interactive map (home page)
     ------------------------------------------------------------------------ */
  var mapSvg = $('[data-vn-map]');
  var chips = $all('.loc-chip');
  var regionTabs = $all('[data-region-filter]');

  if (mapSvg && chips.length) {
    var paths = {};
    $all('path.prov', mapSvg).forEach(function (path) {
      paths[path.id] = path;
    });

    var selectedChip = null;

    var focusPath = function (provinceId, on) {
      var path = paths[provinceId];
      if (!path) return;
      path.classList.toggle('is-focus', !!on);
      mapSvg.classList.toggle('has-focus', !!$('.prov.is-focus', mapSvg));
    };

    var deselectChip = function () {
      if (!selectedChip) return;
      selectedChip.classList.remove('is-active');
      focusPath(selectedChip.getAttribute('data-prov'), false);
      selectedChip = null;
    };

    var setRegion = function (region) {
      regionTabs.forEach(function (tab) {
        var active = tab.getAttribute('data-region-filter') === region;
        tab.classList.toggle('is-active', active);
        tab.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      chips.forEach(function (chip) {
        chip.hidden = !(region === 'tat-ca' || chip.getAttribute('data-region') === region);
      });
      deselectChip();
    };

    var selectChip = function (chip) {
      if (selectedChip === chip) {
        deselectChip();
        return;
      }
      deselectChip();
      selectedChip = chip;
      chip.classList.add('is-active');
      focusPath(chip.getAttribute('data-prov'), true);
    };

    chips.forEach(function (chip) {
      var provinceId = chip.getAttribute('data-prov');

      chip.addEventListener('mouseenter', function () {
        focusPath(provinceId, true);
      });
      chip.addEventListener('mouseleave', function () {
        if (selectedChip !== chip) focusPath(provinceId, false);
      });
      chip.addEventListener('focus', function () {
        focusPath(provinceId, true);
      });
      chip.addEventListener('blur', function () {
        if (selectedChip !== chip) focusPath(provinceId, false);
      });
      chip.addEventListener('click', function () {
        selectChip(chip);
      });
    });

    Object.keys(paths).forEach(function (provinceId) {
      paths[provinceId].addEventListener('click', function () {
        var chip = chips.filter(function (c) {
          return c.getAttribute('data-prov') === provinceId;
        })[0];
        if (!chip) return;
        if (chip.hidden) {
          setRegion('tat-ca');
        }
        selectChip(chip);
      });
    });

    regionTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        setRegion(tab.getAttribute('data-region-filter'));
      });
    });
  }

  /* ------------------------------------------------------------------------
     Dialogs (project detail + news article)
     ------------------------------------------------------------------------ */
  function setupDialog(dialog) {
    if (!dialog) return null;

    var close = function () {
      if (typeof dialog.close === 'function') {
        if (dialog.open) dialog.close();
      } else {
        dialog.removeAttribute('open');
      }
    };

    dialog.addEventListener('click', function (event) {
      if (event.target === dialog) close();
    });

    $all('[data-close-dialog]', dialog).forEach(function (btn) {
      btn.addEventListener('click', close);
    });

    return {
      open: function () {
        if (typeof dialog.showModal === 'function') {
          if (!dialog.open) dialog.showModal();
        } else {
          dialog.setAttribute('open', '');
        }
      },
      close: close
    };
  }

  var projectDialog = $('#project-modal');
  var projectModal = setupDialog(projectDialog);
  var newsDialog = $('#news-modal');
  var newsModal = setupDialog(newsDialog);

  function openProject(slug, updateUrl) {
    var project = DATA.projects && DATA.projects[slug];
    if (!project || !projectDialog || !projectModal) return;

    var media = $('[data-modal-media]', projectDialog);
    var img = $('img', media);
    img.src = project.image;
    img.alt = project.title;

    $('[data-modal-meta]', projectDialog).textContent =
      project.category + ' · ' + project.location + ' · ' + project.year;
    $('[data-modal-title]', projectDialog).textContent = project.title;

    var textWrap = $('[data-modal-text]', projectDialog);
    textWrap.textContent = '';
    project.body.forEach(function (paragraph) {
      textWrap.appendChild(el('p', '', paragraph));
    });

    var facts = $('[data-modal-facts]', projectDialog);
    facts.textContent = '';
    (project.facts || []).forEach(function (fact) {
      var row = el('div');
      row.appendChild(el('dt', '', fact.label));
      row.appendChild(el('dd', '', fact.value));
      facts.appendChild(row);
    });

    projectModal.open();

    if (updateUrl) {
      var url = new URL(window.location.href);
      url.searchParams.set('du-an', slug);
      safeReplaceUrl(url.toString());
    }
  }

  function openNews(slug, updateUrl) {
    var item = DATA.news && DATA.news[slug];
    if (!item || !newsDialog || !newsModal) return;

    var media = $('[data-modal-media]', newsDialog);
    var img = $('img', media);
    img.src = item.image;
    img.alt = item.title;

    $('[data-modal-meta]', newsDialog).textContent = item.category + ' · ' + item.date;
    $('[data-modal-title]', newsDialog).textContent = item.title;

    var textWrap = $('[data-modal-text]', newsDialog);
    textWrap.textContent = '';
    item.body.forEach(function (paragraph) {
      textWrap.appendChild(el('p', '', paragraph));
    });

    newsModal.open();

    if (updateUrl) {
      var url = new URL(window.location.href);
      url.searchParams.set('bai', slug);
      safeReplaceUrl(url.toString());
    }
  }

  if (projectDialog) {
    $all('[data-project]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        openProject(btn.getAttribute('data-project'), true);
      });
    });
    projectDialog.addEventListener('close', function () {
      var url = new URL(window.location.href);
      if (url.searchParams.has('du-an')) {
        url.searchParams.delete('du-an');
        safeReplaceUrl(url.toString());
      }
    });
    var initialProject = new URLSearchParams(window.location.search).get('du-an');
    if (initialProject) openProject(initialProject, false);
  }

  if (newsDialog) {
    $all('[data-news]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        openNews(btn.getAttribute('data-news'), true);
      });
    });
    newsDialog.addEventListener('close', function () {
      var url = new URL(window.location.href);
      if (url.searchParams.has('bai')) {
        url.searchParams.delete('bai');
        safeReplaceUrl(url.toString());
      }
    });
    var initialNews = new URLSearchParams(window.location.search).get('bai');
    if (initialNews) openNews(initialNews, false);
  }

  /* ------------------------------------------------------------------------
     Contact form
     ------------------------------------------------------------------------ */
  var contactForm = $('[data-contact-form]');

  if (contactForm) {
    var statusBox = $('[data-form-status]', contactForm);
    var CONTACT_EMAIL = 'moitruongbaongoc.ltd@gmail.com';
    var emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

    var fields = {
      name: { input: $('#name', contactForm), test: function (v) { return v.trim().length >= 2; }, message: 'Vui lòng nhập họ tên (ít nhất 2 ký tự).' },
      email: { input: $('#email', contactForm), test: function (v) { return emailPattern.test(v.trim()); }, message: 'Vui lòng nhập địa chỉ email hợp lệ.' },
      phone: { input: $('#phone', contactForm), test: function (v) { var t = v.trim(); if (!t) return true; return /^[0-9+\-().\s]+$/.test(t) && t.replace(/\D/g, '').length >= 9 && t.replace(/\D/g, '').length <= 15; }, message: 'Số điện thoại chưa hợp lệ (9–15 chữ số).' },
      message: { input: $('#message', contactForm), test: function (v) { return v.trim().length >= 10; }, message: 'Vui lòng mô tả nội dung (ít nhất 10 ký tự).' },
      consent: { input: $('#consent', contactForm), test: function () { return fields.consent.input.checked; }, message: 'Vui lòng xác nhận đồng ý để BN liên hệ lại.' }
    };

    var setFieldState = function (key, valid) {
      var input = fields[key].input;
      if (!input) return;
      var error = $('#' + input.id + '-error', contactForm);
      input.setAttribute('aria-invalid', valid ? 'false' : 'true');
      if (error) {
        error.textContent = valid ? '' : fields[key].message;
        error.classList.toggle('is-visible', !valid);
      }
    };

    Object.keys(fields).forEach(function (key) {
      var input = fields[key].input;
      if (!input) return;
      var validate = function () {
        if (input.getAttribute('aria-invalid') === 'true') {
          setFieldState(key, fields[key].test(input.value));
        }
      };
      input.addEventListener('input', validate);
      input.addEventListener('change', validate);
    });

    var prefillJob = function () {
      var position = new URLSearchParams(window.location.search).get('vi-tri');
      if (!position) return;
      var clean = position.replace(/[\u0000-\u001f\u007f]/g, '').slice(0, 140);
      var messageEl = $('#message', contactForm);
      var topicEl = $('#topic', contactForm);
      if (messageEl && !messageEl.value) {
        messageEl.value = 'Tôi muốn ứng tuyển vị trí: ' + clean + '.\n\nTôi đã đọc mô tả công việc và xin gửi CV kèm theo.';
      }
      if (topicEl) topicEl.value = 'Tuyển dụng';
    };
    prefillJob();

    contactForm.addEventListener('submit', function (event) {
      event.preventDefault();

      var firstInvalid = null;
      Object.keys(fields).forEach(function (key) {
        var field = fields[key];
        if (!field.input) return;
        var valid = field.test(field.input.value);
        setFieldState(key, valid);
        if (!valid && !firstInvalid) firstInvalid = field.input;
      });

      if (firstInvalid) {
        if (statusBox) {
          statusBox.classList.remove('is-visible');
        }
        firstInvalid.focus();
        return;
      }

      var name = $('#name', contactForm).value.trim();
      var org = $('#org', contactForm).value.trim();
      var email = $('#email', contactForm).value.trim();
      var phone = $('#phone', contactForm).value.trim();
      var topic = $('#topic', contactForm).value;
      var message = $('#message', contactForm).value.trim();

      var subject = 'Yêu cầu liên hệ từ ' + name + (topic ? ' — ' + topic : '');
      var lines = [
        'Họ và tên: ' + name,
        'Cơ quan / Đơn vị: ' + (org || '(không cung cấp)'),
        'Email: ' + email,
        'Số điện thoại: ' + (phone || '(không cung cấp)'),
        'Lĩnh vực quan tâm: ' + (topic || '(không chọn)'),
        '',
        'Nội dung:',
        message
      ];
      var mailto = 'mailto:' + CONTACT_EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));

      if (statusBox) {
        statusBox.textContent = '';
        statusBox.classList.add('is-visible');
        statusBox.classList.remove('is-error');
        statusBox.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#icon-check-circle"></use></svg>';
        var copy = el('div');
        copy.appendChild(el('p', '', 'Yêu cầu của bạn đã được soạn sẵn. Ứng dụng email sẽ mở để gửi nội dung tới ' + CONTACT_EMAIL + '.'));
        var fallback = el('p', '', 'Nếu ứng dụng email không tự mở, hãy ');
        var link = el('a', '', 'bấm vào đây');
        link.href = mailto;
        fallback.appendChild(link);
        fallback.appendChild(doc.createTextNode(' hoặc gọi 024 6294 3999.'));
        copy.appendChild(fallback);
        statusBox.appendChild(copy);
      }

      window.location.href = mailto;
    });
  }
})();
