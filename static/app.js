const ICONS = {
  table: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/></svg>`,
  fileText: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><path d="M8 13h8M8 17h5"/></svg>`,
  image: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>`,
  minimize: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><path d="M4 14h6v6M20 10h-6V4M14 10l7-7M3 21l7-7"/></svg>`,
  layers: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 12 12 17 22 12"/><polyline points="2 17 12 22 22 17"/></svg>`,
  scissors: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/></svg>`,
  rotate: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><polyline points="21 3 21 8 16 8"/></svg>`,
  lock: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>`,
  repeat: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>`,
  sparkles: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/></svg>`,
  trending: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>`,
  briefcase: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>`,
  qr: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM20 14v3M14 20h7"/></svg>`,
  mail: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>`,
  percent: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" width="18" height="18"><line x1="19" y1="5" x2="5" y2="19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/></svg>`,
};

const CATEGORIES = [
  { id: "ai", name: "AI Studio", icon: "sparkles" },
  { id: "convert", name: "Convert", icon: "repeat" },
  { id: "compress", name: "Compress", icon: "minimize" },
  { id: "pdf", name: "PDF Studio", icon: "fileText" },
  { id: "image", name: "Image Tools", icon: "image" },
  { id: "finance", name: "Finance Calculators", icon: "trending" },
  { id: "business", name: "Business Tools", icon: "briefcase" },
];

