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
          <div class="options-grid">
            <div class="field"><label>Full Name</label><input type="text" id="es_name" value="Rahul Sharma" /></div>
            <div class="field"><label>Job Title</label><input type="text" id="es_role" value="Managing Director" /></div>
            <div class="field"><label>Company</label><input type="text" id="es_co" value="Rahul Logistics" /></div>
            <div class="field"><label>Phone</label><input type="text" id="es_phone" value="+91 98765 43210" /></div>
            <div class="field"><label>Email</label><input type="text" id="es_email" value="contact@company.com" /></div>
            <div class="field"><label>Website</label><input type="text" id="es_web" value="https://company.com" /></div>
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
      const name = container.querySelector("#es_name").value;
      const role = container.querySelector("#es_role").value;
      const co = container.querySelector("#es_co").value;
      const phone = container.querySelector("#es_phone").value;
      const email = container.querySelector("#es_email").value;
      const web = container.querySelector("#es_web").value;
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
    container.innerHTML = `
      <div class="card">
        <div class="options-grid">
          <div class="field"><label>Invoice #</label><input type="text" id="inv_no" value="INV-2026-001" /></div>
          <div class="field"><label>Invoice Date</label><input type="text" id="inv_date" value="${today}" /></div>
          <div class="field"><label>Currency</label>
            <select id="inv_cur">
              <option value="₹" selected>INR (₹)</option>
              <option value="$">USD ($)</option>
              <option value="€">EUR (€)</option>
              <option value="£">GBP (£)</option>
            </select>
          </div>
          <div class="field"><label>Tax / GST (%)</label><input type="number" id="inv_tax" value="18" min="0" max="50" step="0.5" /></div>
          <div class="field"><label>From (Your Business)</label><input type="text" id="inv_from" value="Rahul Logistics" /></div>
          <div class="field"><label>Bill To (Client Name)</label><input type="text" id="inv_to" value="Saurashtra Enviro Projects Pvt Ltd" /></div>
          <div class="field"><label>Your Address</label><input type="text" id="inv_from_addr" value="Indra Jyoti Colony, Katni" /></div>
          <div class="field"><label>Client Address</label><input type="text" id="inv_to_addr" value="Ring Road, Surat" /></div>
        </div>

        <div style="margin-top:18px">
          <div class="card-top-row">
            <strong>Line Items</strong>
            <button type="button" class="btn btn-secondary btn-sm" id="invAddItem">+ Add Item</button>
          </div>
          <div id="invItemsList" class="inv-items-list"></div>
        </div>

        <div class="inv-summary-bar">
          <div>Subtotal: <strong id="invSub">₹0</strong></div>
          <div>Tax: <strong id="invTaxAmt">₹0</strong></div>
          <div>Grand Total: <strong id="invGrand" style="color:var(--brand)">₹0</strong></div>
        </div>

        <div class="field" style="margin-top:12px">
          <label>Notes / Payment Terms</label>
          <input type="text" id="inv_notes" value="Thank you for your business. Payment due within 15 days." />
        </div>

        <div class="result-action-group" style="margin-top:16px">
          <button type="button" class="btn btn-primary" id="invGenBtn">Generate Invoice PDF</button>
          <a id="invDlLink" class="btn-download-unique hidden" href="#" download>
            <span class="dl-text-wrap"><span class="dl-label">Download Invoice PDF</span><span class="dl-sub" id="invSizeTag">Ready</span></span>
          </a>
        </div>
        <div class="alert-error hidden" id="invErr"></div>
      </div>
    `;

    const items = [
      { desc: "Transportation Services", qty: 1, rate: 25000 },
      { desc: "Loading & Handling Charges", qty: 2, rate: 1500 },
    ];

    function calcTotals() {
      const cur = container.querySelector("#inv_cur").value;
      const tax = Math.max(0, Number(container.querySelector("#inv_tax").value) || 0);
      const sub = items.reduce((s, it) => s + (Number(it.qty) || 0) * (Number(it.rate) || 0), 0);
      const tAmt = sub * (tax / 100);
      container.querySelector("#invSub").textContent = fmtCurrency(sub, cur);
      container.querySelector("#invTaxAmt").textContent = fmtCurrency(tAmt, cur);
      container.querySelector("#invGrand").textContent = fmtCurrency(sub + tAmt, cur);
    }

    function renderItems() {
      const wrap = container.querySelector("#invItemsList");
      wrap.innerHTML = "";
      items.forEach((it, idx) => {
        const row = document.createElement("div");
        row.className = "inv-item-row";
        row.innerHTML = `
          <input type="text" value="${it.desc}" placeholder="Item description" data-k="desc" />
          <input type="number" value="${it.qty}" min="0" step="any" placeholder="Qty" data-k="qty" />
          <input type="number" value="${it.rate}" min="0" step="any" placeholder="Rate" data-k="rate" />
          <button type="button" class="mini-btn del" title="Delete item">✕</button>
        `;
        row.querySelectorAll("input").forEach((inp) => {
          inp.addEventListener("input", () => {
            it[inp.dataset.k] = inp.dataset.k === "desc" ? inp.value : Number(inp.value) || 0;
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

    container.querySelector("#invAddItem").addEventListener("click", () => {
      items.push({ desc: "New Item", qty: 1, rate: 0 });
      renderItems();
    });
    container.querySelector("#inv_cur").addEventListener("change", calcTotals);
    container.querySelector("#inv_tax").addEventListener("input", calcTotals);

    container.querySelector("#invGenBtn").addEventListener("click", async () => {
      const err = container.querySelector("#invErr");
      err.classList.add("hidden");
      try {
        const resp = await fetch("/api/generate-invoice", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            invoice_no: container.querySelector("#inv_no").value,
            invoice_date: container.querySelector("#inv_date").value,
            currency: container.querySelector("#inv_cur").value,
            tax_percent: Number(container.querySelector("#inv_tax").value) || 0,
            from_name: container.querySelector("#inv_from").value,
            from_address: container.querySelector("#inv_from_addr").value,
            to_name: container.querySelector("#inv_to").value,
            to_address: container.querySelector("#inv_to_addr").value,
            notes: container.querySelector("#inv_notes").value,
            items,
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
  }

  window.renderInteractiveTool = function (toolId, container) {
    switch (toolId) {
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
