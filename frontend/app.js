/* =====================================================================
   Raff — Architectural Archive Box Frontend Controller
   100% Offline · Real SQLite + MCP + To-Do + Highlights + Quick Capture
   ===================================================================== */

const ICONS = {
  instagram: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="12" r="3.8" stroke="currentColor" stroke-width="1.6"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor"/></svg>`,
  facebook: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M14 20V12.8H16.6L17 9.8H14V8C14 7.1 14.3 6.5 15.5 6.5H17V3.8C16.6 3.7 15.6 3.6 14.6 3.6C12.3 3.6 10.8 5 10.8 7.6V9.8H8.3V12.8H10.8V20H14Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>`,
  youtube: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="5.5" width="18" height="13" rx="3.8" stroke="currentColor" stroke-width="1.6"/><path d="M10.2 9.4L15 12L10.2 14.6V9.4Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>`,
  todo: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4" stroke="currentColor" stroke-width="1.6"/><path d="M8.5 12.2L10.9 14.6L15.8 9.6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  music: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="9" cy="17" r="2.8" stroke="currentColor" stroke-width="1.6"/><circle cx="17.5" cy="15" r="2.5" stroke="currentColor" stroke-width="1.6"/><path d="M11.8 17V6.5L20 5V15" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  collection: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4.5 7.5L12 4L19.5 7.5V16.5L12 20L4.5 16.5V7.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M12 12V20M4.5 7.5L12 12L19.5 7.5" stroke="currentColor" stroke-width="1.5"/></svg>`,
  plus: `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 5V19M5 12H19" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>`,
  arrow: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M19 12H5M11 6L5 12L11 18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  pin: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 21S18 15.4 18 10A6 6 0 1 0 6 10C6 15.4 12 21 12 21Z" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="10" r="2" stroke="currentColor" stroke-width="1.6"/></svg>`,
  wrench: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M14.7 6.3A4.5 4.5 0 0 0 8.5 12.5L4 17L7 20L11.5 15.5A4.5 4.5 0 0 0 17.7 9.3L15 12L12 9L14.7 6.3Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>`,
  clock: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="8.5" stroke="currentColor" stroke-width="1.6"/><path d="M12 7.5V12L15 14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  trash: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 7H20M9 7V5h6v2M7 7l1 12h8l1-12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  refresh: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.3-5.6L20 8.5M20 4v4.5h-4.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  sparkle: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3L14.2 9.8L21 12L14.2 14.2L12 21L9.8 14.2L3 12L9.8 9.8L12 3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>`,
};

const SHADES_LINEN = [
  { bg: "linear-gradient(170deg, #E8D7BF 0%, #DAC2A0 100%)", tab: "#DAC2A0", ink: "#291C14", sub: "#664D38" },
  { bg: "linear-gradient(170deg, #DFC8A8 0%, #CEB08A 100%)", tab: "#CEB08A", ink: "#291C14", sub: "#5C4431" },
  { bg: "linear-gradient(170deg, #D3B58E 0%, #C19D72 100%)", tab: "#C19D72", ink: "#271A12", sub: "#523B29" },
  { bg: "linear-gradient(170deg, #C6A279 0%, #B38A5F 100%)", tab: "#B38A5F", ink: "#24170F", sub: "#473120" },
  { bg: "linear-gradient(170deg, #B58E65 0%, #9F774F 100%)", tab: "#9F774F", ink: "#FFFBF5", sub: "rgba(255,250,242,0.82)" },
  { bg: "linear-gradient(170deg, #A27A53 0%, #8B633F 100%)", tab: "#8B633F", ink: "#FFFBF5", sub: "rgba(255,250,242,0.84)" },
  { bg: "linear-gradient(170deg, #8F6945 0%, #785433 100%)", tab: "#785433", ink: "#FFFBF5", sub: "rgba(255,250,242,0.84)" },
];

const SHADES_SAGE = [
  { bg: "linear-gradient(170deg, #DCE4D8 0%, #C8D4C2 100%)", tab: "#C8D4C2", ink: "#1F2820", sub: "#4C5C4E" },
  { bg: "linear-gradient(170deg, #CDD9C8 0%, #B8C8B2 100%)", tab: "#B8C8B2", ink: "#1F2820", sub: "#445446" },
  { bg: "linear-gradient(170deg, #BCCBB6 0%, #A5B89E 100%)", tab: "#A5B89E", ink: "#1C241D", sub: "#3D4D3F" },
  { bg: "linear-gradient(170deg, #98AE92 0%, #81997B 100%)", tab: "#81997B", ink: "#FAFBF9", sub: "rgba(250,251,249,0.84)" },
  { bg: "linear-gradient(170deg, #7E9679 0%, #688063 100%)", tab: "#688063", ink: "#FAFBF9", sub: "rgba(250,251,249,0.84)" },
  { bg: "linear-gradient(170deg, #657C61 0%, #50664D 100%)", tab: "#50664D", ink: "#FAFBF9", sub: "rgba(250,251,249,0.84)" },
  { bg: "linear-gradient(170deg, #52674F 0%, #3E513C 100%)", tab: "#3E513C", ink: "#FAFBF9", sub: "rgba(250,251,249,0.84)" },
];

const I18N = {
  ar: {
    brand_sub: "رفّ المحفوظات",
    cmd_placeholder: "بحث عميق أو اسأل المساعد...",
    import_btn: "استيراد",
    home_title: "مكتبتك في صندوق واحد هادئ",
    home_sub: "كل منصة منفصلة في فولدرها الخاص. المس الفولدر ليطلع لفوق واضغط لفتحه.",
    readout_default: "مرّر على أي فولدر ليطلع لفوق · اسحب ملف ZIP فوق الفولدر مباشرة · أو اضغط Ctrl+V للصق رابط سريع",
    offline_mcp: "أوفلاين 100% · MCP متصل",
    offline_browser: "أوفلاين 100% · حفظ محلي في المتصفح",
    install_app: "تثبيت",
    sg_browser: "خزنة المتصفح والربط بالديسكتوب",
    browser_vault_desc: "جميع محفوظاتك وملاحظاتك مخزّنة محلياً داخل هذا المتصفح فقط (صفر سحابة، صفر تتبّع). يمكنك تصدير نسخة JSON متوافقة مع نسخة الديسكتوب (Python + MCP).",
    load_demo_title: "تحميل بيانات تجريبية",
    load_demo_sub: "استيراد أمثلة آمنة لتجربة الفولدرات والبحث",
    load_demo_btn: "تحميل",
    desktop_mcp_title: "نسخة الديسكتوب + MCP",
    desktop_mcp_sub: "لربط Claude Code وCodex وتفريغ الصوت أوفلاين",
    open_github: "GitHub ↗",
    clear_vault_title: "مسح خزنة المتصفح",
    clear_vault_sub: "يحذف البيانات المحلية داخل هذا المتصفح فقط",
    clear_vault_btn: "مسح",
    demo_banner_text: "تصفح محلي آمن داخل هذا المتصفح — بياناتك لا تغادر جهازك أبداً.",
    handoff_copy: "نسخ السياق",
    handoff_share: "مشاركة",
    cmd_tab_ai_browser: "ملخص ومساعدة",
    daily_add_todo: "+ للتودو",
    pick_random_btn: "اقترح لي عنصر",
    minutes_short: "د",
    sf_all_title: "كل المحفوظات",
    sf_all_desc: "تصفّح جميع عناصر هذا الفولدر",
    sf_places_title: "الأماكن والخرائط",
    sf_places_desc: "مطاعم وكافيهات بروابط Google Maps",
    sf_tools_title: "الأدوات و GitHub",
    sf_tools_desc: "أدوات ومشاريع مستخرجة تلقائياً",
    sf_planner_title: "خطة المشاهدة",
    sf_planner_desc: "جلسة ذكية من غير المشاهد",
    sf_tab_all: "ALL",
    sf_tab_maps: "MAPS",
    sf_tab_tools: "TOOLS",
    sf_tab_plan: "PLAN",
    back_to_box: "الصندوق",
    new_folder_short: "جديد",
    items_unit: "عنصر",
    all: "الكل",
    unwatched: "غير مشاهد",
    highlighted: "مقتطفات مثبّتة",
    favorites: "المفضلة",
    read_sheet: "قراءة",
    watched_tag: "تمت المشاهدة",
    empty_folder_title: "هذا الفولدر فارغ ومعزول حالياً",
    empty_folder_desc: "لا توجد أي عناصر متسربة من المنصات الأخرى. اسحب ملف الأرشيف هنا أو الصق رابطاً بـ Ctrl+V.",
    import_or_paste: "استيراد أو لصق رابط",
    todo_title: "فولدر تودو — قائمة التنفيذ",
    todo_desc_pre: "مهام مربوطة بأرشيفك ومصادرها الأصلية — متبقي",
    todo_placeholder: "أضف مهمة جديدة أو مكاناً أو أداة...",
    todo_add: "إضافة",
    bucket_all: "الكل",
    bucket_places: "أماكن سأزورها",
    bucket_tools: "أدوات سأجرّبها",
    bucket_watch: "فيديوهات للمشاهدة",
    todo_empty_title: "قائمة التودو فارغة حالياً",
    todo_empty_desc: "أضف مهمة من الأعلى أو افتح أي عنصر من أرشيفك واضغط «إضافة للتودو».",
    maps_open: "خريطة",
    planner_minutes: "دقيقة",
    cmd_tab_search: "بحث عميق",
    cmd_tab_ai: "اسأل المكتبة (MCP)",
    ask_send: "اسأل",
    import_title: "استيراد أرشيف أو لصق روابط",
    import_hint: "يمكنك أيضاً سحب ملف ZIP وإفلاته مباشرة فوق أي فولدر في الصندوق، أو ضغط Ctrl+V في أي مكان للصق رابط سريع.",
    platform_label: "المنصة المستهدفة",
    platform_auto: "تعرف تلقائي (Auto)",
    dropzone_label: "اختر ملف ZIP / JSON / HTML / CSV / PDF",
    upload_submit: "رفع واستيراد الآن",
    urls_label: "أو الصق روابط (رابط في كل سطر)",
    urls_submit: "حفظ الروابط في فولدراتها",
    new_folder_title: "إضافة فولدر جديد للصندوق",
    new_folder_name_label: "اسم الفولدر",
    new_folder_desc_label: "وصف مختصر (اختياري)",
    cancel: "إلغاء",
    create_folder: "إنشاء الفولدر",
    settings_title: "الإعدادات والربط",
    settings_sub: "تخصيص المظهر ومحرك البحث الذكي والنسخ الاحتياطي",
    sg_appearance: "المظهر واللغة",
    sg_ai: "المساعد الذكي والوكلاء",
    sg_data: "البيانات والنسخ الاحتياطي",
    scheme_label: "نظام الإضاءة",
    scheme_system: "النظام",
    scheme_light: "فاتح",
    scheme_dark: "داكن",
    palette_label: "لوحة الألوان الورقية",
    palette_linen: "كتان وبني فاتح",
    palette_sage: "سيج وأوف وايت",
    lang_label: "لغة الواجهة",
    ai_mode_label: "محرك المساعد",
    mode_search: "بحث محلي",
    mode_agent: "وكيل CLI",
    agent_cli_label: "وكيل الـ CLI المفضّل",
    agent_auto: "تلقائي",
    ollama_label: "إعدادات Ollama المحلي",
    ollama_check: "فحص الموديلات",
    export_md: "تصدير Markdown",
    export_md_sub: "ملف منظّم متوافق مع Obsidian وNotion",
    export_json: "تصدير JSON",
    export_json_sub: "نسخة احتياطية كاملة لقاعدة بياناتك",
    reextract_btn: "إعادة استخراج الأماكن والأدوات",
    reextract_sub: "تحديث خرائط Google وروابط الأدوات تلقائياً",
    download_btn: "تنزيل",
    run_btn: "تشغيل",
    save_settings: "حفظ الإعدادات",
    search_in_folder: "فلترة داخل الفولدر...",
  },
  en: {
    brand_sub: "Personal Shelf",
    cmd_placeholder: "Deep search or ask AI assistant...",
    import_btn: "Import",
    home_title: "Your archive, in one calm box.",
    home_sub: "Every platform stays isolated in its own folder. Hover to lift, click to open.",
    readout_default: "Hover any folder to lift it · Drop ZIP/JSON right onto a folder · Press Ctrl+V anywhere to save a link",
    offline_mcp: "100% Offline · MCP Ready",
    offline_browser: "100% Offline · Browser Vault",
    install_app: "Install",
    sg_browser: "Browser Vault & Desktop Sync",
    browser_vault_desc: "All your saves and notes stay privately inside this browser (zero cloud, zero tracking). Export JSON anytime to sync with the Desktop Python + MCP app.",
    load_demo_title: "Load Demo Archive",
    load_demo_sub: "Import safe sample saves to explore folders & search",
    load_demo_btn: "Load",
    desktop_mcp_title: "Desktop + MCP Edition",
    desktop_mcp_sub: "Connect Claude Code / Codex & transcribe audio offline",
    open_github: "GitHub ↗",
    clear_vault_title: "Clear Browser Vault",
    clear_vault_sub: "Deletes local data stored inside this browser only",
    clear_vault_btn: "Clear",
    demo_banner_text: "Private local vault inside this browser — your data never leaves your device.",
    handoff_copy: "Copy Prompt",
    handoff_share: "Share",
    cmd_tab_ai_browser: "Brief & Handoff",
    daily_add_todo: "+ To-Do",
    pick_random_btn: "Pick One",
    minutes_short: "m",
    sf_all_title: "All Saves",
    sf_all_desc: "Browse every item in this folder",
    sf_places_title: "Places & Maps",
    sf_places_desc: "Extracted spots with Google Maps links",
    sf_tools_title: "Tools & GitHub",
    sf_tools_desc: "AI tools & open-source repos found here",
    sf_planner_title: "Watch Plan",
    sf_planner_desc: "Time-boxed unwatched queue",
    sf_tab_all: "ALL",
    sf_tab_maps: "MAPS",
    sf_tab_tools: "TOOLS",
    sf_tab_plan: "PLAN",
    back_to_box: "Archive Box",
    new_folder_short: "New",
    items_unit: "items",
    all: "All",
    unwatched: "Unwatched",
    highlighted: "Pinned Quotes",
    favorites: "Favorites",
    read_sheet: "Read",
    watched_tag: "Watched",
    empty_folder_title: "This folder is empty and isolated",
    empty_folder_desc: "Zero leakage from other platforms. Drop an export file here or press Ctrl+V to capture a link.",
    import_or_paste: "Import or Paste Link",
    todo_title: "To-Do Folder — Action Queue",
    todo_desc_pre: "Linked to your saved items & sources — remaining:",
    todo_placeholder: "Add a task, place to visit, or tool to try...",
    todo_add: "Add",
    bucket_all: "All",
    bucket_places: "Places to Visit",
    bucket_tools: "Tools to Try",
    bucket_watch: "To Watch",
    todo_empty_title: "Your To-Do folder is clear",
    todo_empty_desc: "Add an item above or open any saved card and click 'Add to To-Do'.",
    maps_open: "Maps",
    planner_minutes: "min",
    cmd_tab_search: "Deep Search",
    cmd_tab_ai: "Ask Vault (MCP)",
    ask_send: "Ask",
    import_title: "Import Archive or Paste Links",
    import_hint: "You can also drop a ZIP file directly onto any folder in the box, or press Ctrl+V anywhere to capture a link.",
    platform_label: "Target Platform",
    platform_auto: "Auto Detect",
    dropzone_label: "Choose ZIP / JSON / HTML / CSV / PDF",
    upload_submit: "Upload & Import",
    urls_label: "Or paste URLs (one per line)",
    urls_submit: "Save Links to Folders",
    new_folder_title: "Add New Folder to Box",
    new_folder_name_label: "Folder Name",
    new_folder_desc_label: "Short Description (optional)",
    cancel: "Cancel",
    create_folder: "Create Folder",
    settings_title: "Settings & Bridges",
    settings_sub: "Appearance, local AI engine, and offline backups",
    sg_appearance: "Appearance & Language",
    sg_ai: "AI Assistant & Agents",
    sg_data: "Data & Backups",
    scheme_label: "Color Scheme",
    scheme_system: "System",
    scheme_light: "Light",
    scheme_dark: "Dark",
    palette_label: "Paper Palette",
    palette_linen: "Linen & Brown",
    palette_sage: "Sage & Off-White",
    lang_label: "Interface Language",
    ai_mode_label: "Assistant Engine",
    mode_search: "Local Search",
    mode_agent: "Agent CLI",
    agent_cli_label: "Preferred Coding CLI",
    agent_auto: "Auto",
    ollama_label: "Local Ollama Settings",
    ollama_check: "Check Models",
    export_md: "Export Markdown",
    export_md_sub: "Clean checklist compatible with Obsidian & Notion",
    export_json: "Export JSON",
    export_json_sub: "Full backup of your offline database",
    reextract_btn: "Re-extract Places & Tools",
    reextract_sub: "Refresh Google Maps links and extracted tools",
    download_btn: "Download",
    run_btn: "Run",
    save_settings: "Save Settings",
    search_in_folder: "Filter inside folder...",
  },
};

