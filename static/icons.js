/* ============================================================================
   Learn AI Asia — Custom Technical SVG Icon System (Swiss / Technical Brutalism)
   Unified geometry: viewBox="0 0 24 24", stroke-width="1.5",
   stroke-linecap="square", stroke-linejoin="miter", zero gradients, zero emojis.
   ============================================================================ */
(function (global) {
  "use strict";

  const ACCENT = "#FF4F00";

  const PATHS = {
    // AI Automation: circuit node graph with #FF4F00 signal terminal
    automation:
      '<rect x="3" y="3" width="6" height="6"/><rect x="15" y="15" width="6" height="6"/><path d="M9 6h6v9M6 9v9h9"/><rect x="16.5" y="4.5" width="3" height="3" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // 3 Min Fast Workflow / Hot: sharp technical lightning zigzag
    fast:
      '<path d="M13 2L4 14h7l-1 8 10-12h-7l0-8z"/><rect x="18" y="3" width="3" height="3" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Prompt Terminal: square brackets [_] with orange cursor block
    prompt:
      '<path d="M3 4h18v16H3z"/><path d="M7 9l3 3-3 3"/><rect x="12" y="14" width="5" height="2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Social Media API (Threads / IG): overlapping sharp rectangles
    social:
      '<rect x="3" y="7" width="12" height="14"/><path d="M9 7V3h12v14h-6"/><rect x="16" y="6" width="2.5" height="2.5" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Data / Analytics / Excel: sharp histogram + baseline
    data:
      '<path d="M3 20h18M6 20v-7h3v7M11 20V8h3v12M16 20v-4h3v4"/><rect x="11" y="4" width="3" height="2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Settings: technical octagonal nut / precision dial
    settings:
      '<polygon points="8,3 16,3 21,8 21,16 16,21 8,21 3,16 3,8"/><rect x="9.5" y="9.5" width="5" height="5"/><rect x="11" y="11" width="2" height="2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // AI 101 Encyclopedia: geometric blueprint folio
    book:
      '<path d="M3 4h8v16H3zM13 4h8v16h-8z"/><path d="M6 8h2M6 12h2M16 8h2M16 12h2"/><rect x="16" y="15" width="2.5" height="2.5" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Custom AI Q&A: precision crosshair reticle
    spark:
      '<path d="M12 2v5M12 17v5M2 12h5M17 12h5"/><rect x="8" y="8" width="8" height="8"/><rect x="10.75" y="10.75" width="2.5" height="2.5" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // 13s Video / YouTube Demo: sharp 16:9 viewport + play triangle
    video:
      '<rect x="2" y="5" width="20" height="14"/><polygon points="10,9 16,12 10,15" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Search: geometric square reticle
    search:
      '<rect x="4" y="4" width="11" height="11"/><path d="M15 15l5 5"/>',

    // Bookmark: sharp notched ribbon
    bookmark:
      '<path d="M6 3h12v18l-6-4-6 4V3z"/>',

    bookmarkFilled:
      '<path d="M6 3h12v18l-6-4-6 4V3z" fill="' + ACCENT + '" stroke="' + ACCENT + '"/>',

    // Lock / Unlock
    lock:
      '<rect x="5" y="10" width="14" height="11"/><path d="M8 10V6h8v4"/><rect x="11" y="14" width="2" height="3" fill="' +
      ACCENT +
      '" stroke="none"/>',

    unlock:
      '<rect x="5" y="10" width="14" height="11"/><path d="M8 10V6h8v1"/><rect x="11" y="14" width="2" height="3" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Bell / Reminder Alert
    bell:
      '<path d="M6 16V9l6-5 6 5v7l2 2H4l2-2zM10 20h4"/><rect x="17" y="4" width="3" height="3" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Upload Screenshot / Image
    upload:
      '<path d="M4 16v4h16v-4M12 15V4M7 9l5-5 5 5"/><rect x="11" y="17" width="2" height="2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Copy
    copy:
      '<rect x="8" y="8" width="12" height="12"/><path d="M16 8V4H4v12h4"/>',

    // Check / Verified
    check:
      '<path d="M4 12l5 5L20 6"/>',

    // Warning / Watch-out Tips
    warning:
      '<polygon points="12,3 22,20 2,20"/><path d="M12 9v5"/><rect x="11" y="16" width="2" height="2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Pro Tier Crest
    pro:
      '<path d="M3 18h18V7l-4.5 4L12 5l-4.5 6L3 7v11z"/><rect x="10.75" y="13.5" width="2.5" height="2.5" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Globe / Traffic
    globe:
      '<rect x="3" y="3" width="18" height="18"/><path d="M3 12h18M12 3v18M7 3v18M17 3v18"/><rect x="10.75" y="10.75" width="2.5" height="2.5" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // User / Member
    user:
      '<rect x="8" y="3" width="8" height="8"/><path d="M4 21v-5h16v5"/>',

    // Mail / Email Digest
    mail:
      '<rect x="3" y="5" width="18" height="14"/><path d="M3 6l9 7 9-7"/>',

    // Clock / 08:00 Schedule
    clock:
      '<rect x="3" y="3" width="18" height="18"/><path d="M12 7v5l4 2"/><rect x="11" y="11" width="2" height="2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Shield / Privacy
    shield:
      '<path d="M12 3l8 3v6c0 5-3.5 7.5-8 9-4.5-1.5-8-4-8-9V6l8-3z"/><rect x="11" y="10" width="2" height="4" fill="' +
      ACCENT +
      '" stroke="none"/>',

    // Metrics: Like / Comment / Share
    up:
      '<path d="M12 19V5M6 11l6-6 6 6"/>',

    comment:
      '<path d="M3 4h18v12H9l-6 4V4z"/>',

    share:
      '<path d="M4 12h15M14 7l5 5-5 5M4 7v10"/>',

    // Navigation & Utility
    grid:
      '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>',

    inbox:
      '<path d="M3 4h18v16H3zM3 14h5l2 3h4l2-3h5"/>',

    users:
      '<rect x="5" y="4" width="6" height="6"/><path d="M2 20v-5h12v5"/><rect x="15" y="6" width="4" height="4"/><path d="M16 15h6v5"/>',

    download:
      '<path d="M4 16v4h16v-4M12 4v11M7 10l5 5 5-5"/>',

    external:
      '<path d="M14 4h6v6M20 4L10 14M18 13v7H4V6h7"/>',

    chevron:
      '<path d="M6 9l6 6 6-6"/>',

    arrowRight:
      '<path d="M4 12h15M13 6l6 6-6 6"/>',

    arrowLeft:
      '<path d="M20 12H5M11 6l-6 6 6 6"/>',

    image:
      '<rect x="3" y="4" width="18" height="16"/><path d="M3 16l5-5 4 4 3-3 6 4"/><rect x="7" y="8" width="2.5" height="2.5" fill="' +
      ACCENT +
      '" stroke="none"/>',

    device:
      '<rect x="6" y="2" width="12" height="20"/><path d="M6 6h12M6 18h12"/><rect x="11" y="19.2" width="2" height="1.2" fill="' +
      ACCENT +
      '" stroke="none"/>',

    iosShare:
      '<path d="M5 11v9h14v-9M12 15V4"/><path d="M8 8l4-4 4 4" stroke="' +
      ACCENT +
      '"/>',

    trash:
      '<path d="M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15"/>',

    plus:
      '<path d="M12 4v16M4 12h16"/>',

    save:
      '<path d="M4 4h13l3 3v13H4V4zM8 4v6h8V4M8 20v-6h8v6"/>',

    close:
      '<path d="M5 5l14 14M19 5L5 19"/>',
  };

  function techIcon(name, size, extraClass) {
    var sz = size || 16;
    var body = PATHS[name] || PATHS.automation;
    var cls = "tech-icon" + (extraClass ? " " + extraClass : "");
    return (
      '<svg class="' +
      cls +
      '" width="' +
      sz +
      '" height="' +
      sz +
      '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">' +
      body +
      "</svg>"
    );
  }

  function hydrateStaticIcons(root) {
    var scope = root || document;
    var nodes = scope.querySelectorAll("[data-icon]");
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      var name = el.getAttribute("data-icon");
      var sz = Number(el.getAttribute("data-size") || 15);
      el.innerHTML = techIcon(name, sz);
    }
  }

  global.TECH_ICONS = PATHS;
  global.techIcon = techIcon;
  global.hydrateStaticIcons = hydrateStaticIcons;
})(window);
