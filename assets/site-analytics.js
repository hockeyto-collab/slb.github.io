/* SLB website analytics: fixed event vocabulary, no visitor text or email payloads. */
(function (window, document) {
  'use strict';
  if (window.__slbAnalyticsInitialized) return;
  window.__slbAnalyticsInitialized = true;

  var config = window.SLB_ANALYTICS_CONFIG || {};
  var id = config.measurementId;
  // The Vercel production alias serves the same site from the domain root.
  // Exclude previews, the rest of the GitHub account, and other aliases.
  var origin = window.location.origin;
  var prefix;
  if (origin === 'https://seniorlifebusiness.vercel.app') prefix = '/';
  else if (origin === 'https://hockeyto-collab.github.io') prefix = '/slb.github.io/';
  else return;
  var pages = {
    'index.html': 'home', 'education.html': 'education', 'lecture.html': 'lecture',
    'consulting.html': 'consulting', 'publication.html': 'research',
    'magazine.html': 'magazine', 'media.html': 'media', 'contact.html': 'contact',
    'services.html': 'services', 'daily.html': 'daily', 'agetech.html': 'agetech',
    'thought-nadaum-20261226.html': 'research_note'
  };
  var path = window.location.pathname;
  var file = path.slice(prefix.length) || 'index.html';
  var page = allowed(pages, file) ? pages[file] : null;
  if (/^agetech-[0-9]{8}\.html$/.test(file)) page = 'agetech';
  if (/^daily-[0-9]{8}\.html$/.test(file)) page = 'daily_issue';
  if (/^thought-[0-9]+\.html$/.test(file)) page = 'research_note';
  if (config.enabled !== true || typeof id !== 'string' || !/^G-[A-Z0-9]{6,20}$/.test(id)) return;
  if (path.indexOf(prefix) !== 0 || !page) return;
  if (window['ga-disable-' + id] === true) return;

  // A device label set explicitly by the owner, scoped to this browser.
  // This is a reporting label, not an identity or authentication mechanism.
  var ownerDevice = 'none';
  try {
    var storedDevice = window.localStorage.getItem('slb_owner_device');
    if (storedDevice === 'laptop' || storedDevice === 'phone' || storedDevice === 'other') ownerDevice = storedDevice;
  } catch (ignore) { ownerDevice = 'unknown'; }
  var visitorType = ownerDevice === 'unknown' ? 'unknown' : (ownerDevice === 'none' ? 'general' : 'owner');
  // Built-in Pages and screens breakdown, even without GA4 custom definitions.
  var visitGroup = { general: '일반 방문', owner: '내 점검', unknown: '구분 불가' }[visitorType];

  var courses = { ai: true, business: true, lifecare: true, marketing: true, trust: true, lifelog: true };
  var photos = {
    'lecture-classroom.webp': true, 'lecture-university-completion.webp': true,
    'lecture-ceo-forum.png': true,
    'lecture-senior-facility.png': true,
    'lecture-senior-facility-community.webp': true,
    'lecture-business-capacity.webp': true,
    'lecture-50plus-center.png': true,
    'lecture-library-records.webp': true, 'lecture-global-strategy-workshop.webp': true,
    'lecture-press-seminar.webp': true, 'lecture-public-forum.webp': true,
    'lecture-mice-seminar-original.png': true, 'lecture-overseas-stage.webp': true,
    'lecture-overseas-audience.webp': true
  };
  var books = {
    'S000221462190': ['trend2027', 'paper'], 'E000013659307': ['trend2027', 'ebook'],
    'S000214426548': ['trend2025', 'paper'], 'S000219144223': ['trust', 'paper'],
    'E000012575329': ['trust', 'ebook'], 'E000013812468': ['magMarketing', 'ebook'],
    'E000013840191': ['magBusiness', 'ebook'], 'E000013840396': ['magGap1', 'ebook'],
    'S000202631130': ['legacy', 'paper'], 'E000005265034': ['legacy', 'ebook']
  };

  function allowed(map, key) {
    return Object.prototype.hasOwnProperty.call(map, key);
  }
  function url(value) {
    try { return new URL(value, window.location.href); } catch (ignore) { return null; }
  }
  function cleanLocation() {
    // Only the known content-page path; no query values or fragments are collected.
    return window.location.origin + prefix + (page === 'home' ? '' : file);
  }
  function cleanReferrer() {
    var ref = document.referrer && url(document.referrer);
    // The source domain is enough for referral attribution; omit the external path too.
    return ref && /^https?:$/.test(ref.protocol) ? ref.origin + '/' : '';
  }
  function placement(element) {
    if (element.closest('.mobile-menu')) return 'mobile_menu';
    if (element.closest('.site-header')) return 'header';
    if (element.closest('.expert-hero')) return 'hero';
    if (element.closest('.home-inquiry')) return 'closing';
    if (element.closest('.site-footer')) return 'footer';
    if (element.closest('.home-career,.career-proof,.expert-contact-note')) return 'career';
    if (element.closest('.home-course-highlights')) return 'home_courses';
    if (element.closest('.course-overview')) return 'course_overview';
    if (element.closest('.home-lecture-highlights')) return 'home_lectures';
    if (element.closest('.lecture-gallery')) return 'lecture_gallery';
    if (element.closest('.expert-resources')) return 'home_books';
    return 'content';
  }

  try {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    // One config-generated pageview; no additional manual page_view event.
    // Disable Enhanced Measurement's history-change views in the web stream as well.
    window.gtag('config', id, {
      send_page_view: true,
      page_location: cleanLocation(),
      page_referrer: cleanReferrer(),
      page_title: 'SLB | ' + page,
      content_group: visitGroup,
      page_type: page,
      visitor_type: visitorType,
      owner_device: ownerDevice,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    var tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(tag);
  } catch (ignore) { return; }

  function send(name, params) {
    try {
      params.content_group = visitGroup;
      params.page_type = page;
      params.visitor_type = visitorType;
      params.owner_device = ownerDevice;
      params.send_to = id;
      window.gtag('event', name, params);
    } catch (ignore) { /* Analytics must never interrupt links or other page behavior. */ }
  }
  // Count only known briefing entry points. Never send form content or raw query strings.
  if (page === 'agetech') {
    var via = new URLSearchParams(window.location.search).get('via');
    if (via === 'pdf' || via === 'qr' || via === 'share') {
      send('agetech_referral', { placement: via });
    }
  }

  function onClick(event) {
    try {
      var target = event.target;
      if (!target || typeof target.closest !== 'function') return;
      var picture = target.closest('button[data-lightbox-src]');
      if (picture) {
        var image = url(picture.getAttribute('data-lightbox-src'));
        var photo = image && image.pathname.split('/').pop();
        var dialog = document.getElementById('media-lightbox');
        if (image && image.origin === window.location.origin && allowed(photos, photo) && dialog && dialog.open) {
          send('lecture_photo_open', { photo_id: photo.replace(/\.(webp|png)$/, ''), placement: placement(picture) });
        }
        return;
      }
      var link = target.closest('a[href]');
      if (!link) return;
      var destination = url(link.getAttribute('href'));
      if (!destination) return;
      var place = placement(link);
      if (destination.protocol === 'mailto:') {
        send('email_link_click', { placement: place });
        return;
      }
      if (destination.origin === window.location.origin) {
        if (page === 'agetech' && destination.pathname.indexOf(prefix + 'agetech/') === 0 && /\.pdf$/.test(destination.pathname)) {
          send('agetech_pdf_click', { placement: link.hasAttribute('download') ? 'download' : 'open' });
          return;
        }
        if (destination.pathname === prefix + 'contact.html') {
          send('contact_click', { placement: place });
          return;
        }
        var course = destination.hash.replace(/^#course-model-/, '');
        if (destination.pathname === prefix + 'education.html' && allowed(courses, course)) {
          send('course_select', { course_id: course, placement: place });
          return;
        }
        if (link.matches('.card-download') && destination.pathname === prefix + 'assets/choi-hockey-business-card.jpg') {
          send('business_card_download', { placement: place });
        }
        return;
      }
      if (destination.hostname === 'product.kyobobook.co.kr' || destination.hostname === 'ebook-product.kyobobook.co.kr') {
        var productId = destination.pathname.split('/').pop();
        var item = allowed(books, productId) ? books[productId] : null;
        if (item) send('book_purchase_click', { book_id: item[0], book_format: item[1], placement: place });
      }
    } catch (ignore) { /* Do not stop navigation, copy actions, or image expansion. */ }
  }
  // Registered after the page's existing image handler; photo events require an open dialog.
  document.addEventListener('click', onClick);
  document.addEventListener('slb:email-copy-success', function () {
    if (page === 'contact') send('email_copy_success', { placement: 'contact_details' });
  });

  if (page === 'home' && config.homeSectionViews === true && typeof window.IntersectionObserver === 'function') {
    var sections = [
      ['#home-course-highlights', 'courses'],
      ['#home-lecture-highlights', 'lectures'],
      ['.expert-resources', 'books']
    ];
    var seen = {};
    var targets = [];
    var observer = new window.IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting || entry.intersectionRatio < 0.5) return;
        var record = targets.filter(function (target) { return target.node === entry.target; })[0];
        if (!record || seen[record.id]) return;
        seen[record.id] = true;
        send('home_section_view', { section_id: record.id });
        observer.unobserve(entry.target);
      });
    }, { threshold: [0.5] });
    sections.forEach(function (section) {
      var container = document.querySelector(section[0]);
      if (!container) return;
      // A section is reached when its heading is visible, even on long mobile layouts.
      var node = container.querySelector('h2,h3') || container;
      targets.push({ node: node, id: section[1] });
      observer.observe(node);
    });
  }
})(window, document);