const state = {
  lang: (localStorage.getItem("raff-lang") || localStorage.getItem("sv-lang")) === "en" ? "en" : "ar",
  palette: (localStorage.getItem("raff-palette") || localStorage.getItem("sv-palette")) === "sage" ? "sage" : "linen",
  scheme: localStorage.getItem("color-scheme") || "system", // system | light | dark
  view: "box", // box | folder | todo
  activeFolderId: null,
  activeCollectionId: null,
  folderSection: "items", // items | places | tools | planner
  folderStats: null,
  subFilter: "all", // all | unwatched | highlighted | favorite | cat:<name>
  folderQuery: "",
  todoTab: "all",
  plannerMinutes: 15,
  cmdMode: "search",
  stats: null,
  collections: [],
  items: [],
  todos: [],
  entities: [],
  planner: null,
  settings: null,
  availableClis: {},
  draftMode: "search",
  draftAgent: "auto",
  draftOllamaUrl: "http://localhost:11434",
  draftOllamaModel: "llama3.1:8b",
  lastAiContext: "",
  sheetAiThreads: new Map(), // itemId -> [{role, content, mode_used, copyable_prompt}]
  sheetAiAgent: "auto",
  sheetAiBusy: false,
};

const stage = document.getElementById("stage");
const toastEl = document.getElementById("toast");

const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.ar[key] || key;

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function formatRichText(text) {
  return esc(text).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
}

function renderAiMarkdown(rawText) {
  const src = String(rawText ?? "");
  const codeBlocks = [];
  const withPlaceholders = src.replace(/```([a-zA-Z0-9_+-]*)\n?([\s\S]*?)```/g, (_m, lang, code) => {
    const idx = codeBlocks.length;
    codeBlocks.push({ lang: (lang || "shell").trim(), code: code.replace(/\n$/, "") });
    return `@@CODEBLOCK_${idx}@@`;
  });

  const formatInline = (line) => {
    const inlineCodes = [];
    let s = line.replace(/`([^`]+)`/g, (_m, code) => {
      const idx = inlineCodes.length;
      inlineCodes.push(`<code class="ai-inline-code">${esc(code)}</code>`);
      return `@@ICODE_${idx}@@`;
    });

    const links = [];
    // Markdown links [label](https://...)
    s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (_m, lbl, url) => {
      const href = safeHref(url);
      if (!href) return esc(lbl);
      const idx = links.length;
      links.push(`<a class="ai-inline-link" href="${href}" target="_blank" rel="noopener noreferrer">${esc(lbl)} ↗</a>`);
      return `@@LINK_${idx}@@`;
    });
    // Bare https://... URLs
    s = s.replace(/(https?:\/\/[^\s<>()]+[^\s<>().,;:!?'"])/g, (url) => {
      const href = safeHref(url);
      if (!href) return esc(url);
      const idx = links.length;
      links.push(`<a class="ai-inline-link" href="${href}" target="_blank" rel="noopener noreferrer">${esc(url)}</a>`);
      return `@@LINK_${idx}@@`;
    });

    s = esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/@@LINK_(\d+)@@/g, (_m, i) => links[Number(i)] || "");
    s = s.replace(/@@ICODE_(\d+)@@/g, (_m, i) => inlineCodes[Number(i)] || "");
    return s;
  };

  const parts = withPlaceholders.split(/(@@CODEBLOCK_\d+@@)/g);
  const copyLbl = state.lang === "en" ? "Copy" : "نسخ";
  return parts
    .map((part) => {
      const cbMatch = part.match(/^@@CODEBLOCK_(\d+)@@$/);
      if (cbMatch) {
        const blk = codeBlocks[Number(cbMatch[1])];
        return `
          <div class="ai-code-wrap">
            <div class="ai-code-head">
              <span>${esc(blk.lang)}</span>
              <button type="button" class="ai-copy-code-btn">${copyLbl}</button>
            </div>
            <pre class="ai-code-pre"><code>${esc(blk.code)}</code></pre>
          </div>
        `;
      }
      const trimmed = part.trim();
      if (!trimmed) return "";
      return trimmed
        .split(/\n{2,}/)
        .map((para) => {
          const lines = para.split("\n");
          const renderedLines = lines.map((ln) => {
            const hMatch = ln.match(/^#{1,4}\s+(.+)$/);
            if (hMatch) {
              return `<h4 class="ai-md-heading" dir="auto">${formatInline(hMatch[1])}</h4>`;
            }
            return formatInline(ln);
          });
          if (renderedLines.length === 1 && renderedLines[0].startsWith("<h4 ")) {
            return renderedLines[0];
          }
          return `<p dir="auto">${renderedLines.join("<br />")}</p>`;
        })
        .join("");
    })
    .join("");
}

function safeHref(url) {
  const raw = String(url ?? "").trim();
  if (/^https?:\/\//i.test(raw)) return esc(raw);
  return "";
}

function smartItemHeadline(item) {
  if (!item) return "";
  const rawTitle = String(item.title || "").trim();
  const isGeneric =
    !rawTitle ||
    /^(video|post|reel|photo)\s+by\s+/i.test(rawTitle) ||
    rawTitle === item.owner_username ||
    rawTitle === item.owner_name;
  if (!isGeneric) return rawTitle;
  const fallback = String(item.summary || item.caption || "").trim();
  if (fallback) return fallback;
  return rawTitle || item.owner_name || item.owner_username || `#${item.id}`;
}

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.hidden = false;
  clearTimeout(window.__raffToast);
  window.__raffToast = setTimeout(() => {
    toastEl.hidden = true;
  }, 2800);
}

function legacyCopy(text) {
  const prev = document.activeElement;
  const field = Object.assign(document.createElement("textarea"), { value: text });
  field.setAttribute("readonly", "");
  field.style.cssText = "position:fixed;inset-block-start:0;opacity:0";
  document.body.append(field);
  field.select();
  try {
    return document.execCommand("copy");
  } finally {
    field.remove();
    prev?.focus?.({ preventScroll: true });
  }
}

async function copyTextWithFeedback(text, btn, okMsg) {
  if (!text) return false;
  let ok = false;
  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
      ok = true;
    } else {
      ok = legacyCopy(text);
    }
  } catch {
    ok = legacyCopy(text);
  }
  if (ok) {
    if (btn) {
      btn.setAttribute("data-copied", "true");
      clearTimeout(btn.__copyTimer);
      btn.__copyTimer = setTimeout(() => btn.removeAttribute("data-copied"), 1800);
    }
    showToast(okMsg || (state.lang === "en" ? "Copied" : "تم النسخ"));
  } else {
    showToast(state.lang === "en" ? "Clipboard blocked" : "تعذر النسخ");
  }
  return ok;
}

function isBrowserMode() {
  return window.RaffAdapter?.mode === "browser";
}

function buildExternalAiUrl(provider, prompt) {
  const enc = encodeURIComponent(prompt.length <= 1800 ? prompt : prompt.slice(0, 1800));
  if (provider === "chatgpt") return `https://chatgpt.com/?q=${enc}`;
  if (provider === "claude") return `https://claude.ai/new?q=${enc}`;
  if (provider === "gemini") return `https://gemini.google.com/app?q=${enc}`;
  return "";
}

async function api(url, opts = {}) {
  if (window.RaffAdapter) {
    return window.RaffAdapter.request(url, opts);
  }
  const res = await fetch(url, opts);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const err = await res.json();
      detail = err.detail || detail;
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}

/* =====================================================================
   Modern Web Guidance: Top-Layer Dialog Exit Fallback + closedBy Fallback
   ===================================================================== */
let _supportsDisplayTransition;
function canTransitionDisplay() {
  if (_supportsDisplayTransition !== undefined) return _supportsDisplayTransition;
  if (!window.CSS?.supports?.("transition-behavior", "allow-discrete") || !document.body) {
    return false;
  }
  const probe = document.createElement("div");
  probe.style.cssText = "transition: display 1s allow-discrete !important; display: block;";
  document.body.appendChild(probe);
  getComputedStyle(probe).display;
  probe.style.display = "none";
  _supportsDisplayTransition = getComputedStyle(probe).display === "block";
  probe.remove();
  return _supportsDisplayTransition;
}

function supportsTopLayerExit() {
  return window.CSS?.supports?.("overlay", "auto") && canTransitionDisplay();
}

async function closeDialogAnimated(dialog) {
  if (!dialog || !dialog.open) return;
  if (!supportsTopLayerExit()) {
    dialog.setAttribute("data-closing", "");
    const animations = dialog.getAnimations({ subtree: true });
    if (animations.length > 0) {
      await Promise.race([
        Promise.allSettled(animations.map((a) => a.finished)),
        new Promise((r) => setTimeout(r, 320)),
      ]);
    }
    if (!dialog.hasAttribute("data-closing")) return;
    dialog.removeAttribute("data-closing");
  }
  dialog.close();
}

function wireNativeDialogs() {
  const dialogs = document.querySelectorAll("dialog.modal-dialog");
  const needsClosedByFallback = !("closedBy" in HTMLDialogElement.prototype);
  const isOutside = (e, dlg) => {
    const r = dlg.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  };

  dialogs.forEach((dlg) => {
    // Always reset returnValue on close (Modern Web Guidance: dialog)
    dlg.addEventListener("close", () => {
      dlg.returnValue = "";
      dlg.removeAttribute("data-closing");
    });

    // Route cancel through animated top-layer helper when exit fallback is needed
    dlg.addEventListener("cancel", (e) => {
      if (!supportsTopLayerExit()) {
        e.preventDefault();
        closeDialogAnimated(dlg);
      }
    });

    // Pointer-down + pointer-up outside fallback for Safari / browsers lacking closedby
    if (needsClosedByFallback && dlg.getAttribute("closedby") === "any") {
      let pressedOutside = false;
      dlg.addEventListener("pointerdown", (e) => {
        pressedOutside = isOutside(e, dlg);
      });
      dlg.addEventListener("pointerup", (e) => {
        if (pressedOutside && isOutside(e, dlg)) closeDialogAnimated(dlg);
      });
    }
  });

  document.querySelectorAll("[data-close-dialog]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const dlg = document.getElementById(btn.dataset.closeDialog);
      if (dlg) closeDialogAnimated(dlg);
    });
  });
}

/* =====================================================================
   Modern Web Guidance: Same-Document View Transition + Focus Routing
   ===================================================================== */