const TOOLS = [
  {
    id: "pdf-to-excel",
    name: "PDF to Excel",
    short: "PDF → XLSX / CSV",
    category: "convert",
    icon: "table",
    popular: true,
    exts: ["pdf"],
    desc: "Layout-exact PDF to Excel converter preserving ledgers, multi-line cells, banners, and Indian number formats.",
    endpoint: "/api/pdf-to-excel",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Convert PDF to Excel",
    nextTools: ["excel-to-pdf", "compress-pdf", "pdf-to-jpg"],
    options: [
      { name: "output_format", label: "Output Format", type: "select", value: "xlsx", choices: [
        { value: "xlsx", label: "Excel Workbook (.xlsx)" },
        { value: "csv", label: "CSV File (.csv)" },
      ]},
      { name: "layout", label: "Sheet Layout", type: "select", value: "combined", choices: [
        { value: "combined", label: "Continuous Ledger / Single Sheet" },
        { value: "per_page", label: "One Sheet per PDF Page" },
      ]},
      { name: "page_range", label: "Page Range", type: "text", value: "all", placeholder: "all or e.g. 1-3, 5" },
    ],
  },
  {
    id: "excel-to-pdf",
    name: "Excel to PDF",
    short: "XLSX / CSV → PDF",
    category: "convert",
    icon: "fileText",
    popular: true,
    exts: ["xlsx", "xlsm", "csv"],
    desc: "Convert .xlsx, .xlsm, or .csv spreadsheets into cleanly paginated, styled PDF tables.",
    endpoint: "/api/excel-to-pdf",
    fieldName: "file",
    multiple: false,
    accept: ".xlsx,.xlsm,.csv",
    acceptText: ".xlsx, .xlsm, .csv",
    btnLabel: "Convert Excel to PDF",
    nextTools: ["compress-pdf", "protect-pdf", "pdf-to-jpg"],
    options: [
      { name: "page_size", label: "Page Size", type: "select", value: "A4", choices: [
        { value: "A4", label: "A4" },
        { value: "LETTER", label: "US Letter" },
      ]},
      { name: "orientation", label: "Orientation", type: "select", value: "auto", choices: [
        { value: "auto", label: "Auto (Landscape for wide sheets)" },
        { value: "portrait", label: "Portrait" },
        { value: "landscape", label: "Landscape" },
      ]},
    ],
  },
  {
    id: "image-to-pdf",
    name: "Image to PDF",
    short: "JPG / PNG → PDF",
    category: "convert",
    icon: "image",
    popular: true,
    exts: ["jpg", "jpeg", "png", "webp", "bmp", "tiff"],
    desc: "Combine one or multiple images in custom order into a crisp, printable PDF document.",
    endpoint: "/api/image-to-pdf",
    fieldName: "files",
    multiple: true,
    accept: ".jpg,.jpeg,.png,.webp,.bmp,.tiff,image/*",
    acceptText: ".jpg, .png, .webp, .bmp, .tiff",
    btnLabel: "Convert Image to PDF",
    nextTools: ["compress-pdf", "protect-pdf", "merge-pdf"],
    options: [
      { name: "page_size", label: "Page Size", type: "select", value: "A4", choices: [
        { value: "A4", label: "A4" },
        { value: "LETTER", label: "US Letter" },
        { value: "FIT", label: "Fit to Each Image" },
      ]},
      { name: "orientation", label: "Orientation", type: "select", value: "auto", choices: [
        { value: "auto", label: "Auto (Match Image)" },
        { value: "portrait", label: "Portrait" },
        { value: "landscape", label: "Landscape" },
      ]},
      { name: "margin", label: "Page Margin", type: "select", value: "small", choices: [
        { value: "none", label: "No Margin (Full Bleed)" },
        { value: "small", label: "Small Margin" },
        { value: "medium", label: "Medium Margin" },
      ]},
    ],
  },
  {
    id: "pdf-to-jpg",
    name: "PDF to JPG / PNG",
    short: "PDF → Images",
    category: "convert",
    icon: "image",
    popular: true,
    exts: ["pdf"],
    desc: "Render PDF pages to high-resolution JPG or PNG images with instant preview & ZIP export.",
    endpoint: "/api/pdf-to-jpg",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Convert PDF to JPG / PNG",
    nextTools: ["compress-image", "convert-image", "image-to-pdf"],
    options: [
      { name: "fmt", label: "Image Format", type: "select", value: "jpg", choices: [
        { value: "jpg", label: "JPG (Smaller size)" },
        { value: "png", label: "PNG (Lossless sharp text)" },
      ]},
      { name: "dpi", label: "Resolution (DPI)", type: "select", value: "150", choices: [
        { value: "100", label: "100 DPI (Web / Fast)" },
        { value: "150", label: "150 DPI (Standard)" },
        { value: "220", label: "220 DPI (High Quality)" },
        { value: "300", label: "300 DPI (Print Quality)" },
      ]},
      { name: "quality", label: "JPG Quality", type: "range", min: 30, max: 98, value: 88, showWhen: { field: "fmt", values: ["jpg"] } },
      { name: "page_range", label: "Page Range", type: "text", value: "all", placeholder: "all or e.g. 1-4, 6" },
    ],
  },
  {
    id: "compress-image",
    name: "Image Compressor",
    short: "Shrink JPG / PNG / WEBP",
    category: "compress",
    icon: "minimize",
    popular: true,
    exts: ["jpg", "jpeg", "png", "webp"],
    desc: "Shrink images by quality slider, max width, or exact Target KB (50 KB / 100 KB for forms).",
    endpoint: "/api/compress-image",
    fieldName: "files",
    multiple: true,
    accept: ".jpg,.jpeg,.png,.webp,image/*",
    acceptText: ".jpg, .jpeg, .png, .webp",
    btnLabel: "Compress Image",
    nextTools: ["image-to-pdf", "convert-image"],
    options: [
      { name: "quality", label: "Compression Quality", type: "range", min: 15, max: 95, value: 75 },
      { name: "target_kb", label: "Target Max Size (KB, optional)", type: "number", value: 0, min: 0, max: 10000, presets: [0, 50, 100, 200, 500], hint: "Pick 50/100/200 KB for exam & government upload forms, or 0 for quality slider." },
      { name: "max_width", label: "Max Width (px, 0 = keep)", type: "number", value: 0, min: 0, max: 8000 },
      { name: "output_format", label: "Output Format", type: "select", value: "auto", choices: [
        { value: "auto", label: "Keep Original Format" },
        { value: "jpg", label: "Convert to JPG (Smallest)" },
        { value: "webp", label: "Convert to WEBP" },
        { value: "png", label: "Convert to PNG" },
      ]},
    ],
  },
  {
    id: "compress-pdf",
    name: "PDF Compressor",
    short: "Shrink PDF Size",
    category: "compress",
    icon: "minimize",
    popular: true,
    exts: ["pdf"],
    desc: "Reduce PDF size cleanly with stream deflation, image downsampling, and optional flatten mode.",
    endpoint: "/api/compress-pdf",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Compress PDF",
    nextTools: ["protect-pdf", "split-pdf", "pdf-to-jpg"],
    options: [
      { name: "level", label: "Compression Level", type: "select", value: "medium", choices: [
        { value: "low", label: "Low Compression (Highest quality)" },
        { value: "medium", label: "Balanced (Recommended)" },
        { value: "extreme", label: "Extreme (Smallest file size)" },
      ]},
      { name: "rasterize", label: "Flatten / Rasterize pages (for heavy scanned or CAD PDFs)", type: "checkbox", value: false },
    ],
  },
  {
    id: "merge-pdf",
    name: "Merge PDF",
    short: "Combine Multiple PDFs",
    category: "pdf",
    icon: "layers",
    popular: true,
    exts: ["pdf"],
    desc: "Combine 2 or more PDFs into one document in the exact order you arrange them.",
    endpoint: "/api/merge-pdf",
    fieldName: "files",
    multiple: true,
    minFiles: 2,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf (Select 2 or more)",
    btnLabel: "Merge PDF",
    nextTools: ["compress-pdf", "protect-pdf", "organize-pdf"],
    options: [],
  },
  {
    id: "split-pdf",
    name: "Split / Extract PDF",
    short: "Extract Pages or Split",
    category: "pdf",
    icon: "scissors",
    popular: true,
    exts: ["pdf"],
    desc: "Extract specific page ranges into a new PDF, split every page, or split every N pages.",
    endpoint: "/api/split-pdf",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Split / Extract PDF",
    nextTools: ["compress-pdf", "merge-pdf", "pdf-to-excel"],
    options: [
      { name: "mode", label: "Split Mode", type: "select", value: "range", choices: [
        { value: "range", label: "Extract Specific Pages into 1 PDF" },
        { value: "each", label: "Split Every Page into Separate PDFs (ZIP)" },
        { value: "every_n", label: "Split Every N Pages (ZIP)" },
      ]},
      { name: "page_range", label: "Pages to Extract", type: "text", value: "1-2", placeholder: "e.g. 1-3, 5, 8", showWhen: { field: "mode", values: ["range"] } },
      { name: "every_n", label: "Pages per Chunk", type: "number", value: 2, min: 1, max: 500, showWhen: { field: "mode", values: ["every_n"] } },
    ],
  },
  {
    id: "organize-pdf",
    name: "Rotate & Delete Pages",
    short: "Fix Orientation / Trim",
    category: "pdf",
    icon: "rotate",
    popular: false,
    exts: ["pdf"],
    desc: "Rotate sideways/upside-down PDF pages (90°, 180°, 270°) and delete unwanted pages.",
    endpoint: "/api/organize-pdf",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Rotate & Delete Pages",
    nextTools: ["compress-pdf", "protect-pdf"],
    options: [
      { name: "rotation", label: "Rotate Clockwise", type: "select", value: "90", choices: [
        { value: "0", label: "No Rotation (0°)" },
        { value: "90", label: "Rotate 90° Right" },
        { value: "180", label: "Rotate 180° (Flip)" },
        { value: "270", label: "Rotate 270° (90° Left)" },
      ]},
      { name: "rotate_pages", label: "Pages to Rotate", type: "text", value: "all", placeholder: "all or e.g. 1, 3-4" },
      { name: "delete_pages", label: "Pages to Delete (optional)", type: "text", value: "", placeholder: "e.g. 2, 5-6" },
    ],
  },
  {
    id: "protect-pdf",
    name: "Watermark & Protect PDF",
    short: "Watermark / Password",
    category: "pdf",
    icon: "lock",
    popular: false,
    exts: ["pdf"],
    desc: "Stamp diagonal watermark text, encrypt with AES-256 password, or unlock a protected PDF.",
    endpoint: "/api/protect-pdf",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Watermark & Protect PDF",
    nextTools: ["compress-pdf", "split-pdf"],
    options: [
      { name: "watermark_text", label: "Watermark Text (optional)", type: "text", value: "", placeholder: "e.g. CONFIDENTIAL or DRAFT" },
      { name: "watermark_opacity", label: "Watermark Opacity (%)", type: "range", min: 10, max: 75, value: 22, scale: 0.01 },
      { name: "user_password", label: "Set Open Password (optional)", type: "password", value: "", placeholder: "Leave blank for no lock" },
      { name: "unlock_password", label: "Current Password (to unlock)", type: "password", value: "", placeholder: "Enter existing password if locked" },
    ],
  },
  {
    id: "word-to-pdf",
    name: "Word / Text to PDF",
    short: "DOCX / TXT → PDF",
    category: "convert",
    icon: "fileText",
    popular: false,
    exts: ["docx", "txt", "md"],
    desc: "Convert Word (.docx), Markdown (.md), or plain text (.txt) files into polished PDF documents.",
    endpoint: "/api/word-to-pdf",
    fieldName: "file",
    multiple: false,
    accept: ".docx,.txt,.md",
    acceptText: ".docx, .txt, .md",
    btnLabel: "Convert Word / Text to PDF",
    nextTools: ["compress-pdf", "protect-pdf"],
    options: [
      { name: "page_size", label: "Page Size", type: "select", value: "A4", choices: [
        { value: "A4", label: "A4" },
        { value: "LETTER", label: "US Letter" },
      ]},
    ],
  },
  {
    id: "pdf-to-word",
    name: "PDF to Word / Text",
    short: "PDF → DOCX / TXT",
    category: "convert",
    icon: "fileText",
    popular: false,
    exts: ["pdf"],
    desc: "Convert PDF headings, paragraphs, and tables into editable Word (.docx) or plain .txt files.",
    endpoint: "/api/pdf-to-word",
    fieldName: "file",
    multiple: false,
    accept: ".pdf,application/pdf",
    acceptText: ".pdf",
    btnLabel: "Convert PDF to Word / Text",
    nextTools: ["word-to-pdf", "pdf-to-excel"],
    options: [
      { name: "output_format", label: "Output Format", type: "select", value: "docx", choices: [
        { value: "docx", label: "Word Document (.docx)" },
        { value: "txt", label: "Plain Text (.txt)" },
      ]},
      { name: "page_range", label: "Page Range", type: "text", value: "all", placeholder: "all or e.g. 1-5" },
    ],
  },
  {
    id: "convert-image",
    name: "Image Format Converter",
    short: "PNG / JPG / WEBP / ICO",
    category: "image",
    icon: "repeat",
    popular: false,
    exts: ["jpg", "jpeg", "png", "webp", "bmp", "tiff"],
    desc: "Batch convert images between PNG, JPG, WEBP, ICO, BMP, and TIFF formats.",
    endpoint: "/api/convert-image",
    fieldName: "files",
    multiple: true,
    accept: "image/*,.jpg,.jpeg,.png,.webp,.bmp,.tiff",
    acceptText: ".jpg, .png, .webp, .bmp, .tiff",
    btnLabel: "Convert Image Format",
    nextTools: ["compress-image", "image-to-pdf"],
    options: [
      { name: "target_format", label: "Target Format", type: "select", value: "png", choices: [
        { value: "png", label: "PNG (Lossless)" },
        { value: "jpg", label: "JPG (Photo)" },
        { value: "webp", label: "WEBP (Web)" },
        { value: "ico", label: "ICO (Favicon / App)" },
        { value: "bmp", label: "BMP" },
        { value: "tiff", label: "TIFF" },
      ]},
      { name: "quality", label: "Quality (JPG / WEBP)", type: "range", min: 30, max: 100, value: 92, showWhen: { field: "target_format", values: ["jpg", "webp"] } },
    ],
  },
  {
    id: "remove-background",
    name: "Remove Background",
    short: "Transparent PNG / Cutout",
    category: "image",
    icon: "sparkles",
    popular: true,
    exts: ["jpg", "jpeg", "png", "webp"],
    desc: "Remove photo or white/solid backgrounds locally into transparent PNG or replace with a clean color.",
    endpoint: "/api/remove-background",
    fieldName: "file",
    multiple: false,
    accept: "image/*,.jpg,.jpeg,.png,.webp",
    acceptText: ".jpg, .jpeg, .png, .webp",
    btnLabel: "Remove Background",
    options: [
      { name: "mode", label: "Cutout Mode", type: "select", value: "auto", choices: [
        { value: "auto", label: "Auto Smart Cutout" },
        { value: "backdrop", label: "White / Solid Backdrop (Logos, Signatures)" },
      ]},
      { name: "bg_color", label: "New Background", type: "select", value: "transparent", choices: [
        { value: "transparent", label: "Transparent (PNG)" },
        { value: "#ffffff", label: "Pure White" },
        { value: "#2563eb", label: "Passport Blue" },
        { value: "#0f172a", label: "Dark Slate" },
      ]},
      { name: "sensitivity", label: "Edge Softness / Tolerance", type: "range", min: 15, max: 85, value: 45 },
    ],
  },
  { id: "sip-calculator", mode: "interactive", name: "SIP Calculator", short: "Mutual Fund Wealth", category: "finance", icon: "trending", popular: false, exts: [], desc: "Calculate mutual fund SIP maturity value, invested principal, and year-by-year returns." },
  { id: "stepup-sip", mode: "interactive", name: "Step-up SIP", short: "Increasing Yearly SIP", category: "finance", icon: "trending", popular: false, exts: [], desc: "Plan wealth with annual % SIP step-up and inspect year-by-year compounding growth." },
  { id: "emi-calculator", mode: "interactive", name: "EMI Calculator", short: "Home / Car / Personal Loan", category: "finance", icon: "percent", popular: false, exts: [], desc: "Calculate monthly loan EMI, total interest payable, and yearly amortization schedule." },
  { id: "compound-interest", mode: "interactive", name: "Compound Interest", short: "FD / Investment Growth", category: "finance", icon: "trending", popular: false, exts: [], desc: "Calculate compound interest with yearly, half-yearly, quarterly, or monthly compounding." },
  { id: "retirement-planner", mode: "interactive", name: "Retirement Planner", short: "Corpus & Monthly SIP", category: "finance", icon: "briefcase", popular: false, exts: [], desc: "Estimate your inflation-adjusted retirement corpus and monthly SIP needed to reach it." },
  { id: "invoice-generator", mode: "interactive", name: "GST Bill / Invoice Generator", short: "GST 3/5/18/40% & Preview", category: "business", icon: "fileText", popular: false, exts: [], desc: "Build GST bills with 3%, 5%, 18%, 40% or custom tax rates, Qty/Rate/Taxable, live preview & PDF download." },
  { id: "email-signature", mode: "interactive", name: "Email Signature", short: "Gmail / Outlook Ready", category: "business", icon: "mail", popular: false, exts: [], desc: "Design a clean HTML email signature and copy directly into Gmail or Outlook." },
  { id: "qr-generator", mode: "interactive", name: "QR Code Generator", short: "URL / UPI / Wi-Fi QR", category: "business", icon: "qr", popular: false, exts: [], desc: "Generate sharp downloadable PNG & SVG QR codes for websites, UPI payments, or Wi-Fi." },
  { id: "profit-margin", mode: "interactive", name: "Profit Margin", short: "Margin & Markup %", category: "business", icon: "percent", popular: false, exts: [], desc: "Calculate gross profit, profit margin percentage, and markup percentage on cost." },
  { id: "discount-calculator", mode: "interactive", name: "Discount Calculator", short: "Sale Price & GST", category: "business", icon: "percent", popular: false, exts: [], desc: "Find final payable price, total discount saved, and optional GST/tax amount." },
  { id: "ai-studio", mode: "interactive", name: "AI Document Studio", short: "Gemini Write, Edit & Summarize", category: "ai", icon: "sparkles", popular: true, exts: [], desc: "Use Google Gemini AI to write, edit, summarize, or translate any PDF, Word, Excel, or Image and export as PDF/DOCX." },
];

