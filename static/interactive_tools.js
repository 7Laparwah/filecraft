(function () {
  function fmtCurrency(n, cur = "₹") {
    const val = Number(n) || 0;
    if (cur === "₹") {
      return "₹" + Math.round(val).toLocaleString("en-IN");
    }
    return cur + val.toLocaleString("en-US", { maximumFractionDigits: 2 });
  }

  function donutSvg(primaryPct, colorA = "var(--brand-bg)", colorB = "var(--good)") {
    const p = Math.max(0, Math.min(100, primaryPct));
    const r = 42;
    const c = 2 * Math.PI * r;
    const dashA = (p / 100) * c;
    const dashB = c - dashA;
    return `
      <svg viewBox="0 0 110 110" class="calc-donut" aria-hidden="true">
        <circle cx="55" cy="55" r="${r}" fill="none" stroke="${colorB}" stroke-width="14"/>
        <circle cx="55" cy="55" r="${r}" fill="none" stroke="${colorA}" stroke-width="14"
          stroke-dasharray="${dashA.toFixed(1)} ${dashB.toFixed(1)}" transform="rotate(-90 55 55)"/>
      </svg>
    `;
  }

  function renderCalculatorShell(container, { inputsHtml, onUpdate }) {
    container.innerHTML = `
      <div class="calc-grid">
        <div class="card calc-inputs-card">${inputsHtml}</div>
        <div class="card calc-output-card" id="calcOutputPanel"></div>
      </div>
    `;
    const outputEl = container.querySelector("#calcOutputPanel");
    const update = () => onUpdate(container, outputEl);
    container.querySelectorAll("input, select").forEach((inp) => {
      inp.addEventListener("input", update);
      inp.addEventListener("change", update);
    });
    update();
  }

  function makeSliderField(id, label, min, max, step, val, suffix = "") {
    return `
      <div class="calc-field">
        <div class="calc-field-top">
          <label for="${id}">${label}</label>
          <div class="calc-num-wrap">
            <input type="number" id="${id}_num" value="${val}" min="${min}" max="${max}" step="${step}" />
            ${suffix ? `<span>${suffix}</span>` : ""}
          </div>
        </div>
        <input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}" />
      </div>
    `;
  }

  function syncPair(container, id) {
    const range = container.querySelector(`#${id}`);
    const num = container.querySelector(`#${id}_num`);
    if (!range || !num) return;
    range.addEventListener("input", () => { num.value = range.value; });
    num.addEventListener("input", () => { range.value = num.value; });
  }

  function renderSip(container, isStepUp) {
    const inputsHtml = `
      ${makeSliderField("sip_amt", "Monthly Investment", 500, 500000, 500, 10000, "₹")}
      ${isStepUp ? makeSliderField("sip_step", "Annual Step-up", 1, 50, 1, 10, "%") : ""}
      ${makeSliderField("sip_rate", "Expected Annual Return", 1, 30, 0.5, 12, "%")}
      ${makeSliderField("sip_yrs", "Time Period", 1, 40, 1, 10, "Yr")}
    `;
    renderCalculatorShell(container, {
      inputsHtml,
      onUpdate: (root, out) => {
        const monthly = Math.max(0, Number(root.querySelector("#sip_amt_num").value) || 0);
        const stepPct = isStepUp ? Math.max(0, Number(root.querySelector("#sip_step_num").value) || 0) : 0;
        const rate = Math.max(0, Number(root.querySelector("#sip_rate_num").value) || 0);
        const yrs = Math.max(1, Math.min(50, Number(root.querySelector("#sip_yrs_num").value) || 1));

        const r = rate / 100 / 12;
        let invested = 0;
        let balance = 0;
        let curMonthly = monthly;
        const rows = [];

        for (let y = 1; y <= yrs; y++) {
          for (let m = 1; m <= 12; m++) {
            invested += curMonthly;
            balance = (balance + curMonthly) * (1 + r);
          }
          rows.push({ y, invested, gains: balance - invested, total: balance });
          curMonthly = curMonthly * (1 + stepPct / 100);
        }

        const gains = Math.max(0, balance - invested);
        const invPct = balance > 0 ? (invested / balance) * 100 : 50;

        out.innerHTML = `
          <div class="calc-hero-stat">
            <span>Estimated Total Value</span>
            <strong>${fmtCurrency(balance)}</strong>
          </div>
          <div class="calc-donut-row">
            ${donutSvg(invPct)}
            <div class="calc-legend">
              <div><span class="leg-dot a"></span>Invested: <strong>${fmtCurrency(invested)}</strong></div>
              <div><span class="leg-dot b"></span>Est. Returns: <strong>${fmtCurrency(gains)}</strong></div>
              <div class="muted-text">Wealth Multiplier: <strong>${invested > 0 ? (balance / invested).toFixed(2) : "0"}x</strong></div>
            </div>
          </div>
          <div class="calc-table-wrap">
            <table class="calc-table">
              <thead><tr><th>Year</th><th>Invested</th><th>Returns</th><th>Total Value</th></tr></thead>
              <tbody>
                ${rows.map((rw) => `<tr><td>Yr ${rw.y}</td><td>${fmtCurrency(rw.invested)}</td><td>${fmtCurrency(rw.gains)}</td><td><strong>${fmtCurrency(rw.total)}</strong></td></tr>`).join("")}
              </tbody>
            </table>
          </div>
        `;
      },
    });
    syncPair(container, "sip_amt");
    if (isStepUp) syncPair(container, "sip_step");
    syncPair(container, "sip_rate");
    syncPair(container, "sip_yrs");
  }

  function renderEmi(container) {
    const inputsHtml = `
      ${makeSliderField("emi_p", "Loan Amount", 10000, 20000000, 10000, 1000000, "₹")}
      ${makeSliderField("emi_r", "Interest Rate (p.a.)", 1, 24, 0.1, 8.5, "%")}
      ${makeSliderField("emi_y", "Loan Tenure", 1, 35, 1, 10, "Yr")}
    `;
    renderCalculatorShell(container, {
      inputsHtml,
      onUpdate: (root, out) => {
        const P = Math.max(0, Number(root.querySelector("#emi_p_num").value) || 0);
        const annualR = Math.max(0, Number(root.querySelector("#emi_r_num").value) || 0);
        const yrs = Math.max(1, Math.min(40, Number(root.querySelector("#emi_y_num").value) || 1));
        const n = yrs * 12;
        const r = annualR / 100 / 12;

        const emi = r === 0 ? P / n : (P * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1);
        const totalPay = emi * n;
        const totalInt = Math.max(0, totalPay - P);
        const pPct = totalPay > 0 ? (P / totalPay) * 100 : 50;

        let bal = P;
        const yearly = [];
        for (let y = 1; y <= yrs; y++) {
          let yPrin = 0;
          let yInt = 0;
          for (let m = 1; m <= 12; m++) {
            const intM = bal * r;
            const prinM = Math.min(bal, emi - intM);
            yInt += intM;
            yPrin += prinM;
            bal = Math.max(0, bal - prinM);
          }
          yearly.push({ y, yPrin, yInt, bal });
        }

        out.innerHTML = `
          <div class="calc-hero-stat">
            <span>Monthly EMI</span>
            <strong>${fmtCurrency(emi)}</strong>
          </div>
          <div class="calc-donut-row">
            ${donutSvg(pPct)}
            <div class="calc-legend">
              <div><span class="leg-dot a"></span>Principal: <strong>${fmtCurrency(P)}</strong></div>
              <div><span class="leg-dot b"></span>Total Interest: <strong>${fmtCurrency(totalInt)}</strong></div>
              <div class="muted-text">Total Payable: <strong>${fmtCurrency(totalPay)}</strong></div>
            </div>
          </div>
          <div class="calc-table-wrap">
            <table class="calc-table">
              <thead><tr><th>Year</th><th>Principal Paid</th><th>Interest Paid</th><th>Balance</th></tr></thead>
              <tbody>
                ${yearly.map((rw) => `<tr><td>Yr ${rw.y}</td><td>${fmtCurrency(rw.yPrin)}</td><td>${fmtCurrency(rw.yInt)}</td><td><strong>${fmtCurrency(rw.bal)}</strong></td></tr>`).join("")}
              </tbody>
            </table>
          </div>
        `;
      },
    });
    syncPair(container, "emi_p");
    syncPair(container, "emi_r");
    syncPair(container, "emi_y");
  }

  function renderCompound(container) {
    const inputsHtml = `
      ${makeSliderField("ci_p", "Principal Amount", 1000, 10000000, 1000, 100000, "₹")}
      ${makeSliderField("ci_r", "Annual Interest Rate", 1, 30, 0.25, 10, "%")}
      ${makeSliderField("ci_t", "Time Period", 1, 40, 1, 8, "Yr")}
      <div class="field" style="margin-top:8px">
        <label for="ci_freq">Compounding Frequency</label>
        <select id="ci_freq">
          <option value="1" selected>Yearly (1x)</option>
          <option value="2">Half-Yearly (2x)</option>
          <option value="4">Quarterly (4x)</option>
          <option value="12">Monthly (12x)</option>
        </select>
      </div>
    `;
    renderCalculatorShell(container, {
      inputsHtml,
      onUpdate: (root, out) => {
        const P = Math.max(0, Number(root.querySelector("#ci_p_num").value) || 0);
        const r = Math.max(0, Number(root.querySelector("#ci_r_num").value) || 0) / 100;
        const t = Math.max(1, Math.min(50, Number(root.querySelector("#ci_t_num").value) || 1));
        const n = Number(root.querySelector("#ci_freq").value) || 1;

        const A = P * Math.pow(1 + r / n, n * t);
        const interest = Math.max(0, A - P);
        const pPct = A > 0 ? (P / A) * 100 : 50;

        const rows = [];
        for (let y = 1; y <= t; y++) {
          const val = P * Math.pow(1 + r / n, n * y);
          rows.push({ y, interest: val - P, total: val });
        }

        out.innerHTML = `
          <div class="calc-hero-stat">
            <span>Maturity Amount</span>
            <strong>${fmtCurrency(A)}</strong>
          </div>
          <div class="calc-donut-row">
            ${donutSvg(pPct)}
            <div class="calc-legend">
              <div><span class="leg-dot a"></span>Principal: <strong>${fmtCurrency(P)}</strong></div>
              <div><span class="leg-dot b"></span>Interest Earned: <strong>${fmtCurrency(interest)}</strong></div>
            </div>
          </div>
          <div class="calc-table-wrap">
            <table class="calc-table">
              <thead><tr><th>Year</th><th>Principal</th><th>Interest</th><th>Total</th></tr></thead>
              <tbody>
                ${rows.map((rw) => `<tr><td>Yr ${rw.y}</td><td>${fmtCurrency(P)}</td><td>${fmtCurrency(rw.interest)}</td><td><strong>${fmtCurrency(rw.total)}</strong></td></tr>`).join("")}
              </tbody>
            </table>
          </div>
        `;
      },
    });
    syncPair(container, "ci_p");
    syncPair(container, "ci_r");
    syncPair(container, "ci_t");
  }

  function renderRetirement(container) {
    const inputsHtml = `
      ${makeSliderField("ret_age_now", "Current Age", 18, 65, 1, 28, "Yr")}
      ${makeSliderField("ret_age_end", "Retirement Age", 40, 75, 1, 60, "Yr")}
      ${makeSliderField("ret_exp", "Current Monthly Expenses", 5000, 500000, 1000, 40000, "₹")}
      ${makeSliderField("ret_inf", "Expected Inflation", 2, 12, 0.5, 6, "%")}
      ${makeSliderField("ret_roi", "Expected Return (Pre-Retirement)", 4, 20, 0.5, 12, "%")}
      ${makeSliderField("ret_yrs", "Years After Retirement", 10, 40, 1, 25, "Yr")}
    `;
    renderCalculatorShell(container, {
      inputsHtml,
      onUpdate: (root, out) => {
        const ageNow = Number(root.querySelector("#ret_age_now_num").value) || 28;
        const ageRet = Math.max(ageNow + 1, Number(root.querySelector("#ret_age_end_num").value) || 60);
        const expNow = Number(root.querySelector("#ret_exp_num").value) || 40000;
        const inf = (Number(root.querySelector("#ret_inf_num").value) || 6) / 100;
        const roi = (Number(root.querySelector("#ret_roi_num").value) || 12) / 100;
        const postYrs = Number(root.querySelector("#ret_yrs_num").value) || 25;

        const yrsToRet = ageRet - ageNow;
        const futureMonthlyExp = expNow * Math.pow(1 + inf, yrsToRet);
        // Conservative real return post-retirement (~2% above inflation or 7.5% nominal)
        const postReal = Math.max(0.01, (1 + 0.08) / (1 + inf) - 1);
        const rM = postReal / 12;
        const nPost = postYrs * 12;
        const corpus = futureMonthlyExp * ((1 - Math.pow(1 + rM, -nPost)) / rM);

        const sipR = roi / 12;
        const sipN = yrsToRet * 12;
        const monthlySip = sipR === 0 ? corpus / sipN : (corpus * sipR) / ((Math.pow(1 + sipR, sipN) - 1) * (1 + sipR));

        out.innerHTML = `
          <div class="calc-hero-stat">
            <span>Required Retirement Corpus</span>
            <strong>${fmtCurrency(corpus)}</strong>
          </div>
          <div class="stats-grid" style="margin-top:14px">
            <div class="stat-tile"><div class="stat-key">Years to Retire</div><div class="stat-val">${yrsToRet} Years</div></div>
            <div class="stat-tile"><div class="stat-key">Monthly Exp. at Age ${ageRet}</div><div class="stat-val">${fmtCurrency(futureMonthlyExp)}</div></div>
            <div class="stat-tile"><div class="stat-key">Monthly SIP Needed</div><div class="stat-val" style="color:var(--brand)">${fmtCurrency(monthlySip)}</div></div>
          </div>
          <p class="muted-text" style="margin-top:10px">Assumes post-retirement portfolio earns 8% p.a. adjusted for ${Math.round(inf * 100)}% annual inflation over ${postYrs} retired years.</p>
        `;
      },
    });
    ["ret_age_now", "ret_age_end", "ret_exp", "ret_inf", "ret_roi", "ret_yrs"].forEach((id) => syncPair(container, id));
  }

  function renderProfitMargin(container) {
    const inputsHtml = `
      <div class="field"><label for="pm_cost">Cost Price (CP)</label><input type="number" id="pm_cost" value="1000" min="0" step="any" /></div>
      <div class="field"><label for="pm_sell">Selling Price (SP)</label><input type="number" id="pm_sell" value="1350" min="0" step="any" /></div>
      <div class="field"><label for="pm_qty">Quantity (optional)</label><input type="number" id="pm_qty" value="1" min="1" step="1" /></div>
    `;
    renderCalculatorShell(container, {
      inputsHtml,
      onUpdate: (root, out) => {
        const cp = Math.max(0, Number(root.querySelector("#pm_cost").value) || 0);
        const sp = Math.max(0, Number(root.querySelector("#pm_sell").value) || 0);
        const qty = Math.max(1, Number(root.querySelector("#pm_qty").value) || 1);

        const profitUnit = sp - cp;
        const totalProfit = profitUnit * qty;
        const marginPct = sp > 0 ? (profitUnit / sp) * 100 : 0;
        const markupPct = cp > 0 ? (profitUnit / cp) * 100 : 0;
        const costPct = sp > 0 ? Math.min(100, Math.max(0, (cp / sp) * 100)) : 100;

        out.innerHTML = `
          <div class="calc-hero-stat">
            <span>Net Profit (${qty} unit${qty > 1 ? "s" : ""})</span>
            <strong style="color:${totalProfit >= 0 ? "var(--good)" : "var(--bad)"}">${fmtCurrency(totalProfit)}</strong>
          </div>
          <div class="calc-donut-row">
            ${donutSvg(costPct, "var(--faint)", totalProfit >= 0 ? "var(--good)" : "var(--bad)")}
            <div class="calc-legend">
              <div><span class="leg-dot b"></span>Profit Margin: <strong>${marginPct.toFixed(2)}%</strong></div>
              <div><span class="leg-dot a"></span>Markup on Cost: <strong>${markupPct.toFixed(2)}%</strong></div>
              <div class="muted-text">Total Revenue: <strong>${fmtCurrency(sp * qty)}</strong></div>
            </div>
          </div>
        `;
      },
    });
  }

  function renderDiscount(container) {
    const inputsHtml = `
      <div class="field"><label for="dc_price">Original Price</label><input type="number" id="dc_price" value="2500" min="0" step="any" /></div>
      ${makeSliderField("dc_pct", "Discount %", 0, 95, 1, 20, "%")}
      ${makeSliderField("dc_tax", "Additional GST / Tax %", 0, 30, 0.5, 0, "%")}
    `;
    renderCalculatorShell(container, {
      inputsHtml,
      onUpdate: (root, out) => {
        const price = Math.max(0, Number(root.querySelector("#dc_price").value) || 0);
        const discPct = Math.max(0, Math.min(100, Number(root.querySelector("#dc_pct_num").value) || 0));
        const taxPct = Math.max(0, Number(root.querySelector("#dc_tax_num").value) || 0);

        const saved = price * (discPct / 100);
        const discounted = price - saved;
        const taxAmt = discounted * (taxPct / 100);
        const finalPrice = discounted + taxAmt;

        out.innerHTML = `
          <div class="calc-hero-stat">
            <span>Final Payable Price</span>
            <strong>${fmtCurrency(finalPrice)}</strong>
          </div>
          <div class="stats-grid" style="margin-top:14px">
            <div class="stat-tile"><div class="stat-key">You Save</div><div class="stat-val" style="color:var(--good)">${fmtCurrency(saved)}</div></div>
            <div class="stat-tile"><div class="stat-key">After Discount</div><div class="stat-val">${fmtCurrency(discounted)}</div></div>
            <div class="stat-tile"><div class="stat-key">Tax / GST</div><div class="stat-val">${fmtCurrency(taxAmt)}</div></div>
          </div>
        `;
      },
    });
    syncPair(container, "dc_pct");
    syncPair(container, "dc_tax");
  }

  function renderQrGenerator(container) {
    container.innerHTML = `
      <div class="calc-grid">
        <div class="card calc-inputs-card">
          <div class="field">
            <label for="qr_preset">Quick Preset</label>
            <select id="qr_preset">
              <option value="url">Website URL / Link</option>
              <option value="upi">UPI Payment Link</option>
              <option value="text">Plain Text / Phone</option>
              <option value="wifi">Wi-Fi Login</option>
            </select>
          </div>
          <div class="field">
            <label for="qr_content">Content / URL</label>
            <input type="text" id="qr_content" value="https://filecraft.app" placeholder="Enter URL, UPI ID, or text..." />
          </div>
          <div class="options-grid">
            <div class="field"><label for="qr_fg">QR Color</label><input type="color" id="qr_fg" value="#131316" style="height:40px;padding:3px" /></div>
            <div class="field"><label for="qr_bg">Background</label><input type="color" id="qr_bg" value="#ffffff" style="height:40px;padding:3px" /></div>
          </div>
          <button type="button" class="btn btn-primary" id="qrGenBtn" style="margin-top:8px">Generate QR Code</button>
          <div class="alert-error hidden" id="qrErr"></div>
        </div>
        <div class="card calc-output-card" id="qrOutCard" style="text-align:center">
          <div class="qr-preview-box" id="qrPreviewBox">
            <span class="muted-text">Generating QR preview...</span>
          </div>
          <div class="result-action-group" style="justify-content:center;margin-top:14px">
            <a id="qrDlPng" class="btn-download-unique hidden" href="#" download="qrcode.png">
              <span class="dl-text-wrap"><span class="dl-label">Download PNG</span><span class="dl-sub" id="qrPngSize">Ready</span></span>
            </a>
            <button type="button" class="btn btn-secondary hidden" id="qrDlSvg">Download SVG</button>
          </div>
        </div>
      </div>
    `;

    const preset = container.querySelector("#qr_preset");
    const content = container.querySelector("#qr_content");
    preset.addEventListener("change", () => {
      if (preset.value === "upi") content.value = "upi://pay?pa=yourname@upi&pn=BusinessName&cu=INR";
      else if (preset.value === "wifi") content.value = "WIFI:T:WPA;S:MyNetwork;P:MyPassword;;";
      else if (preset.value === "text") content.value = "Hello from FileCraft!";
      else content.value = "https://example.com";
      generate("png");
    });

    async function generate(fmt = "png") {
      const err = container.querySelector("#qrErr");
      err.classList.add("hidden");
      try {
        const resp = await fetch("/api/generate-qr", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            content: content.value,
            fill_color: container.querySelector("#qr_fg").value,
            back_color: container.querySelector("#qr_bg").value,
            box_size: 11,
            fmt,
          }),
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "QR error");

        if (fmt === "svg") {
          const a = document.createElement("a");
          a.href = data.download_url;
          a.download = data.filename;
          a.click();
          return;
        }

        container.querySelector("#qrPreviewBox").innerHTML = `<img src="${data.preview_url}" alt="Generated QR Code" style="max-width:220px;border-radius:12px;border:1px solid var(--border)" />`;
        const dl = container.querySelector("#qrDlPng");
        dl.href = data.download_url;
        dl.download = data.filename;
        dl.classList.remove("hidden");
        container.querySelector("#qrPngSize").textContent = data.size_human;
        container.querySelector("#qrDlSvg").classList.remove("hidden");
      } catch (e) {
        err.textContent = e.message;
        err.classList.remove("hidden");
      }
    }

    container.querySelector("#qrGenBtn").addEventListener("click", () => generate("png"));
    container.querySelector("#qrDlSvg").addEventListener("click", () => generate("svg"));
    generate("png");
  }

  function renderEmailSignature(container) {
    container.innerHTML = `
      <div class="calc-grid">
        <div class="card calc-inputs-card">
          <div class="card-top-row" style="margin-bottom:4px">
            <strong>Your Details</strong>
            <button type="button" class="btn btn-secondary btn-sm" id="esFillExample">Load Example</button>
          </div>
          <div class="options-grid">
            <div class="field"><label>Full Name</label><input type="text" id="es_name" value="" placeholder="e.g. Amit Verma" /></div>
            <div class="field"><label>Job Title</label><input type="text" id="es_role" value="" placeholder="e.g. Operations Manager" /></div>
            <div class="field"><label>Company</label><input type="text" id="es_co" value="" placeholder="e.g. Acme Solutions Pvt Ltd" /></div>
            <div class="field"><label>Phone</label><input type="text" id="es_phone" value="" placeholder="e.g. +91 98765 00000" /></div>
            <div class="field"><label>Email</label><input type="text" id="es_email" value="" placeholder="e.g. name@example.com" /></div>
            <div class="field"><label>Website</label><input type="text" id="es_web" value="" placeholder="e.g. https://example.com" /></div>
          </div>
          <div class="field" style="margin-top:8px">
            <label>Accent Color</label>
            <input type="color" id="es_color" value="#3a3fe6" style="height:38px;width:90px;padding:3px" />
          </div>
        </div>
        <div class="card calc-output-card">
          <div class="card-section-title">Live Signature Preview</div>
          <div id="esPreview" class="es-preview-box"></div>
          <div class="result-action-group" style="margin-top:16px">
            <button type="button" class="btn btn-primary" id="esCopyRich">Copy Signature</button>
            <button type="button" class="btn btn-secondary" id="esCopyHtml">Copy HTML</button>
          </div>
          <div id="esStatus" class="muted-text" style="margin-top:8px"></div>
        </div>
      </div>
    `;

    function buildHtml() {
      const name = container.querySelector("#es_name").value || "Your Name";
      const role = container.querySelector("#es_role").value || "Your Title";
      const co = container.querySelector("#es_co").value || "Company Name";
      const phone = container.querySelector("#es_phone").value || "+91 00000 00000";
      const email = container.querySelector("#es_email").value || "email@example.com";
      const web = container.querySelector("#es_web").value || "https://example.com";
      const color = container.querySelector("#es_color").value;
      return `<table cellpadding="0" cellspacing="0" style="font-family:Arial,sans-serif;font-size:13px;color:#131316;border-left:4px solid ${color};padding-left:14px;">
  <tr><td><strong style="font-size:16px;color:#131316;">${name}</strong></td></tr>
  <tr><td style="color:${color};font-weight:600;padding-bottom:6px;">${role} · ${co}</td></tr>
  <tr><td style="color:#555;">📞 ${phone} &nbsp;|&nbsp; ✉️ <a href="mailto:${email}" style="color:#555;text-decoration:none;">${email}</a></td></tr>
  <tr><td style="padding-top:2px;"><a href="${web}" style="color:${color};text-decoration:none;">${web}</a></td></tr>
</table>`;
    }

    const update = () => {
      container.querySelector("#esPreview").innerHTML = buildHtml();
    };
    container.querySelectorAll("input").forEach((i) => i.addEventListener("input", update));
    container.querySelector("#esFillExample").addEventListener("click", () => {
      container.querySelector("#es_name").value = "Amit Verma";
      container.querySelector("#es_role").value = "Operations Manager";
      container.querySelector("#es_co").value = "Acme Solutions Pvt Ltd";
      container.querySelector("#es_phone").value = "+91 98765 43210";
      container.querySelector("#es_email").value = "amit@example.com";
      container.querySelector("#es_web").value = "https://example.com";
      update();
    });
    update();

    container.querySelector("#esCopyHtml").addEventListener("click", async () => {
      await navigator.clipboard.writeText(buildHtml());
      container.querySelector("#esStatus").textContent = "✓ HTML signature copied to clipboard!";
    });

    container.querySelector("#esCopyRich").addEventListener("click", async () => {
      const html = buildHtml();
      try {
        await navigator.clipboard.write([
          new ClipboardItem({
            "text/html": new Blob([html], { type: "text/html" }),
            "text/plain": new Blob([container.querySelector("#esPreview").innerText], { type: "text/plain" }),
          }),
        ]);
        container.querySelector("#esStatus").textContent = "✓ Rich signature copied — paste directly into Gmail / Outlook!";
      } catch {
        await navigator.clipboard.writeText(html);
        container.querySelector("#esStatus").textContent = "✓ Signature HTML copied to clipboard!";
      }
    });
  }

  function renderInvoiceGenerator(container) {
    const today = new Date().toISOString().slice(0, 10);
    const GST_PRESETS = [0, 3, 5, 18, 40];

    container.innerHTML = `
      <div class="card">
        <div class="card-top-row" style="margin-bottom:14px">
          <strong>GST Bill / Invoice Details</strong>
          <div class="queue-btns">
            <button type="button" class="btn btn-ai-soft btn-sm" id="invAiToggle">✨ AI Fill Bill</button>
            <button type="button" class="btn btn-secondary btn-sm" id="invFillExample">Load Example</button>
            <button type="button" class="btn btn-ghost btn-sm" id="invClearAll">Clear Form</button>
          </div>
        </div>

        <div class="inline-ai-panel hidden" id="invAiBox" style="margin-bottom:14px">
          <div class="inline-ai-row">
            <input type="text" id="invAiInput" placeholder="e.g. Bill to Mehta Traders, 4 laptops @ 42000 18% GST, 2 printers @ 8500 18% GST, 5000 paid" />
            <button type="button" class="btn btn-primary btn-sm" id="invAiGo">✨ Fill with AI</button>
          </div>
          <div class="muted-text" id="invAiMsg" style="margin-top:6px"></div>
        </div>

        <div class="options-grid">
          <div class="field"><label>Invoice #</label><input type="text" id="inv_no" value="" placeholder="e.g. INV-2026-001" /></div>
          <div class="field"><label>Invoice Date</label><input type="text" id="inv_date" value="${today}" /></div>
          <div class="field"><label>Currency</label>
            <select id="inv_cur">
              <option value="₹" selected>INR (₹)</option>
              <option value="$">USD ($)</option>
              <option value="€">EUR (€)</option>
              <option value="£">GBP (£)</option>
            </select>
          </div>
          <div class="field">
            <label>Default GST Rate (%)</label>
            <div class="gst-preset-bar" id="invGstPresets">
              ${GST_PRESETS.map((r) => `<button type="button" class="preset-btn${r === 18 ? " active" : ""}" data-gst="${r}">${r}%</button>`).join("")}
              <input type="number" id="inv_tax" value="18" min="0" max="100" step="0.1" title="Enter custom GST %" placeholder="Custom %" class="gst-custom-inp" />
            </div>
          </div>
          <div class="field"><label>From (Your Business)</label><input type="text" id="inv_from" value="" placeholder="e.g. Apex Enterprises" /></div>
          <div class="field"><label>Your GSTIN (optional)</label><input type="text" id="inv_from_gstin" value="" placeholder="e.g. 27ABCDE1234F1Z5" /></div>
          <div class="field"><label>Your Address</label><input type="text" id="inv_from_addr" value="" placeholder="e.g. 12 MG Road, Pune" /></div>
          <div class="field"><label>Bill To (Client Name)</label><input type="text" id="inv_to" value="" placeholder="e.g. Horizon Traders" /></div>
          <div class="field"><label>Client GSTIN (optional)</label><input type="text" id="inv_to_gstin" value="" placeholder="e.g. 24XYZAB5678G1Z2" /></div>
          <div class="field"><label>Client Address</label><input type="text" id="inv_to_addr" value="" placeholder="e.g. 45 Ring Road, Ahmedabad" /></div>
        </div>

        <div style="margin-top:20px">
          <div class="card-top-row">
            <strong>Line Items (Qty · Rate · Taxable · GST % · Total)</strong>
            <button type="button" class="btn btn-secondary btn-sm" id="invAddItem">+ Add Item</button>
          </div>
          <div class="inv-items-header">
            <span>Description</span>
            <span>Qty</span>
            <span>Rate</span>
            <span>GST %</span>
            <span>Taxable</span>
            <span>Total</span>
            <span></span>
          </div>
          <div id="invItemsList" class="inv-items-list"></div>
        </div>

        <div class="options-grid" style="margin-top:14px">
          <div class="field"><label>Discount (%)</label><input type="number" id="inv_disc" value="0" min="0" max="100" step="0.5" /></div>
          <div class="field"><label>Amount Paid / Advance</label><input type="number" id="inv_paid" value="0" min="0" step="any" /></div>
          <div class="field"><label>Notes / Payment Terms</label><input type="text" id="inv_notes" value="" placeholder="e.g. Payment due within 15 days." /></div>
        </div>

        <div class="inv-summary-bar">
          <div>Taxable Total: <strong id="invTaxable">₹0.00</strong></div>
          <div>Total GST: <strong id="invTaxAmt">₹0.00</strong></div>
          <div>Grand Total: <strong id="invGrand">₹0.00</strong></div>
          <div>Total Balance: <strong id="invBalance" style="color:var(--brand);font-size:1.05rem">₹0.00</strong></div>
        </div>

        <div class="result-action-group" style="margin-top:16px">
          <button type="button" class="btn btn-secondary" id="invPreviewBtn">👁 Preview Bill</button>
          <button type="button" class="btn btn-primary" id="invGenBtn">Generate Invoice PDF</button>
          <a id="invDlLink" class="btn-download-unique hidden" href="#" download>
            <span class="dl-icon-wrap" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" width="17" height="17">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>
              </svg>
            </span>
            <span class="dl-text-wrap"><span class="dl-label">Download Invoice PDF</span><span class="dl-sub" id="invSizeTag">Ready</span></span>
          </a>
        </div>
        <div class="alert-error hidden" id="invErr"></div>
      </div>

      <!-- Live Printable Bill Preview Card -->
      <div class="card inv-preview-card hidden" id="invPreviewCard">
        <div class="card-top-row" style="margin-bottom:12px">
          <strong>Live Bill Preview</strong>
          <button type="button" class="btn btn-ghost btn-sm" id="invHidePreviewBtn">Hide Preview</button>
        </div>
        <div class="inv-paper" id="invPaperPreview"></div>
      </div>
    `;

    const items = [
      { desc: "", qty: 1, rate: 0, gst_mode: "18", gst_percent: 18 },
    ];

    function fmtMoney(val, cur) {
      const num = Number(val) || 0;
      return `${cur}${num.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    }

    function computeSummary() {
      const cur = container.querySelector("#inv_cur").value;
      const discPct = Math.max(0, Math.min(100, Number(container.querySelector("#inv_disc").value) || 0));
      const paid = Math.max(0, Number(container.querySelector("#inv_paid").value) || 0);

      let totalTaxable = 0;
      let totalGst = 0;
      const slabMap = {};

      const computedItems = items.map((it) => {
        const qty = Math.max(0, Number(it.qty) || 0);
        const rate = Math.max(0, Number(it.rate) || 0);
        const gstPct = Math.max(0, Number(it.gst_percent) || 0);
        const taxable = qty * rate;
        const taxableNet = taxable * (1 - discPct / 100);
        const gstAmt = taxableNet * (gstPct / 100);
        const rowTotal = taxableNet + gstAmt;

        totalTaxable += taxable;
        totalGst += gstAmt;
        if (gstPct > 0) {
          slabMap[gstPct] = (slabMap[gstPct] || 0) + gstAmt;
        }
        return { ...it, qty, rate, gstPct, taxable, gstAmt, rowTotal };
      });

      const discAmt = totalTaxable * (discPct / 100);
      const netTaxable = totalTaxable - discAmt;
      const grandTotal = netTaxable + totalGst;
      const balance = Math.max(0, grandTotal - paid);

      return { cur, discPct, discAmt, paid, totalTaxable, netTaxable, totalGst, grandTotal, balance, slabMap, computedItems };
    }

    function updatePreview() {
      const prevCard = container.querySelector("#invPreviewCard");
      if (prevCard.classList.contains("hidden")) return;

      const s = computeSummary();
      const invNo = container.querySelector("#inv_no").value.trim() || "INV-001";
      const invDate = container.querySelector("#inv_date").value.trim() || today;
      const fromName = container.querySelector("#inv_from").value.trim() || "Your Business Name";
      const fromGstin = container.querySelector("#inv_from_gstin").value.trim();
      const fromAddr = container.querySelector("#inv_from_addr").value.trim();
      const toName = container.querySelector("#inv_to").value.trim() || "Client Name";
      const toGstin = container.querySelector("#inv_to_gstin").value.trim();
      const toAddr = container.querySelector("#inv_to_addr").value.trim();
      const notes = container.querySelector("#inv_notes").value.trim();

      const slabRows = Object.keys(s.slabMap)
        .sort((a, b) => Number(a) - Number(b))
        .map((k) => `<div class="inv-p-sum-row"><span>GST @ ${k}%</span><span>${fmtMoney(s.slabMap[k], s.cur)}</span></div>`)
        .join("");

      container.querySelector("#invPaperPreview").innerHTML = `
        <div class="inv-p-head">
          <div>
            <h3>${fromName}</h3>
            ${fromGstin ? `<div><strong>GSTIN:</strong> ${fromGstin}</div>` : ""}
            ${fromAddr ? `<div>${fromAddr}</div>` : ""}
          </div>
          <div style="text-align:right">
            <div class="inv-p-badge">TAX INVOICE</div>
            <div><strong>#${invNo}</strong></div>
            <div>Date: ${invDate}</div>
          </div>
        </div>
        <div class="inv-p-billto">
          <div class="inv-p-lbl">BILL TO</div>
          <strong>${toName}</strong>
          ${toGstin ? `<div>GSTIN: ${toGstin}</div>` : ""}
          ${toAddr ? `<div>${toAddr}</div>` : ""}
        </div>
        <table class="inv-p-table">
          <thead>
            <tr>
              <th>#</th><th>Description</th><th class="r">Qty</th><th class="r">Rate</th><th class="r">Taxable</th><th class="r">GST %</th><th class="r">Total</th>
            </tr>
          </thead>
          <tbody>
            ${s.computedItems.map((it, i) => `
              <tr>
                <td>${i + 1}</td>
                <td>${it.desc || "Item"}</td>
                <td class="r">${it.qty}</td>
                <td class="r">${fmtMoney(it.rate, s.cur)}</td>
                <td class="r">${fmtMoney(it.taxable, s.cur)}</td>
                <td class="r">${it.gstPct}%</td>
                <td class="r"><strong>${fmtMoney(it.rowTotal, s.cur)}</strong></td>
              </tr>
            `).join("")}
          </tbody>
        </table>
        <div class="inv-p-totals">
          <div class="inv-p-sum-row"><span>Taxable Amount</span><span>${fmtMoney(s.totalTaxable, s.cur)}</span></div>
          ${s.discPct > 0 ? `<div class="inv-p-sum-row"><span>Discount (${s.discPct}%)</span><span>- ${fmtMoney(s.discAmt, s.cur)}</span></div>` : ""}
          ${slabRows}
          <div class="inv-p-sum-row"><strong>Grand Total</strong><strong>${fmtMoney(s.grandTotal, s.cur)}</strong></div>
          ${s.paid > 0 ? `<div class="inv-p-sum-row"><span>Amount Paid</span><span>- ${fmtMoney(s.paid, s.cur)}</span></div>` : ""}
          <div class="inv-p-sum-row inv-p-balance"><strong>Total Balance</strong><strong>${fmtMoney(s.balance, s.cur)}</strong></div>
        </div>
        ${notes ? `<div class="inv-p-notes"><strong>Notes:</strong> ${notes}</div>` : ""}
      `;
    }

    function calcTotals() {
      const s = computeSummary();
      container.querySelector("#invTaxable").textContent = fmtMoney(s.netTaxable, s.cur);
      container.querySelector("#invTaxAmt").textContent = fmtMoney(s.totalGst, s.cur);
      container.querySelector("#invGrand").textContent = fmtMoney(s.grandTotal, s.cur);
      container.querySelector("#invBalance").textContent = fmtMoney(s.balance, s.cur);

      // Update per-row live Taxable & Total cells
      const rows = container.querySelectorAll(".inv-item-row");
      rows.forEach((row, idx) => {
        const it = s.computedItems[idx];
        if (!it) return;
        const taxCell = row.querySelector("[data-cell='taxable']");
        const totCell = row.querySelector("[data-cell='total']");
        if (taxCell) taxCell.textContent = fmtMoney(it.taxable, s.cur);
        if (totCell) totCell.textContent = fmtMoney(it.rowTotal, s.cur);
      });
      updatePreview();
    }

    function renderItems() {
      const wrap = container.querySelector("#invItemsList");
      wrap.innerHTML = "";
      items.forEach((it, idx) => {
        const row = document.createElement("div");
        row.className = "inv-item-row";
        const isPreset = GST_PRESETS.includes(Number(it.gst_percent)) && it.gst_mode !== "custom";
        const selVal = isPreset ? String(Number(it.gst_percent)) : "custom";

        row.innerHTML = `
          <input type="text" value="${it.desc}" placeholder="e.g. Service / Product name" data-k="desc" />
          <input type="number" value="${it.qty}" min="0" step="any" placeholder="Qty" data-k="qty" />
          <input type="number" value="${it.rate || ""}" min="0" step="any" placeholder="0.00" data-k="rate" />
          <div class="inv-gst-cell">
            <select data-k="gst_mode">
              ${GST_PRESETS.map((r) => `<option value="${r}"${selVal === String(r) ? " selected" : ""}>${r}%</option>`).join("")}
              <option value="custom"${selVal === "custom" ? " selected" : ""}>Custom</option>
            </select>
            <input type="number" class="${selVal === "custom" ? "" : "hidden"}" value="${it.gst_percent}" min="0" max="100" step="0.1" placeholder="%" data-k="gst_custom" />
          </div>
          <div class="inv-calc-cell" data-cell="taxable">0.00</div>
          <div class="inv-calc-cell strong" data-cell="total">0.00</div>
          <button type="button" class="mini-btn del" title="Delete item">✕</button>
        `;

        const gstSel = row.querySelector("[data-k='gst_mode']");
        const gstInp = row.querySelector("[data-k='gst_custom']");

        gstSel.addEventListener("change", () => {
          if (gstSel.value === "custom") {
            it.gst_mode = "custom";
            gstInp.classList.remove("hidden");
            gstInp.focus();
          } else {
            it.gst_mode = gstSel.value;
            it.gst_percent = Number(gstSel.value);
            gstInp.value = it.gst_percent;
            gstInp.classList.add("hidden");
          }
          calcTotals();
        });

        gstInp.addEventListener("input", () => {
          it.gst_percent = Math.max(0, Number(gstInp.value) || 0);
          calcTotals();
        });

        row.querySelectorAll("input[data-k='desc'], input[data-k='qty'], input[data-k='rate']").forEach((inp) => {
          inp.addEventListener("input", () => {
            it[inp.dataset.k] = inp.dataset.k === "desc" ? inp.value : Math.max(0, Number(inp.value) || 0);
            calcTotals();
          });
        });

        row.querySelector("button").addEventListener("click", () => {
          if (items.length > 1) {
            items.splice(idx, 1);
            renderItems();
          }
        });
        wrap.appendChild(row);
      });
      calcTotals();
    }

    // Global GST preset bar updates default + applies to items
    const presetBar = container.querySelector("#invGstPresets");
    const globalGstInp = container.querySelector("#inv_tax");
    presetBar.querySelectorAll("button[data-gst]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = Number(btn.dataset.gst);
        globalGstInp.value = val;
        presetBar.querySelectorAll("button[data-gst]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        items.forEach((it) => {
          it.gst_mode = String(val);
          it.gst_percent = val;
        });
        renderItems();
      });
    });

    globalGstInp.addEventListener("input", () => {
      const val = Math.max(0, Number(globalGstInp.value) || 0);
      presetBar.querySelectorAll("button[data-gst]").forEach((b) => {
        b.classList.toggle("active", Number(b.dataset.gst) === val);
      });
      const isPreset = GST_PRESETS.includes(val);
      items.forEach((it) => {
        it.gst_mode = isPreset ? String(val) : "custom";
        it.gst_percent = val;
      });
      renderItems();
    });

    container.querySelector("#invAddItem").addEventListener("click", () => {
      const defGst = Math.max(0, Number(globalGstInp.value) || 0);
      items.push({
        desc: "",
        qty: 1,
        rate: 0,
        gst_mode: GST_PRESETS.includes(defGst) ? String(defGst) : "custom",
        gst_percent: defGst,
      });
      renderItems();
    });

    container.querySelector("#invFillExample").addEventListener("click", () => {
      container.querySelector("#inv_no").value = "INV-2026-101";
      container.querySelector("#inv_from").value = "Apex Business Solutions";
      container.querySelector("#inv_from_gstin").value = "27AABCU9603R1ZM";
      container.querySelector("#inv_from_addr").value = "12 MG Road, Pune";
      container.querySelector("#inv_to").value = "Horizon Retail Pvt Ltd";
      container.querySelector("#inv_to_gstin").value = "24AAACR5055K1Z1";
      container.querySelector("#inv_to_addr").value = "45 Ring Road, Surat";
      container.querySelector("#inv_notes").value = "Thank you for your business. Payment due within 15 days.";
      container.querySelector("#inv_paid").value = "5000";
      items.length = 0;
      items.push(
        { desc: "Software Consulting", qty: 1, rate: 20000, gst_mode: "18", gst_percent: 18 },
        { desc: "Printed Packaging Material", qty: 10, rate: 450, gst_mode: "5", gst_percent: 5 }
      );
      renderItems();
    });

    container.querySelector("#invClearAll").addEventListener("click", () => {
      ["#inv_no", "#inv_from", "#inv_from_gstin", "#inv_from_addr", "#inv_to", "#inv_to_gstin", "#inv_to_addr", "#inv_notes"].forEach((s) => {
        container.querySelector(s).value = "";
      });
      container.querySelector("#inv_disc").value = "0";
      container.querySelector("#inv_paid").value = "0";
      container.querySelector("#invDlLink").classList.add("hidden");
      items.length = 0;
      items.push({ desc: "", qty: 1, rate: 0, gst_mode: "18", gst_percent: 18 });
      renderItems();
    });

    ["#inv_cur", "#inv_disc", "#inv_paid"].forEach((sel) => {
      container.querySelector(sel).addEventListener("input", calcTotals);
      container.querySelector(sel).addEventListener("change", calcTotals);
    });
    ["#inv_no", "#inv_date", "#inv_from", "#inv_from_gstin", "#inv_from_addr", "#inv_to", "#inv_to_gstin", "#inv_to_addr", "#inv_notes"].forEach((sel) => {
      container.querySelector(sel).addEventListener("input", updatePreview);
    });

    container.querySelector("#invPreviewBtn").addEventListener("click", () => {
      const card = container.querySelector("#invPreviewCard");
      const wasHidden = card.classList.toggle("hidden");
      container.querySelector("#invPreviewBtn").textContent = wasHidden ? "👁 Preview Bill" : "Hide Preview";
      if (!wasHidden) {
        updatePreview();
        card.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
    container.querySelector("#invHidePreviewBtn").addEventListener("click", () => {
      container.querySelector("#invPreviewCard").classList.add("hidden");
      container.querySelector("#invPreviewBtn").textContent = "👁 Preview Bill";
    });

    container.querySelector("#invGenBtn").addEventListener("click", async () => {
      const err = container.querySelector("#invErr");
      err.classList.add("hidden");
      try {
        const resp = await fetch("/api/generate-invoice", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            invoice_no: container.querySelector("#inv_no").value || "INV-001",
            invoice_date: container.querySelector("#inv_date").value,
            currency: container.querySelector("#inv_cur").value,
            tax_percent: Number(globalGstInp.value) || 0,
            discount_percent: Number(container.querySelector("#inv_disc").value) || 0,
            amount_paid: Number(container.querySelector("#inv_paid").value) || 0,
            from_name: container.querySelector("#inv_from").value || "Seller / Business",
            from_gstin: container.querySelector("#inv_from_gstin").value,
            from_address: container.querySelector("#inv_from_addr").value,
            to_name: container.querySelector("#inv_to").value || "Customer",
            to_gstin: container.querySelector("#inv_to_gstin").value,
            to_address: container.querySelector("#inv_to_addr").value,
            notes: container.querySelector("#inv_notes").value,
            items: items.map((it) => ({
              desc: it.desc,
              qty: Number(it.qty) || 0,
              rate: Number(it.rate) || 0,
              gst_percent: Number(it.gst_percent) || 0,
            })),
          }),
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "Invoice generation failed");
        const dl = container.querySelector("#invDlLink");
        dl.href = data.download_url;
        dl.download = data.filename;
        container.querySelector("#invSizeTag").textContent = data.output_size_human;
        dl.classList.remove("hidden");
      } catch (e) {
        err.textContent = e.message;
        err.classList.remove("hidden");
      }
    });

    renderItems();

    // AI Fill Bill handler
    container.querySelector("#invAiToggle").addEventListener("click", () => {
      container.querySelector("#invAiBox").classList.toggle("hidden");
    });
    container.querySelector("#invAiGo").addEventListener("click", async () => {
      const msg = container.querySelector("#invAiMsg");
      const txt = container.querySelector("#invAiInput").value.trim();
      if (!txt) {
        msg.textContent = "Please describe your bill items first.";
        return;
      }
      msg.textContent = "✨ Extracting GST bill details with Gemini AI...";
      try {
        const fd = new FormData();
        fd.append("prompt", txt);
        fd.append("mode", "parse_invoice");
        fd.append("api_key", localStorage.getItem("fc_gemini_key") || "");
        const resp = await fetch("/api/ai/assist", { method: "POST", body: fd });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "AI parse failed");
        const inv = data.invoice_data || {};
        if (inv.invoice_no) container.querySelector("#inv_no").value = inv.invoice_no;
        if (inv.from_name) container.querySelector("#inv_from").value = inv.from_name;
        if (inv.from_gstin) container.querySelector("#inv_from_gstin").value = inv.from_gstin;
        if (inv.from_address) container.querySelector("#inv_from_addr").value = inv.from_address;
        if (inv.to_name) container.querySelector("#inv_to").value = inv.to_name;
        if (inv.to_gstin) container.querySelector("#inv_to_gstin").value = inv.to_gstin;
        if (inv.to_address) container.querySelector("#inv_to_addr").value = inv.to_address;
        if (inv.notes) container.querySelector("#inv_notes").value = inv.notes;
        if (inv.discount_percent !== undefined) container.querySelector("#inv_disc").value = inv.discount_percent;
        if (inv.amount_paid !== undefined) container.querySelector("#inv_paid").value = inv.amount_paid;
        if (Array.isArray(inv.items) && inv.items.length) {
          items.length = 0;
          inv.items.forEach((it) => {
            const g = Number(it.gst_percent ?? inv.tax_percent ?? 18);
            items.push({
              desc: String(it.desc || ""),
              qty: Number(it.qty) || 1,
              rate: Number(it.rate) || 0,
              gst_mode: GST_PRESETS.includes(g) ? String(g) : "custom",
              gst_percent: g,
            });
          });
        }
        renderItems();
        msg.textContent = "✓ GST bill auto-filled by Gemini AI!";
      } catch (e) {
        msg.textContent = "⚠ " + e.message;
      }
    });
  }

  function renderAiStudio(container) {
    container.innerHTML = `
      <div class="calc-grid">
        <div class="card calc-inputs-card">
          <div class="ai-status-bar">
            <span id="aiConnBadge">Checking Gemini AI...</span>
            <button type="button" class="btn btn-ghost btn-sm" id="aiKeyToggleBtn">🔑 API Key</button>
          </div>

          <div class="field hidden" id="aiKeyWrap">
            <label for="aiUserKey">Google Gemini API Key (optional override)</label>
            <div class="inline-ai-row">
              <input type="password" id="aiUserKey" placeholder="Paste Gemini API key (saved locally in browser)..." />
              <button type="button" class="btn btn-secondary btn-sm" id="aiKeySaveBtn">Save</button>
            </div>
          </div>

          <div class="field">
            <label>Attach Document (optional — PDF, Word, Excel, CSV, TXT, or Image)</label>
            <input type="file" id="aiFileInp" accept=".pdf,.docx,.xlsx,.xlsm,.csv,.txt,.md,.jpg,.jpeg,.png,.webp" />
          </div>

          <div class="field">
            <label for="aiPromptInp">What do you want AI to do?</label>
            <textarea id="aiPromptInp" class="ai-prompt-box" placeholder="Examples:
• Write a formal experience letter / leave application and export as PDF
• Summarize this uploaded PDF invoice & extract total amounts
• Rewrite this text professionally in Hindi or English
• Which FileCraft tool should I use to shrink my photo under 100 KB?"></textarea>
          </div>

          <div class="inline-ai-chips">
            <button type="button" class="preset-btn" data-p="Summarize the attached document clearly with key numbers and bullet points.">✨ Summarize File</button>
            <button type="button" class="preset-btn" data-p="Write a clean, professional business letter for: ">📝 Write Letter</button>
            <button type="button" class="preset-btn" data-p="Fix grammar, spelling, and polish this text cleanly: ">🔧 Proofread</button>
            <button type="button" class="preset-btn" data-p="Translate this into simple Hindi and English cleanly: ">🌐 Translate</button>
          </div>

          <div class="result-action-group">
            <button type="button" class="btn btn-primary" id="aiRunBtn">✨ Ask Gemini AI</button>
            <button type="button" class="btn btn-secondary" id="aiRouteBtn" title="Find and open best FileCraft tool">🧭 Smart Tool Finder</button>
          </div>
          <div class="alert-error hidden" id="aiErrBox"></div>
        </div>

        <div class="card calc-output-card">
          <div class="card-top-row" style="margin-bottom:4px">
            <strong>AI Document Output (Editable)</strong>
            <input type="text" id="aiDocTitle" value="AI_Document" style="width:170px;padding:5px 8px;border-radius:8px;border:1px solid var(--border);background:var(--bg-subtle);color:var(--fg);font-size:0.82rem" />
          </div>
          <textarea id="aiOutputArea" class="ai-output-editor" placeholder="AI response or generated document will appear here. You can edit it freely and export as PDF, Word (.docx), or TXT!"></textarea>

          <div id="aiSuggestBar" class="hidden" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
            <span class="muted-text">Suggested tool:</span>
            <button type="button" class="btn btn-ai-soft btn-sm" id="aiJumpToolBtn">Open Tool →</button>
          </div>

          <div class="result-action-group">
            <button type="button" class="btn btn-primary btn-sm" id="aiExportPdf">⬇ Export PDF</button>
            <button type="button" class="btn btn-secondary btn-sm" id="aiExportDocx">⬇ Export Word (.docx)</button>
            <button type="button" class="btn btn-secondary btn-sm" id="aiExportTxt">⬇ Export TXT</button>
            <button type="button" class="btn btn-ghost btn-sm" id="aiCopyOut">📋 Copy</button>
          </div>
          <div class="muted-text" id="aiExportMsg"></div>
        </div>
      </div>
    `;

    const badge = container.querySelector("#aiConnBadge");
    const keyInp = container.querySelector("#aiUserKey");
    keyInp.value = localStorage.getItem("fc_gemini_key") || "";

    async function refreshStatus() {
      try {
        const r = await fetch("/api/ai/status");
        const d = await r.json();
        if (d.configured) {
          badge.innerHTML = `<span style="color:var(--good);font-weight:700">● Gemini AI Connected</span> <span class="muted-text">(${d.model})</span>`;
        } else if (localStorage.getItem("fc_gemini_key")) {
          badge.innerHTML = `<span style="color:var(--good);font-weight:700">● Using Local Browser Key</span>`;
        } else {
          badge.innerHTML = `<span style="color:var(--bad);font-weight:600">● API Key Needed</span>`;
          container.querySelector("#aiKeyWrap").classList.remove("hidden");
        }
      } catch {
        badge.textContent = "AI status unavailable";
      }
    }
    refreshStatus();

    container.querySelector("#aiKeyToggleBtn").addEventListener("click", () => {
      container.querySelector("#aiKeyWrap").classList.toggle("hidden");
    });
    container.querySelector("#aiKeySaveBtn").addEventListener("click", () => {
      localStorage.setItem("fc_gemini_key", keyInp.value.trim());
      container.querySelector("#aiKeyWrap").classList.add("hidden");
      refreshStatus();
    });

    container.querySelectorAll("[data-p]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = container.querySelector("#aiPromptInp");
        box.value = btn.dataset.p;
        box.focus();
      });
    });

    let lastSuggestedTool = "";

    async function runAi(mode) {
      const err = container.querySelector("#aiErrBox");
      const out = container.querySelector("#aiOutputArea");
      const msg = container.querySelector("#aiExportMsg");
      const runBtn = container.querySelector("#aiRunBtn");
      err.classList.add("hidden");
      msg.textContent = "";
      runBtn.disabled = true;
      runBtn.textContent = "✨ Thinking...";

      try {
        const fd = new FormData();
        fd.append("prompt", container.querySelector("#aiPromptInp").value);
        fd.append("mode", mode);
        fd.append("api_key", localStorage.getItem("fc_gemini_key") || "");
        const fileEl = container.querySelector("#aiFileInp");
        if (fileEl.files && fileEl.files[0]) {
          fd.append("file", fileEl.files[0]);
        }

        const resp = await fetch("/api/ai/assist", { method: "POST", body: fd });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "AI request failed");

        if (data.doc_title) container.querySelector("#aiDocTitle").value = data.doc_title;
        out.value = data.reply || "";

        const sugBar = container.querySelector("#aiSuggestBar");
        lastSuggestedTool = data.suggested_tool || "";
        if (lastSuggestedTool && lastSuggestedTool !== "ai-studio") {
          container.querySelector("#aiJumpToolBtn").textContent = `Open ${lastSuggestedTool} →`;
          sugBar.classList.remove("hidden");
        } else {
          sugBar.classList.add("hidden");
        }
      } catch (e) {
        err.textContent = e.message;
        err.classList.remove("hidden");
      } finally {
        runBtn.disabled = false;
        runBtn.textContent = "✨ Ask Gemini AI";
      }
    }

    container.querySelector("#aiRunBtn").addEventListener("click", () => runAi("assistant"));
    container.querySelector("#aiRouteBtn").addEventListener("click", () => runAi("route_tool"));
    container.querySelector("#aiJumpToolBtn").addEventListener("click", () => {
      if (lastSuggestedTool && typeof window.filecraftOpenTool === "function") {
        window.filecraftOpenTool(lastSuggestedTool);
      }
    });

    async function exportDoc(fmt) {
      const msg = container.querySelector("#aiExportMsg");
      const err = container.querySelector("#aiErrBox");
      err.classList.add("hidden");
      try {
        const resp = await fetch("/api/ai/export", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            title: container.querySelector("#aiDocTitle").value,
            content: container.querySelector("#aiOutputArea").value,
            fmt,
          }),
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || "Export failed");
        const a = document.createElement("a");
        a.href = data.download_url;
        a.download = data.filename;
        a.click();
        msg.textContent = `✓ Downloaded ${data.filename} (${data.output_size_human})`;
      } catch (e) {
        err.textContent = e.message;
        err.classList.remove("hidden");
      }
    }

    container.querySelector("#aiExportPdf").addEventListener("click", () => exportDoc("pdf"));
    container.querySelector("#aiExportDocx").addEventListener("click", () => exportDoc("docx"));
    container.querySelector("#aiExportTxt").addEventListener("click", () => exportDoc("txt"));
    container.querySelector("#aiCopyOut").addEventListener("click", async () => {
      await navigator.clipboard.writeText(container.querySelector("#aiOutputArea").value);
      container.querySelector("#aiExportMsg").textContent = "✓ Copied to clipboard!";
    });
  }

  window.renderInteractiveTool = function (toolId, container) {
    switch (toolId) {
      case "ai-studio": return renderAiStudio(container);
      case "sip-calculator": return renderSip(container, false);
      case "stepup-sip": return renderSip(container, true);
      case "emi-calculator": return renderEmi(container);
      case "compound-interest": return renderCompound(container);
      case "retirement-planner": return renderRetirement(container);
      case "profit-margin": return renderProfitMargin(container);
      case "discount-calculator": return renderDiscount(container);
      case "qr-generator": return renderQrGenerator(container);
      case "email-signature": return renderEmailSignature(container);
      case "invoice-generator": return renderInvoiceGenerator(container);
      default: container.innerHTML = "";
    }
  };
})();