function runViewTransition(updateDomFn, focusHeadingId = "view-heading") {
  const focusHeading = () => {
    const el = document.getElementById(focusHeadingId);
    if (el) el.focus({ preventScroll: true });
  };
  if (!document.startViewTransition) {
    updateDomFn();
    focusHeading();
    return;
  }
  const vt = document.startViewTransition(() => {
    updateDomFn();
  });
  vt.finished.finally(focusHeading);
}

/* =====================================================================
   Modern Web Guidance: Color Scheme (<meta>) + 3 Paper Presets + i18n
   ===================================================================== */
function applyColorScheme(scheme) {
  state.scheme = scheme;
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (scheme === "light" || scheme === "dark") {
    try {
      localStorage.setItem("color-scheme", scheme);
    } catch {}
    if (meta) meta.content = scheme;
  } else {
    try {
      localStorage.removeItem("color-scheme");
    } catch {}
    if (meta) meta.content = "light dark";
  }
  syncThemeControls();
}

function applyPalette(palette) {
  state.palette = palette === "sage" ? "sage" : "linen";
  document.documentElement.dataset.palette = state.palette;
  try {
    localStorage.setItem("raff-palette", state.palette);
  } catch {}
  syncThemeControls();
}

function syncThemeControls() {
  const resolvedDark =
    state.scheme === "dark" ||
    (state.scheme === "system" && window.matchMedia?.("(prefers-color-scheme: dark)").matches);

  document.querySelectorAll("[data-theme-preset]").forEach((btn) => {
    const p = btn.dataset.themePreset;
    const active =
      (p === "espresso" && resolvedDark && state.palette === "linen") ||
      (p === "linen" && !resolvedDark && state.palette === "linen") ||
      (p === "sage" && state.palette === "sage");
    btn.classList.toggle("is-active", active);
  });

  document.querySelectorAll("#scheme-control [data-scheme]").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.scheme === state.scheme);
  });
  document.querySelectorAll("#palette-control [data-palette-btn]").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.paletteBtn === state.palette);
  });
  document.querySelectorAll("#lang-control [data-lang-btn]").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.langBtn === state.lang);
  });
  document.querySelectorAll("#mode-control [data-mode-btn]").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.modeBtn === state.draftMode);
  });
  document.querySelectorAll("#agent-control [data-agent-btn]").forEach((btn) => {
    const key = btn.dataset.agentBtn;
    btn.classList.toggle("is-active", key === state.draftAgent);
    // Show subtle dot if this CLI is detected locally
    const existingDot = btn.querySelector(".cli-dot");
    const isDetected = key !== "auto" && Boolean(state.availableClis?.[key]);
    if (isDetected && !existingDot) {
      const dot = document.createElement("span");
      dot.className = "cli-dot";
      dot.title = "Installed";
      btn.prepend(dot);
    } else if (!isDetected && existingDot) {
      existingDot.remove();
    }
  });
  const agentRow = document.getElementById("agent-picker-row");
  if (agentRow) {
    agentRow.hidden = state.draftMode !== "agent";
  }
  const ollamaRow = document.getElementById("ollama-picker-row");
  if (ollamaRow) {
    ollamaRow.hidden = state.draftMode !== "ollama";
  }
  const detectedList = Object.entries(state.availableClis || {})
    .filter(([, ok]) => Boolean(ok))
    .map(([name]) => name);
  const cliHint = document.getElementById("detected-cli-hint");
  if (cliHint) {
    cliHint.textContent = detectedList.length
      ? `${state.lang === "en" ? "Detected:" : "مثبّت:"} ${detectedList.join(", ")}`
      : "";
  }
}

function applyLanguage() {
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "en" ? "ltr" : "rtl";
  document.getElementById("lang-toggle").textContent = state.lang === "en" ? "عربي" : "EN";
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  const cmdInp = document.getElementById("cmd-input");
  if (cmdInp) {
    cmdInp.placeholder = t("cmd_placeholder");
  }
  const aiTab = document.getElementById("cmd-tab-ai");
  if (aiTab) {
    aiTab.textContent = isBrowserMode() ? t("cmd_tab_ai_browser") : t("cmd_tab_ai");
  }
}

/* =====================================================================
   Folder Registry (Platform Folders + To-Do + Real Custom Collections)
   ===================================================================== */
function getFoldersList() {
  const p = state.stats?.platforms || {};
  const base = [
    {
      id: "instagram",
      kind: "platform",
      platform: "instagram",
      nameAr: "إنستجرام",
      nameEn: "Instagram",
      icon: "instagram",
      count: Number(p.instagram || 0),
      hint: state.lang === "en" ? "Reels & Transcripts" : "ريلز وتفريغ صوتي",
      readoutAr: `إنستجرام · ${p.instagram || 0} محفوظة · ${state.stats?.transcribed_count || 0} تفريغ صوتي`,
      readoutEn: `Instagram · ${p.instagram || 0} saved · ${state.stats?.transcribed_count || 0} transcribed`,
    },
    {
      id: "facebook",
      kind: "platform",
      platform: "facebook",
      nameAr: "فيسبوك",
      nameEn: "Facebook",
      icon: "facebook",
      count: Number(p.facebook || 0),
      hint: state.lang === "en" ? "Drop ZIP / JSON" : "اسحب ملف المحفوظات",
      readoutAr: `فيسبوك · ${p.facebook || 0} عنصر · مساحة معزولة بالكامل عن باقي المنصات`,
      readoutEn: `Facebook · ${p.facebook || 0} items · Fully isolated platform space`,
    },
    {
      id: "youtube",
      kind: "platform",
      platform: "youtube",
      nameAr: "يوتيوب",
      nameEn: "YouTube",
      icon: "youtube",
      count: Number(p.youtube || 0),
      hint: state.lang === "en" ? "Takeout CSV / Links" : "Takeout CSV وروابط",
      readoutAr: `يوتيوب · ${p.youtube || 0} عنصر · يدعم استيراد Google Takeout CSV`,
      readoutEn: `YouTube · ${p.youtube || 0} items · Supports Google Takeout CSV`,
    },
    {
      id: "todo",
      kind: "todo",
      nameAr: "تودو",
      nameEn: "To-Do",
      icon: "todo",
      count: Number(state.stats?.todos_open || 0),
      hint: state.lang === "en" ? "Places · Tools · Watch" : "أماكن · أدوات · مشاهدة",
      readoutAr: `تودو · ${state.stats?.todos_open || 0} مهام مفتوحة من أصل ${state.stats?.todos_total || 0}`,
      readoutEn: `To-Do · ${state.stats?.todos_open || 0} open tasks of ${state.stats?.todos_total || 0}`,
    },
    {
      id: "music",
      kind: "platform",
      platform: "music",
      nameAr: "الموسيقى",
      nameEn: "Music",
      icon: "music",
      count: Number(p.music || 0),
      hint: state.lang === "en" ? "Saved Audio Tracks" : "مقاطع صوتية للريلز",
      readoutAr: `الموسيقى المحفوظة · ${p.music || 0} مقاطع صوتية محفوظة أوفلاين`,
      readoutEn: `Saved Music · ${p.music || 0} offline audio tracks`,
    },
  ];

  // Append user's real SQLite collections as kraft folders inside the same box
  for (const col of state.collections || []) {
    const shortName = col.name.length > 14 ? col.name.slice(0, 14) + "…" : col.name;
    base.push({
      id: `col-${col.id}`,
      kind: "collection",
      collectionId: col.id,
      nameAr: shortName,
      nameEn: shortName,
      fullName: col.name,
      icon: "collection",
      count: Number(col.total_item_count ?? col.item_count ?? 0),
      hint: col.description ? col.description.slice(0, 26) : col.name,
      readoutAr: `${col.name} · ${col.total_item_count ?? col.item_count ?? 0} عنصر${col.description ? " · " + col.description : ""}`,
      readoutEn: `${col.name} · ${col.total_item_count ?? col.item_count ?? 0} items`,
    });
  }
  return base;
}

function getShade(idx) {
  const arr = state.palette === "sage" ? SHADES_SAGE : SHADES_LINEN;
  return arr[idx % arr.length];
}

/* =====================================================================
   Data Loaders (Real FastAPI Endpoints)
   ===================================================================== */
async function refreshMeta() {
  const [stats, colRes, todoRes, healthRes] = await Promise.all([
    api("/api/stats"),
    api("/api/collections"),
    api("/api/todos"),
    api("/api/health").catch(() => null),
  ]);
  state.stats = stats;
  state.collections = colRes.collections || [];
  state.todos = todoRes.todos || [];
  if (healthRes && healthRes.clis) {
    state.availableClis = healthRes.clis;
  }
}

function activeFolderScopeParams() {
  const params = new URLSearchParams();
  if (state.activeCollectionId) {
    params.set("collection_id", String(state.activeCollectionId));
  } else if (state.activeFolderId && state.activeFolderId !== "all") {
    params.set("platform", state.activeFolderId);
  }
  return params;
}

async function loadActiveFolderStats() {
  const params = activeFolderScopeParams();
  const qs = params.toString();
  state.folderStats = await api(qs ? `/api/stats?${qs}` : "/api/stats");
}

async function loadActiveFolderItems() {
  const params = activeFolderScopeParams();
  if (state.subFilter === "unwatched") params.set("watched", "0");
  else if (state.subFilter === "highlighted") params.set("highlighted", "1");
  else if (state.subFilter === "favorite") params.set("favorite", "1");
  else if (state.subFilter.startsWith("cat:")) params.set("category", state.subFilter.slice(4));
  if (state.folderQuery.trim()) params.set("q", state.folderQuery.trim());

  const res = await api(`/api/items?${params.toString()}`);
  state.items = res.items || [];
}

async function loadEntities(entityType) {
  const params = activeFolderScopeParams();
  params.set("entity_type", entityType);
  const res = await api(`/api/entities?${params.toString()}`);
  state.entities = res.entities || [];
}

async function loadPlanner() {
  const params = activeFolderScopeParams();
  params.set("minutes", String(state.plannerMinutes));
  state.planner = await api(`/api/planner?${params.toString()}`);
}

async function reloadActiveFolderData() {
  if (state.view !== "folder") return;
  await loadActiveFolderStats();
  const fs = state.folderStats || {};
  // If an auto-generated sub-folder became empty after a mutation, fall back to all items
  if (state.folderSection === "places" && Number(fs.places_total || 0) === 0) {
    state.folderSection = "items";
  } else if (state.folderSection === "tools" && Number(fs.tools_total || 0) === 0) {
    state.folderSection = "items";
  } else if (state.folderSection === "planner" && Number(fs.watchable_unwatched_count || 0) === 0) {
    state.folderSection = "items";
  }

  if (state.folderSection === "places") {
    await loadEntities("place");
  } else if (state.folderSection === "tools") {
    await loadEntities("tool");
  } else if (state.folderSection === "planner") {
    await loadPlanner();
  } else {
    await loadActiveFolderItems();
  }
}

/* =====================================================================
   View Renderers
   ===================================================================== */
function renderDockedTabs(activeId) {
  const folders = getFoldersList();
  return `
    <nav class="dock-strip" aria-label="Folders">
      <button id="back-to-box" type="button" class="dock-back-btn">
        ${ICONS.arrow}
        <span>${t("back_to_box")}</span>
      </button>
      <span class="dock-divider" aria-hidden="true"></span>
      ${folders
        .map((f) => {
          const active = f.id === activeId;
          const lbl = state.lang === "en" ? f.nameEn : f.nameAr;
          return `
            <button type="button" data-dock-folder="${esc(f.id)}" class="dock-tab ${active ? "is-active" : ""}" title="${esc(f.fullName || lbl)}">
              <span dir="auto">${esc(lbl)}</span>
              <span class="dock-count">${f.count}</span>
            </button>
          `;
        })
        .join("")}
    </nav>
  `;
}