const HOME_FAQS = [
  { q: "Are my files uploaded to any third-party server?", a: "No. FileCraft processes your files cleanly inside your own FileCraft app instance without external cloud storage, watermarks, or sign-up." },
  { q: "Does PDF to Excel keep Tally & ledger layout intact?", a: "Yes! Our coordinate-aware layout engine preserves company headers, keeps multi-line Particulars (like bank account numbers) inside one cell, prevents split words, and formats Indian numbers properly." },
  { q: "Is there any watermark or file size limit?", a: "Zero watermarks, zero sign-ups, and zero daily limits. You can process as many files and pages as you need." },
  { q: "Can I compress images under 50 KB or 100 KB for forms?", a: "Yes. In Image Compressor, simply click the 50 KB or 100 KB preset (or type any KB target) and FileCraft automatically finds the highest quality that fits." },
  { q: "Can I switch between light and dark mode?", a: "Yes, click the Moon/Sun icon in the bottom-left corner of the sidebar anytime." },
];

const state = {
  view: "home", // "home" | "catalog" | "tool"
  catalogFilter: "all",
  catalogSearch: "",
  activeToolId: "pdf-to-excel",
  files: [],
  origImageUrl: null,
  busy: false,
  favorites: JSON.parse(localStorage.getItem("df_favs") || "[]"),
  recent: JSON.parse(localStorage.getItem("df_recent") || "[]"),
};

const $ = (id) => document.getElementById(id);

function getTool(id) {
  return TOOLS.find((t) => t.id === id) || TOOLS[0];
}

function getCategoryName(catId) {
  return CATEGORIES.find((c) => c.id === catId)?.name || "Tools";
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  const kb = bytes / 1024;
  if (kb < 1024) return `${kb.toFixed(1)} KB`;
  return `${(kb / 1024).toFixed(2)} MB`;
}

function savePrefs() {
  localStorage.setItem("df_favs", JSON.stringify(state.favorites));
  localStorage.setItem("df_recent", JSON.stringify(state.recent));
}

function toggleFavorite(toolId) {
  const idx = state.favorites.indexOf(toolId);
  if (idx >= 0) state.favorites.splice(idx, 1);
  else state.favorites.push(toolId);
  savePrefs();
  renderSidebarCounts();
  renderAllViews();
}

function recordRecent(toolId) {
  state.recent = [toolId, ...state.recent.filter((id) => id !== toolId)].slice(0, 6);
  savePrefs();
  renderSidebarCounts();
}