function renderHomeBox() {
  const folders = getFoldersList();
  const totalItems = Number(state.stats?.global_total || 0);

  stage.innerHTML = `
    <div class="home-wrap">
      <div class="home-intro">
        <h1 id="view-heading" tabindex="-1" class="home-title view-heading">${esc(t("home_title"))}</h1>
        <p class="home-subtitle">${esc(t("home_sub"))}</p>
      </div>

      <section class="archive-stage" aria-label="Raff Archive Box">
        <div class="archive-box-body">
          <div class="folders-rack" id="folders-rack">
            ${folders
              .map((f, idx) => {
                const sh = getShade(idx);
                const lbl = state.lang === "en" ? f.nameEn : f.nameAr;
                return `
                  <button
                    type="button"
                    class="box-folder"
                    data-box-folder="${esc(f.id)}"
                    data-drop-platform="${esc(f.platform || "")}"
                    title="${esc(f.fullName || lbl)}"
                  >
                    <div class="box-folder-tab" style="background: ${sh.tab}; color: ${sh.ink};">
                      <span class="box-folder-tab-name" dir="auto">${esc(lbl)}</span>
                      <span class="box-folder-tab-count">${f.count}</span>
                    </div>
                    <div class="box-folder-sheet sheet-back" aria-hidden="true"></div>
                    <div class="box-folder-sheet sheet-mid" aria-hidden="true"></div>
                    <div class="box-folder-sheet sheet-front" aria-hidden="true">
                      <div class="sheet-hint-title" dir="auto">${esc(f.hint)}</div>
                      <div class="sheet-hint-sub" dir="auto">${f.count} ${esc(t("items_unit"))}</div>
                      <div class="sheet-line"></div>
                      <div class="sheet-line short"></div>
                    </div>
                    <div class="box-folder-face" style="background: ${sh.bg}; color: ${sh.ink};">
                      <div class="folder-face-top">
                        <span>${ICONS[f.icon] || ICONS.collection}</span>
                        <span class="folder-code">${String(idx + 1).padStart(2, "0")}</span>
                      </div>
                      <div>
                        <div class="folder-face-title" dir="auto">${esc(lbl)}</div>
                        <div class="folder-face-sub" style="color: ${sh.sub};">${f.count} ${esc(t("items_unit"))}</div>
                      </div>
                    </div>
                  </button>
                `;
              })
              .join("")}

            <button type="button" id="add-folder-tab" class="box-folder box-folder-add" title="${esc(t("new_folder_title"))}">
              <div class="box-folder-face">
                ${ICONS.plus}
                <span class="folder-face-title" style="font-size: 11.5px;">${esc(t("new_folder_short"))}</span>
              </div>
            </button>
          </div>

          <div class="archive-front-wall">
            <div class="wall-status">
              <span class="status-dot" aria-hidden="true"></span>
              <span>${esc(isBrowserMode() ? t("offline_browser") : t("offline_mcp"))}</span>
            </div>
            <div class="box-plaque">
              <span>RAFF</span>
              <span style="opacity:0.45">|</span>
              <span style="font-family: var(--font-mono)">${totalItems}</span>
            </div>
            <div class="wall-meta">${String(folders.length).padStart(2, "0")} FOLDERS</div>
          </div>
        </div>

        <div id="hover-readout" class="hover-readout">${esc(t("readout_default"))}</div>
        ${
          isBrowserMode() && totalItems === 0
            ? `
              <div class="demo-banner">
                <div class="demo-banner-copy">${esc(t("demo_banner_text"))}</div>
                <div class="demo-banner-actions">
                  <button type="button" id="home-load-demo-btn" class="btn-secondary btn-sm">${esc(t("load_demo_title"))}</button>
                </div>
              </div>
            `
            : ""
        }
      </section>
    </div>
  `;

  const readoutEl = document.getElementById("hover-readout");
  const defaultReadout = t("readout_default");

  stage.querySelectorAll("[data-box-folder]").forEach((btn) => {
    const f = folders.find((x) => x.id === btn.dataset.boxFolder);
    btn.addEventListener("mouseenter", () => {
      if (readoutEl && f) readoutEl.textContent = state.lang === "en" ? f.readoutEn : f.readoutAr;
    });
    btn.addEventListener("mouseleave", () => {
      if (readoutEl) readoutEl.textContent = defaultReadout;
    });
    btn.addEventListener("click", () => openFolderById(btn.dataset.boxFolder));

    // Real Drop-to-Folder file upload!
    if (f && f.kind === "platform") {
      btn.addEventListener("dragover", (e) => {
        e.preventDefault();
        btn.classList.add("is-drop-target");
        if (readoutEl) {
          readoutEl.textContent =
            state.lang === "en"
              ? `Drop file to import directly into ${f.nameEn}`
              : `أفلت الملف الآن للاستيراد مباشرة في فولدر ${f.nameAr}`;
        }
      });
      btn.addEventListener("dragleave", () => {
        btn.classList.remove("is-drop-target");
      });
      btn.addEventListener("drop", async (e) => {
        e.preventDefault();
        btn.classList.remove("is-drop-target");
        const file = e.dataTransfer?.files?.[0];
        if (!file) return;
        await uploadFileToPlatform(file, f.platform);
      });
    }
  });

  document.getElementById("add-folder-tab")?.addEventListener("click", () => {
    document.getElementById("new-folder-dialog").showModal();
  });

  document.getElementById("home-load-demo-btn")?.addEventListener("click", async () => {
    try {
      const res = await window.RaffAdapter.loadDemoData();
      await refreshMeta();
      renderCurrentView();
      showToast(
        state.lang === "en"
          ? `Loaded +${res.imported} demo items`
          : `تم تحميل ${res.imported} عناصر تجريبية`
      );
    } catch (err) {
      showToast(err.message);
    }
  });
}

function renderItemCard(it) {
  const title = smartItemHeadline(it);
  const isTitleFromSummary = title === String(it.summary || "").trim();
  const summary = isTitleFromSummary
    ? it.caption && it.caption !== title
      ? it.caption
      : ""
    : it.summary || it.caption || (it.status === "unavailable" ? "تعذّر الوصول للمحتوى" : "");
  const author = it.owner_username ? `@${it.owner_username}` : it.owner_name || it.platform;
  const entsCount = (it.entities || []).length;

  return `
    <button type="button" class="ed-card" data-open-item="${it.id}">
      <div style="display:flex;flex-direction:column;gap:8px;width:100%;">
        <div class="ed-card-top">
          <span class="ed-cat">
            ${it.highlighted ? `<span class="highlight-dot" title="Pinned Quote"></span>` : ""}
            <span>${esc(it.category || "عام")}</span>
          </span>
          <span class="ed-author" dir="ltr">${esc(author)} · #${it.id}</span>
        </div>
        <h3 class="ed-title" dir="auto">${esc(title)}</h3>
        ${summary ? `<p class="ed-summary" dir="auto">${esc(summary)}</p>` : ""}
      </div>
      <div class="ed-card-foot" style="width:100%;">
        <span>
          ${it.watched ? `${esc(t("watched_tag"))} · ` : ""}${entsCount ? `${entsCount} ${state.lang === "en" ? "extracted" : "مستخرج"}` : esc(it.item_type || it.platform)}
        </span>
        <span class="ed-open-label">
          <span>${esc(t("read_sheet"))}</span>
          ${ICONS.arrow}
        </span>
      </div>
    </button>
  `;
}

function buildAutoSubFolders(f) {
  const fs = state.folderStats || {};
  const totalInFolder = Number(fs.total_items ?? f.count ?? 0);
  const placesCount = Number(fs.places_total || 0);
  const toolsCount = Number(fs.tools_total || 0);
  const watchableCount = Number(fs.watchable_unwatched_count || 0);

  const generated = [];
  if (placesCount > 0) {
    generated.push({
      id: "places",
      tabCode: t("sf_tab_maps"),
      icon: "pin",
      title: t("sf_places_title"),
      desc: t("sf_places_desc"),
      badge: String(placesCount),
    });
  }
  if (toolsCount > 0) {
    generated.push({
      id: "tools",
      tabCode: t("sf_tab_tools"),
      icon: "wrench",
      title: t("sf_tools_title"),
      desc: t("sf_tools_desc"),
      badge: String(toolsCount),
    });
  }
  if (watchableCount > 0) {
    generated.push({
      id: "planner",
      tabCode: t("sf_tab_plan"),
      icon: "clock",
      title: t("sf_planner_title"),
      desc: `${watchableCount} ${t("unwatched")}`,
      badge: `15–60 ${t("minutes_short")}`,
    });
  }

  // Show the shelf ONLY when this folder actually has auto-generated sub-folders
  if (generated.length === 0) return [];

  return [
    {
      id: "items",
      tabCode: t("sf_tab_all"),
      icon: f.icon || "collection",
      title: t("sf_all_title"),
      desc: t("sf_all_desc"),
      badge: String(totalInFolder),
    },
    ...generated,
  ];
}

function renderFolderSubShelf(subFolders) {
  if (!subFolders.length) return "";
  return `
    <section class="subfolders-shelf" aria-label="Auto-generated Sub-folders">
      ${subFolders
        .map((sf, idx) => {
          const active = state.folderSection === sf.id;
          return `
            <button
              type="button"
              class="sub-folder ${active ? "is-active" : ""}"
              data-folder-section="${esc(sf.id)}"
              data-sf-tone="${idx % 4}"
              aria-pressed="${active ? "true" : "false"}"
            >
              <div class="sub-folder-tab">
                <span>${esc(sf.tabCode)}</span>
                <span class="sub-folder-tab-code">${String(idx + 1).padStart(2, "0")}</span>
              </div>
              <div class="sub-folder-sheet" aria-hidden="true">
                <div class="sub-folder-sheet-line"></div>
                <div class="sub-folder-sheet-line short"></div>
              </div>
              <div class="sub-folder-face">
                <div class="sub-folder-head-row">
                  <span class="sub-folder-icon">${ICONS[sf.icon] || ICONS.collection}</span>
                  <span class="sub-folder-count-pill">
                    ${active ? `<span class="sub-folder-active-dot" aria-hidden="true"></span>` : ""}
                    <span>${esc(sf.badge)}</span>
                  </span>
                </div>
                <div>
                  <div class="sub-folder-title">${esc(sf.title)}</div>
                  <div class="sub-folder-desc">${esc(sf.desc)}</div>
                </div>
              </div>
            </button>
          `;
        })
        .join("")}
    </section>
  `;
}

function renderFolderEntitiesBody() {
  const doneCount = (state.entities || []).filter((e) => e.completed).length;
  return `
    <div class="sub-view-bar">
      <div class="sub-view-meta">
        ${state.entities.length} ${esc(t("items_unit"))}${
          doneCount > 0 ? ` · ${doneCount} ${state.lang === "en" ? "done" : "مكتمل"}` : ""
        }
      </div>
    </div>
    ${
      state.entities.length === 0
        ? `<div class="empty-box"><p class="empty-desc">${esc(t("empty_folder_title"))}</p></div>`
        : `
          <div class="list-paper">
            ${state.entities
              .map(
                (ent) => `
                <div class="list-row">
                  <div class="list-row-left">
                    <input type="checkbox" class="list-check" data-ent-done="${ent.id}" ${ent.completed ? "checked" : ""} aria-label="${esc(ent.name)}" />
                    <div style="min-width:0;">
                      <div class="list-row-title ${ent.completed ? "is-done" : ""}" dir="auto">${esc(ent.name)}</div>
                      ${ent.subtitle ? `<div class="list-row-sub" dir="auto">${esc(ent.subtitle)}</div>` : ""}
                    </div>
                  </div>
                  <div class="list-row-right">
                    <button type="button" class="text-link-btn" data-ent-todo="${ent.id}">${esc(t("daily_add_todo"))}</button>
                    ${
                      safeHref(ent.maps_url)
                        ? `<a href="${safeHref(ent.maps_url)}" target="_blank" rel="noopener noreferrer" class="tag-pill" style="text-decoration:none;">${esc(t("maps_open"))}</a>`
                        : ""
                    }
                    <button type="button" class="text-link-btn muted" data-ent-item="${ent.item_id}">#${ent.item_id}</button>
                  </div>
                </div>
              `
              )
              .join("")}
          </div>
        `
    }
  `;
}

function renderFolderPlannerBody() {
  const plan = state.planner || { items: [], estimated_minutes: 0, count: 0 };
  return `
    <div class="sub-view-bar">
      <div class="sub-view-meta">${plan.count} ${esc(t("items_unit"))} · ~${plan.estimated_minutes} ${esc(t("planner_minutes"))}</div>
      <div class="segmented-control">
        ${[15, 30, 60]
          .map(
            (m) => `
            <button type="button" class="seg-btn ${state.plannerMinutes === m ? "is-active" : ""}" data-plan-min="${m}">${m} ${esc(t("planner_minutes"))}</button>
          `
          )
          .join("")}
      </div>
    </div>
    ${
      (plan.items || []).length === 0
        ? `<div class="empty-box"><p class="empty-desc">${esc(t("empty_folder_title"))}</p></div>`
        : `<div class="cards-grid">${(plan.items || []).map(renderItemCard).join("")}</div>`
    }
  `;
}

function renderFolderView() {
  const folders = getFoldersList();
  const activeKey = state.activeCollectionId ? `col-${state.activeCollectionId}` : state.activeFolderId;
  const f = folders.find((x) => x.id === activeKey) || folders[0];
  const titleText = f.fullName || (state.lang === "en" ? f.nameEn : f.nameAr);
  const totalInFolder = Number(state.folderStats?.total_items ?? f.count ?? state.items.length);
  const subFolders = buildAutoSubFolders(f);

  // Build top categories present in current folder (from folderStats so they stay stable across filters)
  const topCats = (state.folderStats?.categories || [])
    .filter((c) => c.category)
    .slice(0, 4)
    .map((c) => c.category);

  let sectionBodyHtml = "";
  if (state.folderSection === "places" || state.folderSection === "tools") {
    sectionBodyHtml = renderFolderEntitiesBody();
  } else if (state.folderSection === "planner") {
    sectionBodyHtml = renderFolderPlannerBody();
  } else {
    sectionBodyHtml = `
      <div class="filter-bar">
        <div class="chips-row">
          ${[
            ["all", t("all")],
            ["unwatched", t("unwatched")],
            ["highlighted", t("highlighted")],
            ["favorite", t("favorites")],
          ]
            .map(
              ([k, lbl]) => `
              <button type="button" class="filter-chip ${state.subFilter === k ? "is-active" : ""}" data-subfilter="${k}">${esc(lbl)}</button>
            `
            )
            .join("")}
          ${topCats
            .map((cat) => {
              const key = `cat:${cat}`;
              return `<button type="button" class="filter-chip ${state.subFilter === key ? "is-active" : ""}" data-subfilter="${esc(key)}">${esc(cat)}</button>`;
            })
            .join("")}
        </div>
        <input id="folder-inline-search" type="search" class="inline-search" value="${esc(state.folderQuery)}" placeholder="${esc(t("search_in_folder"))}" />
      </div>

      ${
        state.items.length === 0
          ? `
            <div class="empty-box">
              <div class="empty-icon-box">${ICONS[f.icon] || ICONS.collection}</div>
              <h2 class="empty-title">${esc(t("empty_folder_title"))}</h2>
              <p class="empty-desc">${esc(t("empty_folder_desc"))}</p>
              <button type="button" id="empty-import-btn" class="btn-accent">${esc(t("import_or_paste"))}</button>
            </div>
          `
          : `<div class="cards-grid">${state.items.map(renderItemCard).join("")}</div>`
      }
    `;
  }

  stage.innerHTML = `
    <div>
      ${renderDockedTabs(activeKey)}

      <div class="folder-head">
        <div>
          <div class="folder-title-row">
            <span style="color:var(--ink-2)">${ICONS[f.icon] || ICONS.collection}</span>
            <h1 id="view-heading" tabindex="-1" class="folder-title view-heading">${esc(titleText)}</h1>
            <span class="count-badge">${totalInFolder}</span>
          </div>
          <p class="folder-desc">${esc(state.lang === "en" ? f.readoutEn : f.readoutAr)}</p>
        </div>

        <div class="folder-head-actions">
          ${
            totalInFolder > 0
              ? `<button type="button" id="folder-pick-btn" class="btn-secondary btn-sm">${ICONS.refresh}<span>${esc(t("pick_random_btn"))}</span></button>`
              : ""
          }
          ${
            f.kind === "collection"
              ? `<button type="button" id="delete-col-btn" class="btn-ghost btn-danger-ghost btn-sm">${ICONS.trash}<span>${state.lang === "en" ? "Delete Folder" : "حذف الفولدر"}</span></button>`
              : ""
          }
        </div>
      </div>

      ${renderFolderSubShelf(subFolders)}
      ${sectionBodyHtml}
    </div>
  `;

  bindDockedTabs();

  // Auto-generated paper sub-folders switching
  stage.querySelectorAll("[data-folder-section]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const next = btn.dataset.folderSection;
      if (!next || next === state.folderSection) return;
      state.folderSection = next;
      if (next === "places") {
        await loadEntities("place");
      } else if (next === "tools") {
        await loadEntities("tool");
      } else if (next === "planner") {
        await loadPlanner();
      } else {
        await loadActiveFolderItems();
      }
      renderCurrentView();
    });
  });

  // Random item pick scoped strictly to this folder
  document.getElementById("folder-pick-btn")?.addEventListener("click", async () => {
    try {
      const params = activeFolderScopeParams();
      const qs = params.toString();
      const picked = await api(qs ? `/api/surprise?${qs}` : "/api/surprise");
      if (picked && picked.id) openItemSheet(picked.id);
    } catch {
      showToast(state.lang === "en" ? "No items to pick from" : "لا توجد عناصر متاحة للاقتراح");
    }
  });

  stage.querySelectorAll("[data-subfilter]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      state.subFilter = btn.dataset.subfilter;
      await loadActiveFolderItems();
      renderCurrentView();
    });
  });

  const inlineSearch = document.getElementById("folder-inline-search");
  if (inlineSearch) {
    let timer;
    inlineSearch.addEventListener("input", (e) => {
      state.folderQuery = e.target.value;
      clearTimeout(timer);
      timer = setTimeout(async () => {
        await loadActiveFolderItems();
        renderCurrentView();
        const fresh = document.getElementById("folder-inline-search");
        if (fresh) {
          fresh.focus();
          fresh.setSelectionRange(fresh.value.length, fresh.value.length);
        }
      }, 220);
    });
  }

  // Entities actions (Places & Tools sub-folders)
  stage.querySelectorAll("[data-ent-done]").forEach((cb) => {
    cb.addEventListener("change", async () => {
      await api(`/api/entities/${cb.dataset.entDone}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ completed: cb.checked }),
      });
      await Promise.all([
        loadEntities(state.folderSection === "places" ? "place" : "tool"),
        loadActiveFolderStats(),
        refreshMeta(),
      ]);
      renderCurrentView();
    });
  });

  stage.querySelectorAll("[data-ent-todo]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ent = state.entities.find((x) => x.id === Number(btn.dataset.entTodo));
      if (!ent) return;
      await api("/api/todos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: ent.name,
          bucket: ent.entity_type === "place" ? "places" : "tools",
          item_id: ent.item_id,
          entity_id: ent.id,
          url: ent.maps_url || ent.location_or_url || "",
          ref_label: `#${ent.item_id}`,
        }),
      });
      await refreshMeta();
      renderCurrentView();
      showToast(state.lang === "en" ? "Added to To-Do folder" : "أُضيف إلى فولدر التودو");
    });
  });

  stage.querySelectorAll("[data-ent-item]").forEach((btn) => {
    btn.addEventListener("click", () => openItemSheet(Number(btn.dataset.entItem)));
  });

  // Watch planner minutes switcher (inside Planner sub-folder)
  stage.querySelectorAll("[data-plan-min]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      state.plannerMinutes = Number(btn.dataset.planMin);
      await loadPlanner();
      renderCurrentView();
    });
  });

  stage.querySelectorAll("[data-open-item]").forEach((card) => {
    card.addEventListener("click", () => openItemSheet(Number(card.dataset.openItem)));
  });

  document.getElementById("empty-import-btn")?.addEventListener("click", () => {
    const sel = document.getElementById("upload-platform");
    if (sel && f.platform) sel.value = f.platform;
    document.getElementById("import-dialog").showModal();
  });

  document.getElementById("delete-col-btn")?.addEventListener("click", async () => {
    if (!state.activeCollectionId) return;
    await api(`/api/collections/${state.activeCollectionId}`, { method: "DELETE" });
    showToast(state.lang === "en" ? "Folder deleted" : "تم حذف الفولدر");
    state.activeCollectionId = null;
    state.folderStats = null;
    state.folderSection = "items";
    state.view = "box";
    await refreshMeta();
    runViewTransition(renderCurrentView);
  });
}

function renderTodoView() {
  const filtered = state.todos.filter((td) => state.todoTab === "all" || td.bucket === state.todoTab);
  const openCount = state.todos.filter((td) => !td.done).length;
  const bucketLabels = {
    places: t("bucket_places"),
    tools: t("bucket_tools"),
    watch: t("bucket_watch"),
  };

  stage.innerHTML = `
    <div>
      ${renderDockedTabs("todo")}

      <div class="folder-head">
        <div>
          <div class="folder-title-row">
            <span style="color:var(--ink-2)">${ICONS.todo}</span>
            <h1 id="view-heading" tabindex="-1" class="folder-title view-heading">${esc(t("todo_title"))}</h1>
            <span class="count-badge">${openCount}</span>
          </div>
          <p class="folder-desc">${esc(t("todo_desc_pre"))} ${openCount}</p>
        </div>

        <div class="chips-row">
          ${[
            ["all", t("bucket_all")],
            ["places", t("bucket_places")],
            ["tools", t("bucket_tools")],
            ["watch", t("bucket_watch")],
          ]
            .map(
              ([k, lbl]) => `
              <button type="button" class="filter-chip ${state.todoTab === k ? "is-active" : ""}" data-todo-tab="${k}">${esc(lbl)}</button>
            `
            )
            .join("")}
        </div>
      </div>

      <form id="todo-add-form" class="todo-add-form">
        <input id="todo-new-input" type="text" class="input-field" required placeholder="${esc(t("todo_placeholder"))}" />
        <button type="submit" class="btn-accent">${esc(t("todo_add"))}</button>
      </form>

      ${
        filtered.length === 0
          ? `
            <div class="empty-box">
              <div class="empty-icon-box">${ICONS.todo}</div>
              <h2 class="empty-title">${esc(t("todo_empty_title"))}</h2>
              <p class="empty-desc">${esc(t("todo_empty_desc"))}</p>
            </div>
          `
          : `
            <div class="list-paper">
              ${filtered
                .map(
                  (td) => `
                  <div class="list-row">
                    <div class="list-row-left">
                      <input type="checkbox" class="list-check" data-toggle-todo="${td.id}" ${td.done ? "checked" : ""} aria-label="${esc(td.title)}" />
                      <div style="min-width:0;">
                        <div class="list-row-title ${td.done ? "is-done" : ""}" dir="auto">${esc(td.title)}</div>
                        ${
                          safeHref(td.url)
                            ? `<div class="list-row-sub"><a href="${safeHref(td.url)}" target="_blank" rel="noopener noreferrer" style="color:var(--ink-2)">${esc(td.url.slice(0, 58))}</a></div>`
                            : ""
                        }
                      </div>
                    </div>
                    <div class="list-row-right">
                      <span class="tag-pill">${esc(bucketLabels[td.bucket] || td.bucket)}</span>
                      ${
                        td.item_id
                          ? `<button type="button" class="text-link-btn" data-todo-open-item="${td.item_id}">#${td.item_id}</button>`
                          : td.ref_label
                            ? `<span class="mono-ref">${esc(td.ref_label)}</span>`
                            : ""
                      }
                      <button type="button" class="btn-ghost btn-sm" data-delete-todo="${td.id}" aria-label="Delete">${ICONS.trash}</button>
                    </div>
                  </div>
                `
                )
                .join("")}
            </div>
          `
      }
    </div>
  `;

  bindDockedTabs();

  stage.querySelectorAll("[data-todo-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.todoTab = btn.dataset.todoTab;
      renderCurrentView();
    });
  });

  document.getElementById("todo-add-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const inp = document.getElementById("todo-new-input");
    const title = inp.value.trim();
    if (!title) return;
    const bucket = state.todoTab === "all" ? "watch" : state.todoTab;
    await api("/api/todos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, bucket }),
    });
    inp.value = "";
    await refreshMeta();
    renderCurrentView();
  });

  stage.querySelectorAll("[data-toggle-todo]").forEach((cb) => {
    cb.addEventListener("change", async () => {
      await api(`/api/todos/${cb.dataset.toggleTodo}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ done: cb.checked }),
      });
      await refreshMeta();
      renderCurrentView();
    });
  });

  stage.querySelectorAll("[data-delete-todo]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/todos/${btn.dataset.deleteTodo}`, { method: "DELETE" });
      await refreshMeta();
      renderCurrentView();
    });
  });

  stage.querySelectorAll("[data-todo-open-item]").forEach((btn) => {
    btn.addEventListener("click", () => openItemSheet(Number(btn.dataset.todoOpenItem)));
  });
}

function bindDockedTabs() {
  document.getElementById("back-to-box")?.addEventListener("click", () => {
    state.view = "box";
    state.activeFolderId = null;
    state.activeCollectionId = null;
    state.folderStats = null;
    state.folderSection = "items";
    runViewTransition(renderCurrentView);
  });

  stage.querySelectorAll("[data-dock-folder]").forEach((btn) => {
    btn.addEventListener("click", () => openFolderById(btn.dataset.dockFolder));
  });
}

async function openFolderById(id) {
  const folders = getFoldersList();
  const f = folders.find((x) => x.id === id);
  if (!f) return;

  if (f.kind === "todo") {
    state.view = "todo";
    state.activeFolderId = "todo";
    state.activeCollectionId = null;
    state.folderStats = null;
    state.folderSection = "items";
    await refreshMeta();
    runViewTransition(renderCurrentView);
    return;
  }

  state.view = "folder";
  state.folderSection = "items";
  state.subFilter = "all";
  state.folderQuery = "";
  if (f.kind === "collection") {
    state.activeCollectionId = f.collectionId;
    state.activeFolderId = null;
  } else {
    state.activeCollectionId = null;
    state.activeFolderId = f.platform;
  }
  await Promise.all([loadActiveFolderStats(), loadActiveFolderItems()]);
  runViewTransition(renderCurrentView);
}

function renderCurrentView() {
  if (state.view === "box") renderHomeBox();
  else if (state.view === "folder") renderFolderView();
  else if (state.view === "todo") renderTodoView();
}

/* =====================================================================
   In-Card AI Assistant (Ask Claude / Codex / Ollama Directly on a Video)
   ===================================================================== */
function renderSheetAiThreadHtml(itemId) {
  const isEn = state.lang === "en";
  const thread = state.sheetAiThreads.get(itemId) || [];
  if (!thread.length && !state.sheetAiBusy) return "";

  const turnsHtml = thread
    .map((turn, idx) => {
      if (turn.role === "user") {
        return `<div class="sheet-ai-turn-user" dir="auto">${esc(turn.content)}</div>`;
      }
      const modeLbl = turn.mode_used || "ai";
      return `
        <div class="sheet-ai-turn-bot">
          <div class="sheet-ai-bot-meta">
            <span>${esc(isEn ? "AI Reply" : "رد المساعد")}</span>
            <span class="mono-ref" dir="ltr">${esc(modeLbl)}</span>
          </div>
          <div class="sheet-ai-bot-body">${renderAiMarkdown(turn.content)}</div>
          <div class="sheet-ai-bot-actions">
            <button type="button" class="text-link-btn" data-ai-save-note="${idx}">${esc(isEn ? "+ Save to Notes" : "+ حفظ في الملاحظات")}</button>
            <button type="button" class="text-link-btn muted" data-ai-copy-reply="${idx}">${esc(isEn ? "Copy Reply" : "نسخ الإجابة")}</button>
            ${
              turn.mode_used === "local_fallback" && turn.copyable_prompt
                ? `<button type="button" class="text-link-btn muted" data-ai-copy-prompt="${idx}">${esc(isEn ? "Copy Prompt" : "نسخ الأمر لـ ChatGPT")}</button>`
                : ""
            }
          </div>
        </div>
      `;
    })
    .join("");

  const loadingHtml = state.sheetAiBusy
    ? `
      <div class="sheet-ai-loading">
        <span class="sheet-ai-spinner" aria-hidden="true"></span>
        <span>${esc(
          isEn
            ? "Asking local AI agent about this item..."
            : "جارٍ تحليل الفيديو وسؤال الوكيل المحلي..."
        )}</span>
      </div>
    `
    : "";

  return turnsHtml + loadingHtml;
}