function applyTheme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  $("themeIconMoon").classList.toggle("hidden", dark);
  $("themeIconSun").classList.toggle("hidden", !dark);
  localStorage.setItem("df_theme", dark ? "dark" : "light");
}

function closeDrawer() {
  $("sidebar").classList.remove("open");
  $("drawerBackdrop").classList.add("hidden");
}

function openDrawer() {
  $("sidebar").classList.add("open");
  $("drawerBackdrop").classList.remove("hidden");
}

function renderSidebarCounts() {
  $("allToolsCount").textContent = TOOLS.length;
  $("favCount").textContent = state.favorites.length;
  $("recentCount").textContent = state.recent.length;

  const catNav = $("categoryNav");
  catNav.innerHTML = "";
  CATEGORIES.forEach((cat) => {
    const count = TOOLS.filter((t) => t.category === cat.id).length;
    const isActive = state.view === "catalog" && state.catalogFilter === cat.id;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `nav-pill${isActive ? " active" : ""}`;
    btn.innerHTML = `
      <span class="nav-pill-left">
        <span class="nav-cat-badge">${ICONS[cat.icon]}</span>
        <span>${cat.name}</span>
      </span>
      <span class="nav-count">${count}</span>
    `;
    btn.addEventListener("click", () => {
      state.catalogFilter = cat.id;
      showView("catalog");
      closeDrawer();
    });
    catNav.appendChild(btn);
  });

  document.querySelectorAll("#mainNav .nav-pill").forEach((pill) => {
    const v = pill.dataset.view;
    const active =
      (v === "home" && state.view === "home") ||
      (v === "all" && state.view === "catalog" && state.catalogFilter === "all") ||
      (v === "favorites" && state.view === "catalog" && state.catalogFilter === "favorites") ||
      (v === "recent" && state.view === "catalog" && state.catalogFilter === "recent");
    pill.classList.toggle("active", active);
  });
}

function buildToolCard(tool) {
  const starred = state.favorites.includes(tool.id);
  const card = document.createElement("div");
  card.className = "tool-card";
  card.tabIndex = 0;
  card.role = "button";
  card.innerHTML = `
    <div class="tool-card-top">
      <div class="icon-tile">${ICONS[tool.icon]}</div>
      <button type="button" class="star-card-btn${starred ? " starred" : ""}" title="Save to Favorites" aria-label="Favorite ${tool.name}">
        ${starred ? "★" : "☆"}
      </button>
    </div>
    <h3>${tool.name}</h3>
    <p>${tool.desc}</p>
    <div class="tool-card-foot">
      <span>${getCategoryName(tool.category)} · ${tool.short}</span>
      <span class="tool-card-arrow">↗</span>
    </div>
  `;
  card.querySelector(".star-card-btn").addEventListener("click", (e) => {
    e.stopPropagation();
    toggleFavorite(tool.id);
  });
  card.addEventListener("click", () => openTool(tool.id));
  card.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      openTool(tool.id);
    }
  });
  return card;
}

function renderHome() {
  // Quick actions
  const qa = $("quickActionsBar");
  qa.innerHTML = "";
  ["ai-studio", "pdf-to-excel", "excel-to-pdf", "image-to-pdf", "pdf-to-jpg", "compress-image", "compress-pdf", "remove-background", "invoice-generator", "qr-generator"].forEach((id) => {
    const t = getTool(id);
    const b = document.createElement("button");
    b.type = "button";
    b.className = "quick-pill";
    b.innerHTML = `${ICONS[t.icon]}<span>${t.name}</span>`;
    b.addEventListener("click", () => openTool(t.id));
    qa.appendChild(b);
  });

  // Recent section
  const recSec = $("recentSection");
  const recChips = $("recentChips");
  recChips.innerHTML = "";
  if (state.recent.length > 0) {
    recSec.classList.remove("hidden");
    state.recent.forEach((id) => {
      const t = getTool(id);
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "quick-pill";
      chip.innerHTML = `${ICONS[t.icon]}<span>${t.name}</span>`;
      chip.addEventListener("click", () => openTool(t.id));
      recChips.appendChild(chip);
    });
  } else {
    recSec.classList.add("hidden");
  }

  // Popular grid (8 cards)
  const popGrid = $("popularToolsGrid");
  popGrid.innerHTML = "";
  TOOLS.filter((t) => t.popular).slice(0, 8).forEach((t) => popGrid.appendChild(buildToolCard(t)));

  // Category cards
  const catGrid = $("categoryCardsGrid");
  catGrid.innerHTML = "";
  CATEGORIES.forEach((cat) => {
    const catTools = TOOLS.filter((t) => t.category === cat.id);
    const card = document.createElement("div");
    card.className = "cat-card";
    card.innerHTML = `
      <div class="cat-card-head">
        <div class="cat-card-title">
          <div class="cat-solid-tile">${ICONS[cat.icon]}</div>
          <strong>${cat.name}</strong>
        </div>
        <span class="nav-count">${catTools.length}</span>
      </div>
      <div class="cat-card-links"></div>
      <button type="button" class="link-arrow">All ${catTools.length} ${cat.name} tools →</button>
    `;
    const linksWrap = card.querySelector(".cat-card-links");
    catTools.slice(0, 5).forEach((t) => {
      const b = document.createElement("button");
      b.type = "button";
      b.innerHTML = `${ICONS[t.icon]}<span>${t.name}</span>`;
      b.addEventListener("click", () => openTool(t.id));
      linksWrap.appendChild(b);
    });
    card.querySelector(".link-arrow").addEventListener("click", () => {
      state.catalogFilter = cat.id;
      showView("catalog");
    });
    catGrid.appendChild(card);
  });

  // Home FAQs
  const faqWrap = $("homeFaqList");
  faqWrap.innerHTML = "";
  HOME_FAQS.forEach((item, idx) => {
    const row = document.createElement("div");
    row.className = "faq-row";
    row.innerHTML = `
      <button type="button" class="faq-q" aria-expanded="${idx === 0 ? "true" : "false"}">
        <span>${item.q}</span>
        <span class="faq-plus">${idx === 0 ? "−" : "+"}</span>
      </button>
      <div class="faq-a${idx === 0 ? "" : " hidden"}">${item.a}</div>
    `;
    const qBtn = row.querySelector(".faq-q");
    const ans = row.querySelector(".faq-a");
    const plus = row.querySelector(".faq-plus");
    qBtn.addEventListener("click", () => {
      const open = ans.classList.toggle("hidden");
      plus.textContent = open ? "+" : "−";
      qBtn.setAttribute("aria-expanded", String(!open));
    });
    faqWrap.appendChild(row);
  });
}

function renderCatalog() {
  const pillsWrap = $("catalogCatPills");
  pillsWrap.innerHTML = "";
  const filterDefs = [
    { id: "all", label: "All" },
    ...CATEGORIES.map((c) => ({ id: c.id, label: c.name })),
    { id: "favorites", label: `Favorites (${state.favorites.length})` },
    { id: "recent", label: `Recent (${state.recent.length})` },
  ];
  filterDefs.forEach((f) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = `filter-pill${state.catalogFilter === f.id ? " active" : ""}`;
    b.textContent = f.label;
    b.addEventListener("click", () => {
      state.catalogFilter = f.id;
      renderCatalog();
      renderSidebarCounts();
    });
    pillsWrap.appendChild(b);
  });

  const q = state.catalogSearch.trim().toLowerCase();
  const list = TOOLS.filter((t) => {
    let catOk = true;
    if (state.catalogFilter === "favorites") catOk = state.favorites.includes(t.id);
    else if (state.catalogFilter === "recent") catOk = state.recent.includes(t.id);
    else if (state.catalogFilter !== "all") catOk = t.category === state.catalogFilter;
    const qOk = !q || t.name.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q) || t.short.toLowerCase().includes(q);
    return catOk && qOk;
  });

  $("catalogResultCount").textContent = `${list.length} tool${list.length === 1 ? "" : "s"}`;
  const grid = $("catalogGrid");
  grid.innerHTML = "";
  if (!list.length) {
    grid.innerHTML = `<div class="muted-text">No matching tools found. Try clearing your filter or search.</div>`;
    return;
  }
  list.forEach((t) => grid.appendChild(buildToolCard(t)));
}

function renderToolOptions(tool) {
  const form = $("toolOptionsForm");
  form.innerHTML = "";
  if (!tool.options.length) {
    $("optionsCard").classList.add("hidden");
    return;
  }
  $("optionsCard").classList.remove("hidden");

  tool.options.forEach((opt) => {
    const wrap = document.createElement("div");
    wrap.className = "field";

    if (opt.type === "checkbox") {
      const lbl = document.createElement("label");
      lbl.className = "checkbox-row";
      const inp = document.createElement("input");
      inp.type = "checkbox";
      inp.name = opt.name;
      inp.checked = Boolean(opt.value);
      lbl.appendChild(inp);
      lbl.appendChild(document.createTextNode(opt.label));
      wrap.appendChild(lbl);
    } else {
      const lbl = document.createElement("label");
      lbl.textContent = opt.label;
      if (opt.type === "range") {
        const span = document.createElement("span");
        span.id = `val_${opt.name}`;
        span.textContent = opt.value;
        lbl.appendChild(span);
      }
      wrap.appendChild(lbl);

      if (opt.type === "select") {
        const sel = document.createElement("select");
        sel.name = opt.name;
        opt.choices.forEach((ch) => {
          const o = document.createElement("option");
          o.value = ch.value;
          o.textContent = ch.label;
          if (String(ch.value) === String(opt.value)) o.selected = true;
          sel.appendChild(o);
        });
        wrap.appendChild(sel);
      } else if (opt.type === "range") {
        const inp = document.createElement("input");
        inp.type = "range";
        inp.name = opt.name;
        inp.min = opt.min;
        inp.max = opt.max;
        inp.value = opt.value;
        if (opt.scale) inp.dataset.scale = String(opt.scale);
        inp.addEventListener("input", () => {
          const s = $(`val_${opt.name}`);
          if (s) s.textContent = inp.value;
        });
        wrap.appendChild(inp);
      } else {
        const inp = document.createElement("input");
        inp.type = opt.type;
        inp.name = opt.name;
        inp.value = opt.value ?? "";
        if (opt.placeholder) inp.placeholder = opt.placeholder;
        if (opt.min !== undefined) inp.min = opt.min;
        if (opt.max !== undefined) inp.max = opt.max;
        wrap.appendChild(inp);

        if (opt.presets) {
          const pRow = document.createElement("div");
          pRow.className = "preset-row";
          opt.presets.forEach((pVal) => {
            const pb = document.createElement("button");
            pb.type = "button";
            pb.className = "preset-btn";
            pb.textContent = pVal === 0 ? "Auto" : `${pVal} KB`;
            pb.addEventListener("click", () => { inp.value = pVal; });
            pRow.appendChild(pb);
          });
          wrap.appendChild(pRow);
        }
      }
    }

    if (opt.hint) {
      const hint = document.createElement("div");
      hint.className = "field-hint";
      hint.textContent = opt.hint;
      wrap.appendChild(hint);
    }

    if (opt.showWhen) {
      wrap.dataset.depField = opt.showWhen.field;
      wrap.dataset.depValues = opt.showWhen.values.join(",");
    }

    form.appendChild(wrap);
  });

  const syncConditionalFields = () => {
    form.querySelectorAll("[data-dep-field]").forEach((el) => {
      const ctrl = form.elements[el.dataset.depField];
      if (!ctrl) return;
      const allowed = el.dataset.depValues.split(",");
      el.classList.toggle("hidden", !allowed.includes(ctrl.value));
    });
  };
  form.addEventListener("change", syncConditionalFields);
  syncConditionalFields();
}

function renderFileQueue() {
  const tool = getTool(state.activeToolId);
  const hasFiles = state.files.length > 0;
  $("toolDropzone").classList.toggle("hidden", hasFiles);
  $("workspaceStack").classList.toggle("hidden", !hasFiles);
  if (!hasFiles) return;

  $("addMoreBtn").classList.toggle("hidden", !tool.multiple);
  const totalBytes = state.files.reduce((acc, f) => acc + f.size, 0);
  $("queueTitle").textContent = `${state.files.length} file${state.files.length > 1 ? "s" : ""} loaded`;
  $("actionSummary").textContent = `${state.files.length} file${state.files.length > 1 ? "s" : ""} · ${formatBytes(totalBytes)}`;

  const list = $("fileList");
  list.innerHTML = "";
  state.files.forEach((file, idx) => {
    const li = document.createElement("li");
    li.className = "queue-item";
    const ext = (file.name.split(".").pop() || "FILE").toUpperCase().slice(0, 4);

    li.innerHTML = `
      <div class="queue-item-left">
        <div class="queue-thumb">${ext}</div>
        <div style="min-width:0">
          <div class="queue-name" title="${file.name}">${file.name}</div>
          <div class="queue-size">${formatBytes(file.size)}</div>
        </div>
      </div>
      <div class="queue-actions"></div>
    `;

    if (file.type.startsWith("image/")) {
      const thumb = li.querySelector(".queue-thumb");
      const img = document.createElement("img");
      img.src = URL.createObjectURL(file);
      img.onload = () => URL.revokeObjectURL(img.src);
      thumb.innerHTML = "";
      thumb.appendChild(img);
    }

    const act = li.querySelector(".queue-actions");
    if (tool.multiple && state.files.length > 1) {
      const up = document.createElement("button");
      up.type = "button";
      up.className = "mini-btn";
      up.textContent = "↑";
      up.disabled = idx === 0;
      up.addEventListener("click", () => {
        [state.files[idx - 1], state.files[idx]] = [state.files[idx], state.files[idx - 1]];
        renderFileQueue();
      });

      const dn = document.createElement("button");
      dn.type = "button";
      dn.className = "mini-btn";
      dn.textContent = "↓";
      dn.disabled = idx === state.files.length - 1;
      dn.addEventListener("click", () => {
        [state.files[idx + 1], state.files[idx]] = [state.files[idx], state.files[idx + 1]];
        renderFileQueue();
      });
      act.appendChild(up);
      act.appendChild(dn);
    }

    const del = document.createElement("button");
    del.type = "button";
    del.className = "mini-btn del";
    del.textContent = "✕";
    del.addEventListener("click", () => {
      state.files.splice(idx, 1);
      $("resultCard").classList.add("hidden");
      renderFileQueue();
    });
    act.appendChild(del);
    list.appendChild(li);
  });

  const minFiles = tool.minFiles || 1;
  if (state.files.length < minFiles) {
    $("actionSummary").textContent = `${state.files.length} file · ${formatBytes(totalBytes)} — Add ${minFiles - state.files.length} more PDF to merge`;
  }
  $("runBtn").disabled = state.files.length < minFiles || state.busy;
}