function renderSheetAiBox(item) {
  const isEn = state.lang === "en";
  const browserMode = isBrowserMode();
  const clis = state.availableClis || {};
  const agentOpts = [
    { val: "auto", label: isEn ? "Auto (Best CLI)" : "تلقائي (أفضل وكيل)" },
    { val: "codex", label: `Codex${clis.codex ? "" : isEn ? " (not found)" : " (غير مثبّت)"}` },
    { val: "claude", label: `Claude${clis.claude ? "" : isEn ? " (not found)" : " (غير مثبّت)"}` },
    { val: "ollama", label: `Ollama${clis.ollama ? "" : isEn ? " (local)" : " (محلي)"}` },
  ];

  const quickPrompts = isEn
    ? [
        "Explain the library/tool mentioned here in detail and get its official link",
        "Give me the exact install and usage commands",
        "Summarize the key practical takeaways",
      ]
    : [
        "اعرفلي بالتفصيل إيه هي المكتبة أو الأداة اللي بيتكلم عليها وهات اللينك الرسمي بتاعها",
        "هات أوامر التثبيت والاستخدام العملية خطوة بخطوة",
        "لخّص أهم الخطوات والنصائح العملية من الفيديو",
      ];

  const handoffBarHtml = browserMode
    ? `
      <div class="ai-handoff-row" aria-label="Send to external AI">
        <button type="button" class="ai-handoff-btn is-primary" data-handoff-ai="chatgpt">ChatGPT ↗</button>
        <button type="button" class="ai-handoff-btn" data-handoff-ai="claude">Claude ↗</button>
        <button type="button" class="ai-handoff-btn" data-handoff-ai="gemini">Gemini ↗</button>
        <button type="button" class="ai-handoff-btn" data-handoff-ai="copy">${esc(t("handoff_copy"))}</button>
        ${typeof navigator.share === "function" ? `<button type="button" class="ai-handoff-btn" data-handoff-ai="share">${esc(t("handoff_share"))}</button>` : ""}
      </div>
    `
    : "";

  return `
    <section class="sheet-ai-box" aria-label="Ask AI about this item">
      <div class="sheet-ai-head">
        <div class="sheet-ai-title-wrap">
          <span class="sheet-ai-icon-badge" aria-hidden="true">${ICONS.sparkle}</span>
          <div>
            <div class="sheet-ai-title">
              <span>${esc(isEn ? "AI Assistant for This Video" : "مساعد الذكاء الاصطناعي لهذا الفيديو")}</span>
              <span class="sheet-ai-pill">AI</span>
            </div>
            <div class="sheet-ai-sub">${esc(
              browserMode
                ? isEn
                  ? "Local brief + 1-tap handoff to ChatGPT, Claude, or Gemini"
                  : "ملخص فوري محلي + إرسال بضغطة واحدة إلى ChatGPT أو Claude أو Gemini"
                : isEn
                  ? "Reads full transcript & tools — ask, get links, and copy install commands"
                  : "يقرأ التفريغ الكامل والأدوات — اسأله، هات الروابط، وانسخ أوامر التثبيت"
            )}</div>
          </div>
        </div>
        ${
          browserMode
            ? `<span class="pwa-mode-pill">${esc(isEn ? "AI Handoff" : "إرسال ذكي")}</span>`
            : `<select id="sheet-ai-agent" class="sheet-ai-agent-select" aria-label="AI Agent">
                ${agentOpts
                  .map(
                    (o) => `<option value="${o.val}" ${state.sheetAiAgent === o.val ? "selected" : ""}>${esc(o.label)}</option>`
                  )
                  .join("")}
              </select>`
        }
      </div>

      <div class="sheet-ai-prompts">
        ${quickPrompts
          .map((q) => `<button type="button" class="sheet-ai-chip" data-sheet-ai-quick="${esc(q)}">${esc(q)}</button>`)
          .join("")}
      </div>

      <form id="sheet-ai-form" class="sheet-ai-form">
        <input
          id="sheet-ai-input"
          type="text"
          class="sheet-ai-input"
          dir="auto"
          placeholder="${esc(
            isEn
              ? "Ask about this video, its links, or commands..."
              : "اسأل عن هذا الفيديو أو اطلب الرابط وأوامر التثبيت..."
          )}"
          ${state.sheetAiBusy ? "disabled" : ""}
        />
        <button id="sheet-ai-send" type="submit" class="btn-accent sheet-ai-send-btn" ${state.sheetAiBusy ? "disabled" : ""}>
          ${ICONS.sparkle}
          <span>${esc(isEn ? "Ask AI" : "اسأل AI")}</span>
        </button>
      </form>

      ${handoffBarHtml}

      <div id="sheet-ai-thread" class="sheet-ai-thread">${renderSheetAiThreadHtml(item.id)}</div>
    </section>
  `;
}

function wireSheetAiBox(item) {
  const agentSel = document.getElementById("sheet-ai-agent");
  const form = document.getElementById("sheet-ai-form");
  const input = document.getElementById("sheet-ai-input");
  const sendBtn = document.getElementById("sheet-ai-send");
  const threadEl = document.getElementById("sheet-ai-thread");

  const bindThreadActions = () => {
    if (!threadEl) return;
    const thread = state.sheetAiThreads.get(item.id) || [];

    threadEl.querySelectorAll(".ai-copy-code-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const code = btn.closest(".ai-code-wrap")?.querySelector("pre")?.textContent || "";
        copyTextWithFeedback(code, btn, state.lang === "en" ? "Command copied" : "تم نسخ الكود");
      });
    });

    threadEl.querySelectorAll("[data-ai-copy-reply]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const turn = thread[Number(btn.dataset.aiCopyReply)];
        if (!turn) return;
        copyTextWithFeedback(turn.content, btn, state.lang === "en" ? "Reply copied" : "تم نسخ الإجابة");
      });
    });

    threadEl.querySelectorAll("[data-ai-copy-prompt]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const turn = thread[Number(btn.dataset.aiCopyPrompt)];
        if (!turn?.copyable_prompt) return;
        copyTextWithFeedback(
          turn.copyable_prompt,
          btn,
          state.lang === "en" ? "Copied prompt for Claude/Codex" : "تم نسخ الأمر لـ Claude / Codex"
        );
      });
    });

    threadEl.querySelectorAll("[data-ai-save-note]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const turn = thread[Number(btn.dataset.aiSaveNote)];
        if (!turn) return;
        const noteBox = document.getElementById("sheet-note-input");
        const existing = (noteBox?.value || item.personal_notes || "").trim();
        const combined = existing ? `${existing}\n\n---\n${turn.content}` : turn.content;
        await api(`/api/items/${item.id}`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ personal_notes: combined }),
        });
        item.personal_notes = combined;
        if (noteBox) noteBox.value = combined;
        showToast(state.lang === "en" ? "Saved AI reply into notes" : "تم حفظ إجابة المساعد في ملاحظاتك");
      });
    });
  };

  const refreshThreadDom = () => {
    if (!threadEl) return;
    threadEl.innerHTML = renderSheetAiThreadHtml(item.id);
    bindThreadActions();
    threadEl.scrollTop = threadEl.scrollHeight;
  };

  bindThreadActions();

  agentSel?.addEventListener("change", () => {
    state.sheetAiAgent = agentSel.value;
  });

  const submitQuestion = async (rawQ) => {
    const q = rawQ.trim();
    if (!q || state.sheetAiBusy) return;

    const thread = state.sheetAiThreads.get(item.id) || [];
    const historyPayload = thread.slice(-6).map((m) => ({ role: m.role, content: m.content }));
    thread.push({ role: "user", content: q });
    state.sheetAiThreads.set(item.id, thread);

    state.sheetAiBusy = true;
    if (input) {
      input.value = "";
      input.disabled = true;
    }
    if (sendBtn) sendBtn.disabled = true;
    refreshThreadDom();

    try {
      const res = await api(`/api/items/${item.id}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: q,
          agent: state.sheetAiAgent,
          history: historyPayload,
          lang: state.lang,
        }),
      });
      thread.push({
        role: "assistant",
        content: res.answer || "",
        mode_used: res.mode_used || "ai",
        copyable_prompt: res.copyable_agent_prompt || "",
      });
      state.sheetAiThreads.set(item.id, thread);
    } catch (err) {
      thread.push({
        role: "assistant",
        content: `${state.lang === "en" ? "Error:" : "تعذّر الطلب:"} ${err.message}`,
        mode_used: "error",
      });
      state.sheetAiThreads.set(item.id, thread);
    } finally {
      state.sheetAiBusy = false;
      if (input) {
        input.disabled = false;
        input.focus();
      }
      if (sendBtn) sendBtn.disabled = false;
      refreshThreadDom();
    }
  };

  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    submitQuestion(input?.value || "");
  });

  document.querySelectorAll("[data-sheet-ai-quick]").forEach((chip) => {
    chip.addEventListener("click", () => {
      submitQuestion(chip.dataset.sheetAiQuick || "");
    });
  });

  document.querySelectorAll("[data-handoff-ai]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = btn.dataset.handoffAi;
      const defaultQ =
        state.lang === "en"
          ? "Summarize this saved post, explain any tools/places mentioned, and give official links."
          : "لخّص هذا المنشور المحفوظ واشرح الأدوات أو الأماكن المذكورة فيه مع روابطها الرسمية.";
      const typed = input?.value?.trim() || defaultQ;
      const prompt = window.RaffAdapter.buildAiHandoffPrompt(item, typed, state.lang);

      if (target === "copy") {
        await copyTextWithFeedback(
          prompt,
          btn,
          state.lang === "en" ? "Context copied — paste into any AI" : "تم نسخ السياق — الصقه في أي برنامج ذكاء اصطناعي"
        );
        return;
      }
      if (target === "share") {
        if (navigator.share) {
          try {
            await navigator.share({ title: item.title || "Raff", text: prompt });
          } catch {}
        }
        return;
      }
      const aiUrl = buildExternalAiUrl(target, prompt);
      if (aiUrl) {
        await copyTextWithFeedback(
          prompt,
          btn,
          state.lang === "en" ? `Copied backup & opening ${target}` : `تم نسخ السياق وفتح ${target}`
        );
        window.open(aiUrl, "_blank", "noopener,noreferrer");
      }
    });
  });
}

/* =====================================================================
   Slide-Over Reading Sheet (Highlights, Notes, Collections, Offline Media)
   ===================================================================== */
async function openItemSheet(itemId) {
  const item = await api(`/api/items/${itemId}`);

  const title = item.title || item.owner_name || item.owner_username || `#${item.id}`;
  const author = item.owner_username ? `@${item.owner_username}` : item.owner_name || item.platform;
  document.getElementById("sheet-meta-badge").textContent = `${item.category || "عام"} · ${author} · #${item.id}`;

  const body = document.getElementById("sheet-body");
  const quoteText = item.highlight_text || item.transcript || item.caption || "";
  const mediaFile = item.local_media_path ? item.local_media_path.split(/[\\/]/).pop() : "";

  body.innerHTML = `
    <h1 id="sheet-title" class="sheet-title" dir="auto">${esc(title)}</h1>

    ${
      mediaFile
        ? `<video controls preload="metadata" style="width:100%;border-radius:14px;max-height:240px;background:#000" src="/media/${encodeURIComponent(mediaFile)}"></video>`
        : ""
    }

    ${item.summary ? `<p style="margin:0;font-size:14px;line-height:1.7;color:var(--ink-2)" dir="auto">${esc(item.summary)}</p>` : ""}

    ${
      quoteText
        ? `
          <div class="sheet-block ${item.highlighted ? "is-highlighted" : ""}">
            <div class="sheet-block-head">
              <span>${item.transcript ? (state.lang === "en" ? "Transcript" : "من التفريغ الصوتي") : (state.lang === "en" ? "Caption" : "النص المرفق")}</span>
              <button type="button" id="sheet-highlight-btn" class="filter-chip ${item.highlighted ? "is-active" : ""}">
                ${item.highlighted ? (state.lang === "en" ? "Pinned Quote" : "مقتطف مثبّت") : (state.lang === "en" ? "Pin Quote" : "تثبيت كمقتطف")}
              </button>
            </div>
            <p class="sheet-transcript" dir="auto">${esc(quoteText)}</p>
          </div>
        `
        : ""
    }

    ${
      (item.entities || []).length > 0
        ? `
          <div class="chips-row">
            ${item.entities
              .map((e) => {
                const href = safeHref(e.maps_url || e.location_or_url);
                return href
                  ? `<a class="tag-pill" style="text-decoration:none" href="${href}" target="_blank" rel="noopener noreferrer">${esc(e.name)} ↗</a>`
                  : `<span class="tag-pill">${esc(e.name)}</span>`;
              })
              .join("")}
          </div>
        `
        : ""
    }

    <div class="chips-row">
      <label class="filter-chip" style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;">
        <input id="sheet-watched-cb" type="checkbox" ${item.watched ? "checked" : ""} />
        <span>${esc(t("watched_tag"))}</span>
      </label>
      <label class="filter-chip" style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;">
        <input id="sheet-fav-cb" type="checkbox" ${item.favorite ? "checked" : ""} />
        <span>${esc(t("favorites"))}</span>
      </label>
      ${
        safeHref(item.url)
          ? `<a href="${safeHref(item.url)}" target="_blank" rel="noopener noreferrer" class="filter-chip" style="text-decoration:none;">${state.lang === "en" ? "Original Link ↗" : "الرابط الأصلي ↗"}</a>`
          : ""
      }
      ${
        !isBrowserMode() && item.platform !== "music" && !mediaFile && safeHref(item.url)
          ? `<button type="button" id="sheet-queue-offline-btn" class="filter-chip">${state.lang === "en" ? "Download & Transcribe Offline" : "تحميل وتفريغ أوفلاين"}</button>`
          : ""
      }
    </div>

    ${
      (item.collections || []).length > 0
        ? `
          <div class="chips-row">
            ${item.collections
              .map(
                (c) => `
                <span class="tag-pill" style="display:inline-flex;align-items:center;gap:6px;">
                  <span dir="auto">${esc(c.name)}</span>
                  <button type="button" class="chip-remove-btn" data-remove-col="${c.id}" title="${state.lang === "en" ? "Remove from folder" : "إزالة من الفولدر"}" aria-label="Remove">×</button>
                </span>
              `
              )
              .join("")}
          </div>
        `
        : ""
    }

    ${
      state.collections.length > 0
        ? `
          <div class="field-row">
            <label for="sheet-col-select" class="field-label">${state.lang === "en" ? "Add to Custom Folder" : "إضافة إلى فولدر مخصص"}</label>
            <div style="display:flex;gap:8px;">
              <select id="sheet-col-select" class="input-field">
                ${state.collections.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join("")}
              </select>
              <button type="button" id="sheet-col-add-btn" class="btn-secondary">${state.lang === "en" ? "Add" : "إضافة"}</button>
            </div>
          </div>
        `
        : ""
    }

    ${renderSheetAiBox(item)}

    <div class="field-row">
      <label for="sheet-note-input" class="field-label">${state.lang === "en" ? "Personal Note (Saved Locally)" : "ملاحظتك الشخصية (تُحفظ محلياً)"}</label>
      <textarea id="sheet-note-input" rows="3" class="input-field" dir="auto" placeholder="${state.lang === "en" ? "Write a quick note..." : "اكتب ملاحظة سريعة..."}">${esc(item.personal_notes || "")}</textarea>
    </div>
  `;

  const footer = document.getElementById("sheet-footer");
  footer.innerHTML = `
    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
      <button type="button" id="sheet-add-todo-btn" class="btn-accent btn-sm">${state.lang === "en" ? "+ To-Do" : "+ للتودو"}</button>
      <button type="button" id="sheet-save-note-btn" class="btn-secondary btn-sm">${state.lang === "en" ? "Save Note" : "حفظ الملاحظة"}</button>
    </div>
    <button type="button" id="sheet-delete-btn" class="btn-ghost btn-danger-ghost btn-sm" title="Delete">${ICONS.trash}</button>
  `;

  wireSheetAiBox(item);

  document.getElementById("sheet-highlight-btn")?.addEventListener("click", async () => {
    const nextVal = !item.highlighted;
    const selectedText = window.getSelection()?.toString()?.trim() || "";
    await api(`/api/items/${item.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        highlighted: nextVal,
        highlight_text: nextVal && selectedText ? selectedText : item.highlight_text || "",
      }),
    });
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
    openItemSheet(item.id);
    showToast(nextVal ? (state.lang === "en" ? "Quote pinned" : "تم تثبيت المقتطف") : (state.lang === "en" ? "Quote unpinned" : "أُزيل التثبيت"));
  });

  document.getElementById("sheet-watched-cb")?.addEventListener("change", async (e) => {
    await api(`/api/items/${item.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ watched: e.target.checked }),
    });
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
  });

  document.getElementById("sheet-fav-cb")?.addEventListener("change", async (e) => {
    await api(`/api/items/${item.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ favorite: e.target.checked }),
    });
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
  });

  document.getElementById("sheet-queue-offline-btn")?.addEventListener("click", async () => {
    try {
      await api(`/api/items/${item.id}/queue`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: "transcribe_and_download" }),
      });
      showToast(state.lang === "en" ? "Queued for offline download & transcription" : "أُضيف لطابور التحميل والتفريغ الأوفلاين");
    } catch (err) {
      showToast(err.message);
    }
  });

  body.querySelectorAll("[data-remove-col]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const colId = Number(btn.dataset.removeCol);
      await api(`/api/collections/${colId}/items/${item.id}`, { method: "DELETE" });
      await refreshMeta();
      if (state.view === "folder") await reloadActiveFolderData();
      renderCurrentView();
      openItemSheet(item.id);
      showToast(state.lang === "en" ? "Removed from folder" : "أُزيل العنصر من الفولدر");
    });
  });

  document.getElementById("sheet-col-add-btn")?.addEventListener("click", async () => {
    const colId = Number(document.getElementById("sheet-col-select").value);
    if (!colId) return;
    await api(`/api/collections/${colId}/items`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ item_ids: [item.id] }),
    });
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
    openItemSheet(item.id);
    showToast(state.lang === "en" ? "Added to folder" : "أُضيف إلى الفولدر");
  });

  document.getElementById("sheet-save-note-btn")?.addEventListener("click", async () => {
    const note = document.getElementById("sheet-note-input").value;
    await api(`/api/items/${item.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ personal_notes: note }),
    });
    showToast(state.lang === "en" ? "Note saved locally" : "تم حفظ الملاحظة محلياً");
  });

  document.getElementById("sheet-add-todo-btn")?.addEventListener("click", async () => {
    await addItemToTodo(item);
  });

  document.getElementById("sheet-delete-btn")?.addEventListener("click", async () => {
    await api(`/api/items/${item.id}`, { method: "DELETE" });
    await closeDialogAnimated(document.getElementById("sheet-dialog"));
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
    showToast(state.lang === "en" ? "Item removed" : "تم حذف العنصر");
  });

  const dlg = document.getElementById("sheet-dialog");
  if (!dlg.open) dlg.showModal();
}