function renderToolWorkspace() {
  const tool = getTool(state.activeToolId);
  $("toolHeaderIcon").innerHTML = ICONS[tool.icon];
  $("toolTitle").textContent = tool.name;
  $("toolDesc").textContent = tool.desc;

  const starred = state.favorites.includes(tool.id);
  $("toolStarBtn").textContent = starred ? "★ Saved" : "☆ Save";

  $("errorBox").classList.add("hidden");
  $("resultCard").classList.add("hidden");

  const isInteractive = tool.mode === "interactive";
  $("interactiveWorkspace").classList.toggle("hidden", !isInteractive);

  if (isInteractive) {
    $("toolDropzone").classList.add("hidden");
    $("workspaceStack").classList.add("hidden");
    if (typeof window.renderInteractiveTool === "function") {
      window.renderInteractiveTool(tool.id, $("interactiveWorkspace"));
    }
  } else {
    $("toolFileInput").accept = tool.accept;
    $("toolFileInput").multiple = Boolean(tool.multiple);
    $("toolDropAccept").textContent = `Accepted: ${tool.acceptText}`;
    $("runBtnText").textContent = tool.btnLabel;

    renderToolOptions(tool);
    renderFileQueue();
  }

  // Related tools
  const rel = $("relatedToolsGrid");
  rel.innerHTML = "";
  TOOLS.filter((t) => t.id !== tool.id).slice(0, 4).forEach((t) => rel.appendChild(buildToolCard(t)));
}

function updateTopBar() {
  const isTool = state.view === "tool";
  $("shortcutHints").classList.toggle("hidden", isTool);
  $("breadcrumb").classList.toggle("hidden", !isTool);
  if (isTool) {
    const tool = getTool(state.activeToolId);
    const bc = $("breadcrumb");
    bc.innerHTML = "";
    const homeBtn = document.createElement("button");
    homeBtn.type = "button";
    homeBtn.textContent = "Home";
    homeBtn.addEventListener("click", () => showView("home"));

    const catBtn = document.createElement("button");
    catBtn.type = "button";
    catBtn.textContent = getCategoryName(tool.category);
    catBtn.addEventListener("click", () => {
      state.catalogFilter = tool.category;
      showView("catalog");
    });

    const cur = document.createElement("strong");
    cur.textContent = tool.name;

    bc.append(homeBtn, document.createTextNode("/"), catBtn, document.createTextNode("/"), cur);
  }
}

function showView(viewName) {
  state.view = viewName;
  $("homeView").classList.toggle("hidden", viewName !== "home");
  $("catalogView").classList.toggle("hidden", viewName !== "catalog");
  $("toolView").classList.toggle("hidden", viewName !== "tool");
  if (viewName === "tool") {
    const t = getTool(state.activeToolId);
    document.title = `${t.name} — Free Online Tool | FileCraft`;
    try { history.replaceState(null, "", `?tool=${encodeURIComponent(t.id)}`); } catch {}
  } else {
    document.title = "FileCraft — Free PDF to Excel, Image Compressor, Remove Background & Business Tools";
    try { history.replaceState(null, "", window.location.pathname); } catch {}
  }
  renderSidebarCounts();
  updateTopBar();
  renderAllViews();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function renderAllViews() {
  if (state.view === "home") renderHome();
  else if (state.view === "catalog") renderCatalog();
  else if (state.view === "tool") renderToolWorkspace();
}

function openTool(toolId, initialFiles = null) {
  state.activeToolId = toolId;
  state.files = initialFiles ? Array.from(initialFiles) : [];
  recordRecent(toolId);
  showView("tool");
  closeDrawer();
}
window.filecraftOpenTool = openTool;

function handleUniversalDrop(fileList) {
  const files = Array.from(fileList || []);
  if (!files.length) return;
  const first = files[0];
  const ext = (first.name.split(".").pop() || "").toLowerCase();

  const matches = TOOLS.filter((t) => t.exts.includes(ext));
  if (matches.length === 1) {
    openTool(matches[0].id, files);
    return;
  }

  const card = $("smartMatchCard");
  const pills = $("smartMatchPills");
  $("smartMatchFilename").textContent = files.length > 1 ? `${files.length} files (${first.name}...)` : first.name;
  $("smartMatchMeta").textContent = `${formatBytes(files.reduce((a, b) => a + b.size, 0))} · Pick a tool:`;
  pills.innerHTML = "";
  (matches.length ? matches : TOOLS).forEach((t) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "quick-pill";
    btn.innerHTML = `${ICONS[t.icon]}<span>${t.name}</span>`;
    btn.addEventListener("click", () => {
      card.classList.add("hidden");
      openTool(t.id, files);
    });
    pills.appendChild(btn);
  });
  card.classList.remove("hidden");
}

function renderResult(data, elapsedSec, tool) {
  $("resultFilename").textContent = data.filename;
  $("resultSubNote").textContent = `Done in ${elapsedSec}s · ${data.output_size_human} · Local`;
  $("dlSizeTag").textContent = data.output_size_human;

  // Show size comparison bars ONLY for compression tools
  const isCompressor = tool.id === "compress-image" || tool.id === "compress-pdf";
  const savingsBars = $("savingsBars");
  const savedBadge = $("savedBadge");
  if (isCompressor) {
    $("origSizeVal").textContent = data.original_size_human;
    $("outSizeVal").textContent = data.output_size_human;
    const maxSz = Math.max(data.original_size || 1, data.output_size || 1, 1);
    $("origBarFill").style.width = `${Math.max(6, Math.round((data.original_size / maxSz) * 100))}%`;
    $("outBarFill").style.width = `${Math.max(6, Math.round((data.output_size / maxSz) * 100))}%`;
    if (data.saved_percent > 0) {
      savedBadge.textContent = `Saved ${data.saved_percent}% (${formatBytes(data.original_size - data.output_size)} smaller)`;
      savedBadge.classList.remove("hidden");
    } else {
      savedBadge.classList.add("hidden");
    }
    savingsBars.classList.remove("hidden");
  } else {
    savingsBars.classList.add("hidden");
  }

  // Keep technical details hidden by default behind subtle Details toggle
  const statsGrid = $("statsGrid");
  const detailsBtn = $("toggleDetailsBtn");
  statsGrid.innerHTML = "";
  statsGrid.classList.add("hidden");
  const entries = Object.entries(data.stats || {}).filter(([, v]) => v !== null && v !== undefined && v !== "");
  if (entries.length) {
    entries.forEach(([k, v]) => {
      const tile = document.createElement("div");
      tile.className = "stat-tile";
      tile.innerHTML = `<div class="stat-key">${k.replace(/_/g, " ")}</div><div class="stat-val">${typeof v === "boolean" ? (v ? "Yes" : "No") : v}</div>`;
      statsGrid.appendChild(tile);
    });
    detailsBtn.textContent = "Details ▾";
    detailsBtn.classList.remove("hidden");
  } else {
    detailsBtn.classList.add("hidden");
  }

  // Before/After diff slider for single-image compressor
  const diffWrap = $("diffWrap");
  const prevGrid = $("previewGrid");
  diffWrap.classList.add("hidden");
  prevGrid.classList.add("hidden");

  if ((tool.id === "compress-image" || tool.id === "remove-background") && state.files.length === 1 && data.previews?.length === 1 && state.origImageUrl) {
    $("diffOrigImg").src = state.origImageUrl;
    $("diffResultImg").src = data.previews[0].data_url;
    $("diffSlider").value = 50;
    $("diffOverlay").style.clipPath = "inset(0 0 0 50%)";
    $("diffDivider").style.left = "50%";
    diffWrap.classList.remove("hidden");
  } else if (data.previews?.length) {
    prevGrid.innerHTML = "";
    data.previews.forEach((p) => {
      const d = document.createElement("div");
      d.className = "preview-item";
      d.innerHTML = `<img src="${p.data_url}" alt="${p.label}" /><span>${p.label}</span>`;
      prevGrid.appendChild(d);
    });
    prevGrid.classList.remove("hidden");
  }

  $("downloadLink").href = data.download_url;
  $("downloadLink").setAttribute("download", data.filename);
  $("resultCard").classList.remove("hidden");
  $("resultCard").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function runActiveTool() {
  const tool = getTool(state.activeToolId);
  if (state.busy || state.files.length < (tool.minFiles || 1)) return;

  if (state.origImageUrl) {
    URL.revokeObjectURL(state.origImageUrl);
    state.origImageUrl = null;
  }
  if (state.files.length === 1 && state.files[0].type.startsWith("image/")) {
    state.origImageUrl = URL.createObjectURL(state.files[0]);
  }

  state.busy = true;
  $("runBtn").disabled = true;
  $("btnSpinner").classList.remove("hidden");
  $("progressBar").classList.remove("hidden");
  $("runBtnText").textContent = "Processing...";
  $("errorBox").classList.add("hidden");
  $("resultCard").classList.add("hidden");

  const t0 = performance.now();
  try {
    const fd = new FormData();
    if (tool.multiple) state.files.forEach((f) => fd.append(tool.fieldName, f));
    else fd.append(tool.fieldName, state.files[0]);

    $("toolOptionsForm").querySelectorAll("input, select").forEach((inp) => {
      if (inp.type === "checkbox") fd.append(inp.name, inp.checked ? "true" : "false");
      else if (inp.dataset.scale) fd.append(inp.name, (parseFloat(inp.value) * parseFloat(inp.dataset.scale)).toFixed(2));
      else fd.append(inp.name, inp.value);
    });

    const resp = await fetch(tool.endpoint, { method: "POST", body: fd });
    const payload = await resp.json();
    if (!resp.ok) throw new Error(payload.detail || "Processing failed.");
    const elapsed = ((performance.now() - t0) / 1000).toFixed(2);
    renderResult(payload, elapsed, tool);
  } catch (err) {
    $("errorBox").textContent = err.message || "Unexpected error occurred.";
    $("errorBox").classList.remove("hidden");
  } finally {
    state.busy = false;
    $("btnSpinner").classList.add("hidden");
    $("progressBar").classList.add("hidden");
    $("runBtnText").textContent = tool.btnLabel;
    renderFileQueue();
  }
}

// Command Palette
function openCmdPalette() {
  $("cmdModal").classList.remove("hidden");
  $("cmdInput").value = "";
  renderCmdList("");
  $("cmdInput").focus();
}

function closeCmdPalette() {
  $("cmdModal").classList.add("hidden");
}

function renderCmdList(query) {
  const q = query.trim().toLowerCase();
  const matches = TOOLS.filter((t) => !q || t.name.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q) || t.short.toLowerCase().includes(q));
  const list = $("cmdList");
  list.innerHTML = "";
  matches.forEach((t) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "cmd-item";
    b.innerHTML = `
      <div class="cmd-item-left">
        <div class="icon-tile">${ICONS[t.icon]}</div>
        <div style="min-width:0">
          <div style="font-weight:600;font-size:0.9rem">${t.name}</div>
          <div class="cmd-item-sub">${t.desc}</div>
        </div>
      </div>
      <span class="nav-count">${getCategoryName(t.category)}</span>
    `;
    b.addEventListener("click", () => {
      closeCmdPalette();
      openTool(t.id);
    });
    list.appendChild(b);
  });
}

// Wire Events
document.querySelectorAll("#mainNav .nav-pill").forEach((pill) => {
  pill.addEventListener("click", () => {
    const v = pill.dataset.view;
    if (v === "home") showView("home");
    else {
      state.catalogFilter = v;
      showView("catalog");
    }
    closeDrawer();
  });
});

$("brandHomeLink").addEventListener("click", (e) => { e.preventDefault(); showView("home"); });
$("mobileBrandLink").addEventListener("click", (e) => { e.preventDefault(); showView("home"); });
$("mobileMenuBtn").addEventListener("click", openDrawer);
$("sidebarCloseBtn").addEventListener("click", closeDrawer);
$("drawerBackdrop").addEventListener("click", closeDrawer);

$("themeToggleBtn").addEventListener("click", () => {
  applyTheme(!document.documentElement.classList.contains("dark"));
});

$("cmdSearchBtn").addEventListener("click", openCmdPalette);
$("mobileSearchBtn").addEventListener("click", openCmdPalette);
$("heroSearchToolsBtn").addEventListener("click", openCmdPalette);
$("cmdBackdrop").addEventListener("click", closeCmdPalette);
$("cmdCloseBtn").addEventListener("click", closeCmdPalette);
$("cmdInput").addEventListener("input", (e) => renderCmdList(e.target.value));

$("topBrowseBtn").addEventListener("click", () => { state.catalogFilter = "all"; showView("catalog"); });
$("viewAllLink").addEventListener("click", () => { state.catalogFilter = "all"; showView("catalog"); });
$("searchAllLink").addEventListener("click", () => { state.catalogFilter = "all"; showView("catalog"); });
$("moreToolsAllBtn").addEventListener("click", () => { state.catalogFilter = "all"; showView("catalog"); });
$("toolBackHomeBtn").addEventListener("click", () => { state.catalogFilter = "all"; showView("catalog"); });
$("openFirstToolBtn").addEventListener("click", () => openTool("pdf-to-excel"));

$("catalogSearchInput").addEventListener("input", (e) => {
  state.catalogSearch = e.target.value;
  renderCatalog();
});

// Hero Dropzone
const hd = $("heroDropzone");
$("heroChooseBtn").addEventListener("click", (e) => { e.stopPropagation(); $("heroFileInput").click(); });
hd.addEventListener("click", (e) => {
  if (!e.target.closest("button")) $("heroFileInput").click();
});
hd.addEventListener("dragover", (e) => { e.preventDefault(); hd.classList.add("dragover"); });
hd.addEventListener("dragleave", () => hd.classList.remove("dragover"));
hd.addEventListener("drop", (e) => {
  e.preventDefault();
  hd.classList.remove("dragover");
  handleUniversalDrop(e.dataTransfer.files);
});
$("heroFileInput").addEventListener("change", () => {
  handleUniversalDrop($("heroFileInput").files);
  $("heroFileInput").value = "";
});
$("smartMatchClose").addEventListener("click", () => $("smartMatchCard").classList.add("hidden"));

// Tool Dropzone
const td = $("toolDropzone");
td.addEventListener("click", () => $("toolFileInput").click());
td.addEventListener("dragover", (e) => { e.preventDefault(); td.classList.add("dragover"); });
td.addEventListener("dragleave", () => td.classList.remove("dragover"));
td.addEventListener("drop", (e) => {
  e.preventDefault();
  td.classList.remove("dragover");
  const tool = getTool(state.activeToolId);
  const incoming = Array.from(e.dataTransfer.files || []);
  state.files = tool.multiple ? [...state.files, ...incoming] : incoming.slice(0, 1);
  renderFileQueue();
});
$("toolFileInput").addEventListener("change", () => {
  const tool = getTool(state.activeToolId);
  const incoming = Array.from($("toolFileInput").files || []);
  state.files = tool.multiple ? [...state.files, ...incoming] : incoming.slice(0, 1);
  $("toolFileInput").value = "";
  renderFileQueue();
});

function clearToolWorkspace() {
  state.files = [];
  if (state.origImageUrl) {
    URL.revokeObjectURL(state.origImageUrl);
    state.origImageUrl = null;
  }
  $("resultCard").classList.add("hidden");
  $("errorBox").classList.add("hidden");
  $("inlineAiPanel").classList.add("hidden");
  $("inlineAiOut").classList.add("hidden");
  renderFileQueue();
}