async function addItemToTodo(item) {
  const hasPlace = (item.entities || []).some((e) => e.entity_type === "place");
  const hasTool = (item.entities || []).some((e) => e.entity_type === "tool");
  const bucket = hasPlace ? "places" : hasTool ? "tools" : "watch";
  const title = item.title || item.summary?.slice(0, 75) || `#${item.id}`;
  await api("/api/todos", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title,
      bucket,
      item_id: item.id,
      url: item.url || "",
      ref_label: `#${item.id}`,
    }),
  });
  await refreshMeta();
  renderCurrentView();
  showToast(state.lang === "en" ? "Added to To-Do folder" : "أُضيف إلى فولدر التودو");
}

/* =====================================================================
   Unified Command & AI/MCP Palette (Ctrl+K or /)
   ===================================================================== */
function openCommandPalette(mode = "search") {
  state.cmdMode = mode;
  syncCmdModeUi();
  const dlg = document.getElementById("cmd-dialog");
  if (!dlg.open) dlg.showModal();
  const inp = document.getElementById("cmd-input");
  inp.focus();
  if (mode === "search") runCmdSearch();
  else renderCmdAiHint();
}

function syncCmdModeUi() {
  document.getElementById("cmd-tab-search").classList.toggle("is-active", state.cmdMode === "search");
  document.getElementById("cmd-tab-ai").classList.toggle("is-active", state.cmdMode === "ai");
  document.getElementById("cmd-ask-btn").hidden = state.cmdMode !== "ai";
}

async function runCmdSearch() {
  const q = document.getElementById("cmd-input").value.trim();
  const box = document.getElementById("cmd-results");
  if (!q) {
    box.innerHTML = `<div class="dialog-hint" style="text-align:center;padding:18px 8px;">${esc(
      state.lang === "en"
        ? "Type keywords (e.g. 'motion', 'Remotion', 'cafe') to deep-search transcripts."
        : "اكتب كلمة بحث (مثل: موشن، Remotion، كافيه) للبحث العميق داخل التفريغ الصوتي."
    )}</div>`;
    return;
  }
  const res = await api(`/api/items?q=${encodeURIComponent(q)}&limit=12`);
  const hits = res.items || [];
  if (hits.length === 0) {
    box.innerHTML = `<div class="dialog-hint" style="text-align:center;padding:18px 8px;">${state.lang === "en" ? "No matching items found." : "لا توجد نتائج مطابقة."}</div>`;
    return;
  }
  box.innerHTML = hits
    .map((it) => {
      const title = it.title || it.owner_name || it.owner_username || `#${it.id}`;
      const snippet = it.match_snippet || it.summary || it.caption || "";
      return `
        <button type="button" class="cmd-hit" data-cmd-open="${it.id}">
          <div class="cmd-hit-top">
            <span class="cmd-hit-title" dir="auto">${esc(title)}</span>
            <span class="mono-ref">#${it.id} · ${esc(it.platform)}</span>
          </div>
          <div class="cmd-hit-snippet" dir="auto">${esc(snippet.slice(0, 160))}</div>
        </button>
      `;
    })
    .join("");

  box.querySelectorAll("[data-cmd-open]").forEach((b) => {
    b.addEventListener("click", async () => {
      await closeDialogAnimated(document.getElementById("cmd-dialog"));
      openItemSheet(Number(b.dataset.cmdOpen));
    });
  });
}

function renderCmdAiHint() {
  const box = document.getElementById("cmd-results");
  box.innerHTML = `
    <div class="ai-answer-box">
      <div class="sheet-block-head">
        <span>${state.lang === "en" ? "Raff Local AI & MCP Assistant" : "مساعد رفّ المحلي (MCP)"}</span>
        <span class="tag-pill">0$ API</span>
      </div>
      <div class="chips-row">
        <button type="button" class="filter-chip" data-sample-q="${state.lang === "en" ? "Best breakfast spots in Dahab" : "أفضل أماكن فطار في دهب"}">${state.lang === "en" ? "Best breakfast in Dahab" : "أفضل فطار في دهب"}</button>
        <button type="button" class="filter-chip" data-sample-q="${state.lang === "en" ? "Motion graphics AI tools" : "أفضل أدوات الموشن جرافيك والذكاء الاصطناعي"}">${state.lang === "en" ? "Motion graphics AI tools" : "أدوات الموشن جرافيك"}</button>
      </div>
    </div>
  `;
  box.querySelectorAll("[data-sample-q]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("cmd-input").value = btn.dataset.sampleQ;
      runCmdAiAsk();
    });
  });
}

async function runCmdAiAsk() {
  const q = document.getElementById("cmd-input").value.trim();
  if (!q) return;
  const box = document.getElementById("cmd-results");
  box.innerHTML = `<div class="dialog-hint" style="text-align:center;padding:20px;">${state.lang === "en" ? "Searching transcripts & synthesizing answer..." : "جارٍ فحص التفريغ الصوتي وتجميع الإجابة..."}</div>`;

  try {
    const res = await api("/api/assistant/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: q,
        lang: state.lang,
        platform: state.view === "folder" && state.activeFolderId ? state.activeFolderId : "all",
      }),
    });
    state.lastAiContext = res.copyable_agent_prompt || res.answer || "";
    const citations = res.citations || [];
    const entities = res.entities || [];
    const engineLabel = res.mode_used || "Raff Assistant";

    box.innerHTML = `
      <div class="ai-answer-box">
        <div class="sheet-block-head">
          <span>${esc(engineLabel)}</span>
          <button type="button" id="cmd-copy-ctx" class="btn-secondary btn-sm">${state.lang === "en" ? "Copy Context for Agent" : "نسخ السياق لوكيلك"}</button>
        </div>
        <p class="ai-answer-text" dir="auto">${formatRichText(res.answer || "")}</p>
        ${
          citations.length
            ? `
              <div class="chips-row">
                ${citations
                  .slice(0, 6)
                  .map(
                    (s) => `<button type="button" class="filter-chip" data-cmd-open="${s.id}">#${s.id} · ${esc((s.title || s.owner_username || s.owner_name || "").slice(0, 26))}</button>`
                  )
                  .join("")}
              </div>
            `
            : ""
        }
        ${
          entities.length
            ? `
              <div class="chips-row">
                ${entities
                  .slice(0, 5)
                  .map((e) => {
                    const href = safeHref(e.maps_url || e.location_or_url);
                    return href
                      ? `<a class="tag-pill" style="text-decoration:none" href="${href}" target="_blank" rel="noopener noreferrer">${esc(e.name)} ↗</a>`
                      : `<span class="tag-pill">${esc(e.name)}</span>`;
                  })
                  .join("")}
              </div>
            `
            : ""
        }
      </div>
    `;

    document.getElementById("cmd-copy-ctx")?.addEventListener("click", (ev) => {
      copyTextWithFeedback(
        state.lastAiContext,
        ev.currentTarget,
        state.lang === "en" ? "Context copied for Claude / Codex / Antigravity" : "تم نسخ السياق جاهزاً لوكيلك الذكي"
      );
    });

    box.querySelectorAll("[data-cmd-open]").forEach((b) => {
      b.addEventListener("click", async () => {
        await closeDialogAnimated(document.getElementById("cmd-dialog"));
        openItemSheet(Number(b.dataset.cmdOpen));
      });
    });
  } catch (err) {
    box.innerHTML = `<div class="status-banner">${esc(err.message)}</div>`;
  }
}

/* =====================================================================
   Upload & Quick Capture (Ctrl+V anywhere + Drop-to-Folder)
   ===================================================================== */
async function uploadFileToPlatform(file, platform = "auto", resBox = null) {
  const fd = new FormData();
  fd.append("file", file);
  fd.append("platform", platform);
  try {
    const res = await api("/api/ingest/upload", { method: "POST", body: fd });
    const msg =
      res.warning_ar || res.warning_en
        ? state.lang === "en"
          ? res.warning_en || res.warning_ar
          : res.warning_ar || res.warning_en
        : state.lang === "en"
          ? `Imported (${res.format}): +${res.imported} new, ${res.updated} updated, ${res.skipped} skipped.`
          : `تم الاستيراد (${res.format}): أُضيف ${res.imported} جديد، حُدّث ${res.updated}، وتُخطي ${res.skipped}.`;
    if (resBox) {
      resBox.textContent = msg;
      resBox.hidden = false;
    }
    showToast(msg);
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
  } catch (err) {
    showToast(err.message);
  }
}

async function captureUrlsText(text, platform = "auto") {
  const res = await api("/api/ingest/urls", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, platform }),
  });
  await refreshMeta();
  if (state.view === "folder") await reloadActiveFolderData();
  renderCurrentView();
  return res;
}

/* =====================================================================
   Settings Dialog Wiring
   ===================================================================== */