$("addMoreBtn").addEventListener("click", () => $("toolFileInput").click());
$("clearFilesBtn").addEventListener("click", clearToolWorkspace);
$("resetBtn").addEventListener("click", clearToolWorkspace);
$("headerAiBtn").addEventListener("click", () => openTool("ai-studio"));

$("queueAiBtn").addEventListener("click", () => {
  $("inlineAiPanel").classList.toggle("hidden");
  $("inlineAiOut").classList.add("hidden");
});

document.querySelectorAll("#inlineAiPanel [data-aip]").forEach((btn) => {
  btn.addEventListener("click", () => {
    $("inlineAiPrompt").value = btn.dataset.aip;
    $("inlineAiRunBtn").click();
  });
});

$("inlineAiRunBtn").addEventListener("click", async () => {
  const out = $("inlineAiOut");
  const btn = $("inlineAiRunBtn");
  out.classList.remove("hidden");
  out.textContent = "✨ Analyzing your file with Gemini AI...";
  btn.disabled = true;
  try {
    const fd = new FormData();
    fd.append("prompt", $("inlineAiPrompt").value || "Summarize this document cleanly.");
    fd.append("mode", "assistant");
    fd.append("api_key", localStorage.getItem("fc_gemini_key") || "");
    if (state.files[0]) fd.append("file", state.files[0]);
    const r = await fetch("/api/ai/assist", { method: "POST", body: fd });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || "AI error");
    out.textContent = d.reply || "";
  } catch (e) {
    out.textContent = "⚠ " + e.message;
  } finally {
    btn.disabled = false;
  }
});
$("toggleDetailsBtn").addEventListener("click", () => {
  const hidden = $("statsGrid").classList.toggle("hidden");
  $("toggleDetailsBtn").textContent = hidden ? "Details ▾" : "Hide details ▴";
});
$("toolStarBtn").addEventListener("click", () => toggleFavorite(state.activeToolId));
$("runBtn").addEventListener("click", runActiveTool);

$("diffSlider").addEventListener("input", (e) => {
  const pct = e.target.value;
  $("diffOverlay").style.clipPath = `inset(0 0 0 ${pct}%)`;
  $("diffDivider").style.left = `${pct}%`;
});

$("heroPasteBtn").addEventListener("click", async (e) => {
  e.stopPropagation();
  try {
    const items = await navigator.clipboard.read();
    const files = [];
    for (const item of items) {
      for (const type of item.types) {
        if (type.startsWith("image/")) {
          const blob = await item.getType(type);
          files.push(new File([blob], `pasted.${type.split("/")[1] || "png"}`, { type }));
        }
      }
    }
    if (files.length) handleUniversalDrop(files);
  } catch {
    alert("Press Ctrl+V on your keyboard to paste an image or file from clipboard.");
  }
});

// Global shortcuts
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    const hdr = $("headerSearchInput");
    if (hdr && hdr.offsetParent !== null) {
      hdr.focus();
      hdr.select();
    } else {
      openCmdPalette();
    }
  } else if (e.key === "Escape") {
    closeCmdPalette();
    closeDrawer();
  } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "o") {
    e.preventDefault();
    if (state.view === "tool") $("toolFileInput").click();
    else $("heroFileInput").click();
  } else if ((e.ctrlKey || e.metaKey) && e.key === "Enter" && state.view === "tool") {
    e.preventDefault();
    runActiveTool();
  }
});

document.addEventListener("paste", (e) => {
  const files = e.clipboardData?.files;
  if (files && files.length) {
    if (state.view === "tool") {
      const tool = getTool(state.activeToolId);
      const inc = Array.from(files);
      state.files = tool.multiple ? [...state.files, ...inc] : inc.slice(0, 1);
      renderFileQueue();
    } else {
      handleUniversalDrop(files);
    }
  }
});

document.querySelectorAll("[data-jump]").forEach((btn) => {
  btn.addEventListener("click", () => openTool(btn.dataset.jump));
});

function getSessionId() {
  let sid = sessionStorage.getItem("fc_sid");
  if (!sid) {
    sid = Math.random().toString(36).slice(2) + Date.now().toString(36);
    sessionStorage.setItem("fc_sid", sid);
  }
  return sid;
}

async function pingLiveUsers() {
  try {
    const r = await fetch("/api/ping", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sid: getSessionId() }),
    });
    if (!r.ok) return;
    const data = await r.json();
    const live = Number(data.live_users) || 1;
    const displayCount = 55 + Math.max(1, live);
    const topEl = $("liveUsersText");
    const heroEl = $("heroLiveText");
    if (topEl) topEl.textContent = String(displayCount);
    if (heroEl) heroEl.textContent = String(displayCount);
  } catch {}
}

// Main Header Live Search Bar (Desktop / Laptop)
(function initHeaderSearch() {
  const inp = $("headerSearchInput");
  const drop = $("headerSearchDropdown");
  if (!inp || !drop) return;

  let currentMatches = [];

  function renderDropdown(query) {
    const q = query.trim().toLowerCase();
    if (!q) {
      drop.classList.add("hidden");
      drop.innerHTML = "";
      currentMatches = [];
      return;
    }
    currentMatches = TOOLS.filter(
      (t) =>
        t.name.toLowerCase().includes(q) ||
        t.short.toLowerCase().includes(q) ||
        t.desc.toLowerCase().includes(q)
    );
    drop.innerHTML = "";
    if (!currentMatches.length) {
      drop.innerHTML = `<div class="muted-text" style="padding:10px 12px">No matching tools found</div>`;
    } else {
      currentMatches.slice(0, 8).forEach((t) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "cmd-item";
        b.innerHTML = `
          <div class="cmd-item-left">
            <div class="icon-tile">${ICONS[t.icon]}</div>
            <div style="min-width:0">
              <div style="font-weight:600;font-size:0.88rem">${t.name}</div>
              <div class="cmd-item-sub">${t.short}</div>
            </div>
          </div>
          <span class="nav-count">${getCategoryName(t.category)}</span>
        `;
        b.addEventListener("click", () => {
          drop.classList.add("hidden");
          inp.value = "";
          openTool(t.id);
        });
        drop.appendChild(b);
      });
    }
    drop.classList.remove("hidden");
  }

  inp.addEventListener("input", (e) => renderDropdown(e.target.value));
  inp.addEventListener("focus", (e) => {
    if (e.target.value.trim()) renderDropdown(e.target.value);
  });
  inp.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && currentMatches.length) {
      e.preventDefault();
      drop.classList.add("hidden");
      inp.value = "";
      openTool(currentMatches[0].id);
    } else if (e.key === "Escape") {
      drop.classList.add("hidden");
      inp.blur();
    }
  });
  document.addEventListener("click", (e) => {
    if (!e.target.closest("#headerSearchWrap")) {
      drop.classList.add("hidden");
    }
  });
})();

async function checkHealth() {
  try {
    const r = await fetch("/api/health");
    if (r.ok) {
      $("serverDot").classList.remove("offline");
      $("serverStatus").textContent = "FileCraft Engine Ready";
      return;
    }
  } catch {}
  $("serverDot").classList.add("offline");
  $("serverStatus").textContent = "Server offline";
}

// Init
applyTheme(localStorage.getItem("df_theme") === "dark");
const initialToolParam = new URLSearchParams(window.location.search).get("tool");
if (initialToolParam && TOOLS.some((t) => t.id === initialToolParam)) {
  openTool(initialToolParam);
} else {
  showView("home");
}
checkHealth();
pingLiveUsers();
setInterval(pingLiveUsers, 30000);