async function refreshOllamaModels() {
  const urlVal = document.getElementById("setting-ollama-url")?.value?.trim() || state.draftOllamaUrl;
  const hint = document.getElementById("ollama-status-hint");
  const dl = document.getElementById("ollama-models-list");
  if (hint) hint.textContent = state.lang === "en" ? "Checking Ollama..." : "جارٍ فحص Ollama...";
  try {
    const res = await api(`/api/settings/ollama-models?url=${encodeURIComponent(urlVal)}`);
    if (res.reachable) {
      const models = res.models || [];
      if (dl) dl.innerHTML = models.map((m) => `<option value="${esc(m)}"></option>`).join("");
      if (hint) {
        hint.textContent = models.length
          ? `${state.lang === "en" ? "Available models:" : "الموديلات المتاحة:"} ${models.slice(0, 5).join(", ")}`
          : state.lang === "en"
            ? "Connected (no local models pulled yet)"
            : "متصل (لا توجد موديلات محمّلة بعد)";
      }
    } else if (hint) {
      hint.textContent = state.lang === "en" ? "Ollama server not reachable on this URL" : "خادم Ollama غير متصل على هذا العنوان";
    }
  } catch {
    if (hint) hint.textContent = state.lang === "en" ? "Ollama check failed" : "تعذر فحص Ollama";
  }
}

async function openSettingsModal() {
  const browserMode = isBrowserMode();
  const serverAiSec = document.getElementById("settings-server-ai");
  const browserSec = document.getElementById("settings-browser-info");
  const persistBadge = document.getElementById("pwa-persist-badge");
  const saveBtn = document.getElementById("save-settings-btn");

  if (serverAiSec) serverAiSec.hidden = browserMode;
  if (browserSec) browserSec.hidden = !browserMode;
  if (saveBtn) saveBtn.hidden = browserMode;
  if (persistBadge) {
    persistBadge.textContent = window.RaffAdapter?.isPersistent ? "Persistent IDB" : "IndexedDB";
  }

  const data = await api("/api/settings");
  state.settings = data.settings || {};
  state.availableClis = data.available_clis || {};
  state.draftMode = state.settings.ai_mode || "search";
  state.draftAgent = state.settings.agent_cli || "auto";
  state.draftOllamaUrl = state.settings.ollama_url || "http://localhost:11434";
  state.draftOllamaModel = state.settings.ollama_model || "llama3.1:8b";
  document.getElementById("setting-ollama-url").value = state.draftOllamaUrl;
  document.getElementById("setting-ollama-model").value = state.draftOllamaModel;
  syncThemeControls();
  document.getElementById("settings-dialog").showModal();
  if (!browserMode && state.draftMode === "ollama") refreshOllamaModels();
}

/* =====================================================================
   Bootstrap & Event Wiring
   ===================================================================== */
async function init() {
  if (window.RaffAdapter) {
    await window.RaffAdapter.init();
  }

  // Register offline Service Worker in browser/PWA mode
  if (isBrowserMode() && "serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }

  // Standard cross-browser install prompt (no volatile navigator.install)
  let deferredInstallPrompt = null;
  const installBtn = document.getElementById("install-pwa-btn");
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;
    if (installBtn) installBtn.hidden = false;
  });
  installBtn?.addEventListener("click", async () => {
    if (!deferredInstallPrompt) return;
    deferredInstallPrompt.prompt();
    try {
      await deferredInstallPrompt.userChoice;
    } catch {}
    deferredInstallPrompt = null;
    installBtn.hidden = true;
  });
  window.addEventListener("appinstalled", () => {
    deferredInstallPrompt = null;
    if (installBtn) installBtn.hidden = true;
  });

  wireNativeDialogs();
  applyLanguage();
  syncThemeControls();

  // Header controls
  document.getElementById("brand-home").addEventListener("click", () => {
    state.view = "box";
    state.activeFolderId = null;
    state.activeCollectionId = null;
    state.folderStats = null;
    state.folderSection = "items";
    runViewTransition(renderCurrentView);
  });

  document.getElementById("open-cmd").addEventListener("click", () => openCommandPalette("search"));
  document.getElementById("open-ai").addEventListener("click", () => openCommandPalette("ai"));
  document.getElementById("open-import").addEventListener("click", () => {
    document.getElementById("import-result").hidden = true;
    document.getElementById("import-dialog").showModal();
  });
  document.getElementById("open-settings").addEventListener("click", openSettingsModal);

  document.getElementById("lang-toggle").addEventListener("click", () => {
    state.lang = state.lang === "ar" ? "en" : "ar";
    try {
      localStorage.setItem("raff-lang", state.lang);
    } catch {}
    applyLanguage();
    syncThemeControls();
    renderCurrentView();
  });

  // 3 Curated Theme Swatches in Header
  document.querySelectorAll("[data-theme-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = btn.dataset.themePreset;
      if (p === "linen") {
        applyPalette("linen");
        applyColorScheme("light");
      } else if (p === "espresso") {
        applyPalette("linen");
        applyColorScheme("dark");
      } else if (p === "sage") {
        applyPalette("sage");
        applyColorScheme("light");
      }
      renderCurrentView();
    });
  });

  // Settings 3-state scheme & palette controls
  document.querySelectorAll("#scheme-control [data-scheme]").forEach((btn) => {
    btn.addEventListener("click", () => {
      applyColorScheme(btn.dataset.scheme);
      renderCurrentView();
    });
  });
  document.querySelectorAll("#palette-control [data-palette-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      applyPalette(btn.dataset.paletteBtn);
      renderCurrentView();
    });
  });
  document.querySelectorAll("#lang-control [data-lang-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.lang = btn.dataset.langBtn === "en" ? "en" : "ar";
      try {
        localStorage.setItem("raff-lang", state.lang);
      } catch {}
      applyLanguage();
      syncThemeControls();
      renderCurrentView();
    });
  });
  document.querySelectorAll("#mode-control [data-mode-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.draftMode = btn.dataset.modeBtn;
      syncThemeControls();
      if (state.draftMode === "ollama") refreshOllamaModels();
    });
  });
  document.querySelectorAll("#agent-control [data-agent-btn]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.draftAgent = btn.dataset.agentBtn;
      syncThemeControls();
    });
  });
  document.getElementById("ollama-refresh-btn")?.addEventListener("click", refreshOllamaModels);

  document.getElementById("save-settings-btn").addEventListener("click", async () => {
    const ollamaUrl = document.getElementById("setting-ollama-url")?.value?.trim() || state.draftOllamaUrl;
    const ollamaModel = document.getElementById("setting-ollama-model")?.value?.trim() || state.draftOllamaModel;
    await api("/api/settings", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ai_mode: state.draftMode,
        agent_cli: state.draftAgent,
        ollama_url: ollamaUrl,
        ollama_model: ollamaModel,
      }),
    });
    await closeDialogAnimated(document.getElementById("settings-dialog"));
    showToast(state.lang === "en" ? "Settings saved" : "تم حفظ الإعدادات");
  });

  document.getElementById("export-md-btn")?.addEventListener("click", () => {
    window.RaffAdapter?.downloadExport("markdown");
  });
  document.getElementById("export-json-btn")?.addEventListener("click", () => {
    window.RaffAdapter?.downloadExport("json");
  });

  document.getElementById("load-demo-btn")?.addEventListener("click", async () => {
    try {
      const res = await window.RaffAdapter.loadDemoData();
      await refreshMeta();
      renderCurrentView();
      await closeDialogAnimated(document.getElementById("settings-dialog"));
      showToast(
        state.lang === "en"
          ? `Loaded +${res.imported} demo items`
          : `تم تحميل ${res.imported} عناصر تجريبية`
      );
    } catch (err) {
      showToast(err.message);
    }
  });

  let clearConfirmArmed = false;
  let clearConfirmTimer;
  document.getElementById("clear-vault-btn")?.addEventListener("click", async (ev) => {
    const btn = ev.currentTarget;
    if (!clearConfirmArmed) {
      clearConfirmArmed = true;
      btn.textContent = state.lang === "en" ? "Confirm?" : "تأكيد؟";
      clearConfirmTimer = setTimeout(() => {
        clearConfirmArmed = false;
        btn.textContent = t("clear_vault_btn");
      }, 3500);
      return;
    }
    clearTimeout(clearConfirmTimer);
    clearConfirmArmed = false;
    btn.textContent = t("clear_vault_btn");
    await window.RaffAdapter.clearBrowserVault();
    state.view = "box";
    state.activeFolderId = null;
    state.activeCollectionId = null;
    await refreshMeta();
    renderCurrentView();
    await closeDialogAnimated(document.getElementById("settings-dialog"));
    showToast(state.lang === "en" ? "Browser vault cleared" : "تم مسح خزنة المتصفح");
  });

  document.getElementById("reextract-btn").addEventListener("click", async () => {
    const res = await api("/api/entities/reextract", { method: "POST" });
    await refreshMeta();
    if (state.view === "folder") await reloadActiveFolderData();
    renderCurrentView();
    showToast(state.lang === "en" ? `Re-extracted +${res.added} entities` : `تمت إعادة الاستخراج (+${res.added})`);
  });

  // Command Palette events
  document.getElementById("cmd-tab-search").addEventListener("click", () => {
    state.cmdMode = "search";
    syncCmdModeUi();
    runCmdSearch();
  });
  document.getElementById("cmd-tab-ai").addEventListener("click", () => {
    state.cmdMode = "ai";
    syncCmdModeUi();
    renderCmdAiHint();
  });
  document.getElementById("cmd-ask-btn").addEventListener("click", runCmdAiAsk);

  let cmdTimer;
  document.getElementById("cmd-input").addEventListener("input", () => {
    if (state.cmdMode === "search") {
      clearTimeout(cmdTimer);
      cmdTimer = setTimeout(runCmdSearch, 180);
    }
  });
  document.getElementById("cmd-input").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && state.cmdMode === "ai") {
      e.preventDefault();
      runCmdAiAsk();
    }
  });

  // Upload & URLs Forms
  document.getElementById("upload-file").addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    if (f) document.getElementById("upload-file-label").textContent = f.name;
  });

  document.getElementById("upload-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = document.getElementById("upload-file").files?.[0];
    if (!f) return;
    await uploadFileToPlatform(
      f,
      document.getElementById("upload-platform").value,
      document.getElementById("import-result")
    );
  });

  document.getElementById("urls-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const txt = document.getElementById("urls-textarea").value.trim();
    if (!txt) return;
    const res = await captureUrlsText(txt, document.getElementById("upload-platform").value);
    const box = document.getElementById("import-result");
    box.textContent =
      state.lang === "en"
        ? `Saved +${res.imported} new links (${res.skipped} duplicates skipped).`
        : `تم حفظ ${res.imported} روابط جديدة (وتخطي ${res.skipped} مكرر).`;
    box.hidden = false;
    document.getElementById("urls-textarea").value = "";
  });

  // New Custom Folder Form
  document.getElementById("new-folder-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("new-folder-name").value.trim();
    const description = document.getElementById("new-folder-desc").value.trim();
    if (!name) return;
    await api("/api/collections", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, description, color: "#8B6447" }),
    });
    document.getElementById("new-folder-name").value = "";
    document.getElementById("new-folder-desc").value = "";
    await closeDialogAnimated(document.getElementById("new-folder-dialog"));
    await refreshMeta();
    renderCurrentView();
    showToast(state.lang === "en" ? `Created folder "${name}"` : `تم إنشاء فولدر «${name}»`);
  });

  // Global Keyboard Shortcuts (Ctrl+K, /, and Ctrl+V Quick Capture)
  document.addEventListener("keydown", (e) => {
    const inField = ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName);
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      openCommandPalette("search");
    } else if (e.key === "/" && !inField && !document.querySelector("dialog[open]")) {
      e.preventDefault();
      openCommandPalette("search");
    }
  });

  document.addEventListener("paste", async (e) => {
    const inField = ["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName);
    if (inField) return;
    const text = (e.clipboardData?.getData("text") || "").trim();
    if (/^https?:\/\//i.test(text)) {
      e.preventDefault();
      try {
        const res = await captureUrlsText(text, "auto");
        showToast(
          res.imported > 0
            ? state.lang === "en"
              ? "Quick-captured link into its folder"
              : "تم التقاط الرابط وحفظه في فولدَره تلقائياً"
            : state.lang === "en"
              ? "Link already in your archive"
              : "الرابط موجود مسبقاً في أرشيفك"
        );
      } catch (err) {
        showToast(err.message);
      }
    }
  });

  // Sync color-scheme across browser tabs (Modern Web Guidance: dark-mode-toggle)
  window.addEventListener("storage", (e) => {
    if (e.key === "color-scheme") {
      applyColorScheme(e.newValue || "system");
    }
  });

  await refreshMeta();
  renderCurrentView();

  // Handle Web Share Target query params (Android/PWA Share-to-Raff)
  try {
    const sp = new URLSearchParams(window.location.search);
    const sharedParts = [sp.get("share_title"), sp.get("share_text"), sp.get("share_url")]
      .filter(Boolean)
      .join(" ")
      .trim();
    if (sharedParts && /https?:\/\//i.test(sharedParts)) {
      const res = await captureUrlsText(sharedParts, "auto");
      showToast(
        res.imported > 0
          ? state.lang === "en"
            ? "Shared link saved to Raff"
            : "تم حفظ الرابط المشارك في رفّ"
          : state.lang === "en"
            ? "Shared link already saved"
            : "الرابط موجود مسبقاً في رفّ"
      );
      sp.delete("share_title");
      sp.delete("share_text");
      sp.delete("share_url");
      const cleanQs = sp.toString();
      window.history.replaceState({}, "", `${window.location.pathname}${cleanQs ? `?${cleanQs}` : ""}`);
    }
  } catch {}
}

init().catch((err) => {
  console.error("Raff init error:", err);
  stage.innerHTML = `<div class="empty-box"><p class="empty-desc">${esc(err.message)}</p></div>`;
});
