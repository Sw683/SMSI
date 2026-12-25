/**
 * static/js/main.js - Client-side behavior for SMSI.
 *
 * Handles:
 * 1. Reading server-provided UI translations from <body data-i18n="..."> (single source of truth).
 * 2. Mobile navigation drawer toggle with accessible ARIA states.
 * 3. Language switcher dropdown submission.
 * 4. Converting backend UTC timestamps into the visitor's local browser time.
 * 5. Grading interactive Knowledge Quizzes on educational module pages.
 * 6. Live search & filtering on the Global Resource Directory (/resources) with AbortController.
 * 7. Voluntary first-visit & footer-triggered loader for the Waste Awareness Survey modal.
 */

let _cachedClientI18n = null;

function getClientTranslations() {
  if (_cachedClientI18n !== null) {
    return _cachedClientI18n;
  }

  const rawJson = document.body ? document.body.dataset.i18n : "";
  if (!rawJson) {
    _cachedClientI18n = {};
    return _cachedClientI18n;
  }

  try {
    _cachedClientI18n = JSON.parse(rawJson);
  } catch (_error) {
    _cachedClientI18n = {};
  }
  return _cachedClientI18n;
}

function tJs(key, fallbackText, replacements = null) {
  const dict = getClientTranslations();
  let message = typeof dict[key] === "string" && dict[key] ? dict[key] : fallbackText;
  if (replacements) {
    Object.entries(replacements).forEach(([token, value]) => {
      message = message.replaceAll(`{${token}}`, String(value));
    });
  }
  return message;
}

function initMobileNavigation() {
  const toggleButton = document.getElementById("nav-toggle");
  const primaryNav = document.getElementById("primary-nav");
  const sidebar = document.getElementById("site-sidebar");
  const backdrop = document.getElementById("sidebar-backdrop");

  if (!toggleButton || !primaryNav) {
    return;
  }

  const SIDEBAR_STORAGE_KEY = "smsi_sidebar_collapsed_v1";
  const mobileQuery = window.matchMedia
    ? window.matchMedia("(max-width: 860px)")
    : { matches: window.innerWidth <= 860 };

  const isMobile = () => Boolean(mobileQuery.matches);

  const setDrawerOpen = (open) => {
    primaryNav.classList.toggle("is-open", open);
    if (sidebar) {
      sidebar.classList.toggle("is-open", open);
    }
    if (backdrop) {
      backdrop.hidden = !open;
    }
    toggleButton.setAttribute("aria-expanded", String(open));
  };

  const syncLayoutAria = () => {
    if (isMobile()) {
      setDrawerOpen(primaryNav.classList.contains("is-open"));
      return;
    }
    setDrawerOpen(false);
    const collapsed = document.body.classList.contains("sidebar-collapsed");
    toggleButton.setAttribute("aria-expanded", String(!collapsed));
  };

  try {
    if (!isMobile() && window.localStorage.getItem(SIDEBAR_STORAGE_KEY) === "1") {
      document.body.classList.add("sidebar-collapsed");
    }
  } catch (_err) {}
  syncLayoutAria();

  toggleButton.addEventListener("click", () => {
    if (isMobile()) {
      setDrawerOpen(!primaryNav.classList.contains("is-open"));
      return;
    }
    const nowCollapsed = document.body.classList.toggle("sidebar-collapsed");
    toggleButton.setAttribute("aria-expanded", String(!nowCollapsed));
    try {
      window.localStorage.setItem(SIDEBAR_STORAGE_KEY, nowCollapsed ? "1" : "0");
    } catch (_err) {}
  });

  if (backdrop) {
    backdrop.addEventListener("click", () => setDrawerOpen(false));
  }

  const closeDrawer = () => {
    if (
      isMobile() &&
      (primaryNav.classList.contains("is-open") ||
        (sidebar && sidebar.classList.contains("is-open")))
    ) {
      setDrawerOpen(false);
    }
  };

  const closeDrawerOnSurveyOpen = () => {
    if (
      primaryNav.classList.contains("is-open") ||
      (sidebar && sidebar.classList.contains("is-open"))
    ) {
      setDrawerOpen(false);
    }
  };

  primaryNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", closeDrawer);
  });

  document.addEventListener("smsi:survey-opening", closeDrawerOnSurveyOpen);

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      const surveyModal = document.getElementById("waste-survey-modal");
      if (surveyModal && !surveyModal.hidden) {
        return;
      }
      closeDrawer();
    }
  });

  window.addEventListener("resize", syncLayoutAria);
}

function initLanguageSwitcher() {
  const langSelect = document.getElementById("lang-select");
  if (!langSelect || !langSelect.form) {
    return;
  }

  langSelect.addEventListener("change", () => {
    langSelect.form.submit();
  });
}

function formatUtcToLocalTime(utcIsoString) {
  const parsedDate = new Date(utcIsoString);
  if (Number.isNaN(parsedDate.getTime())) {
    return tJs("invalid_utc", "Invalid UTC timestamp");
  }

  const activeLocale = document.documentElement.lang || undefined;
  try {
    return new Intl.DateTimeFormat(activeLocale, {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      timeZoneName: "short",
    }).format(parsedDate);
  } catch (_error) {
    return parsedDate.toLocaleString();
  }
}

function renderVisitorLocalTime() {
  const utcElement = document.getElementById("server-utc-time");
  const localElement = document.getElementById("visitor-local-time");

  if (utcElement && localElement && utcElement.dataset.utc) {
    localElement.textContent = formatUtcToLocalTime(utcElement.dataset.utc);
  }

  const utcSpans = document.querySelectorAll(".utc-timestamp[data-utc]");
  utcSpans.forEach((span) => {
    span.textContent = formatUtcToLocalTime(span.dataset.utc);
  });
}

function initModuleQuiz() {
  const quizForm = document.getElementById("module-quiz-form");
  const resetButton = document.getElementById("quiz-reset-btn");
  const scoreBanner = document.getElementById("quiz-score-banner");

  if (!quizForm) {
    return;
  }

  const questionBlocks = quizForm.querySelectorAll(".quiz-question");

  quizForm.addEventListener("submit", (event) => {
    event.preventDefault();

    let correctCount = 0;
    let unansweredCount = 0;

    questionBlocks.forEach((block) => {
      const correctIndex = Number(block.dataset.correctIndex);
      const explanation = block.dataset.explanation || "";
      const feedbackEl = block.querySelector(".quiz-item-feedback");
      const selectedInput = block.querySelector('input[type="radio"]:checked');

      feedbackEl.classList.remove("is-correct", "is-incorrect");

      if (!selectedInput) {
        unansweredCount += 1;
        feedbackEl.textContent = tJs(
          "quiz_choose_option",
          "Please choose an answer option before checking."
        );
        feedbackEl.classList.add("is-incorrect");
        return;
      }

      const chosenIndex = Number(selectedInput.value);
      if (chosenIndex === correctIndex) {
        correctCount += 1;
        feedbackEl.textContent = `${tJs("quiz_correct_prefix", "Correct!")} ${explanation}`;
        feedbackEl.classList.add("is-correct");
      } else {
        feedbackEl.textContent = `${tJs("quiz_incorrect_prefix", "Not quite.")} ${explanation}`;
        feedbackEl.classList.add("is-incorrect");
      }
    });

    if (scoreBanner) {
      if (unansweredCount > 0) {
        scoreBanner.textContent = tJs(
          "quiz_score_unanswered",
          "Score: {correct} / {total} correct ({unanswered} unanswered).",
          {
            correct: correctCount,
            total: questionBlocks.length,
            unanswered: unansweredCount,
          }
        );
      } else {
        scoreBanner.textContent = tJs(
          "quiz_score_complete",
          "Quiz Result: You scored {correct} out of {total}!",
          {
            correct: correctCount,
            total: questionBlocks.length,
          }
        );
      }
    }
  });

  if (resetButton) {
    resetButton.addEventListener("click", () => {
      quizForm.reset();
      questionBlocks.forEach((block) => {
        const feedbackEl = block.querySelector(".quiz-item-feedback");
        if (feedbackEl) {
          feedbackEl.textContent = "";
          feedbackEl.classList.remove("is-correct", "is-incorrect");
        }
      });
      if (scoreBanner) {
        scoreBanner.textContent = "";
      }
    });
  }
}

/**
 * Render one resource card safely using DOM nodes (no HTML injection).
 */
function buildResourceCardElement(res) {
  const card = document.createElement("article");
  card.className = "card resource-card";

  const badges = document.createElement("div");
  badges.className = "resource-badges";

  const typeBadge = document.createElement("span");
  typeBadge.className = "pill-tag";
  typeBadge.textContent = res.resource_type_label;

  const guidanceBadge = document.createElement("span");
  guidanceBadge.className =
    res.guidance_kind === "official_guidance" ? "badge badge-live" : "badge badge-planned";
  guidanceBadge.textContent = res.guidance_kind_label;

  badges.append(typeBadge, guidanceBadge);

  const titleEl = document.createElement("h3");
  titleEl.textContent = res.title;

  const orgEl = document.createElement("p");
  orgEl.className = "resource-org";
  const orgStrong = document.createElement("strong");
  orgStrong.textContent = tJs("resources_org_prefix", "Organization: ");
  orgEl.append(orgStrong, document.createTextNode(res.organization_name));

  const descEl = document.createElement("p");
  descEl.textContent = res.description;

  const chips = document.createElement("div");
  chips.className = "chip-group";
  (res.waste_categories || []).forEach((cat) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = cat;
    chips.appendChild(chip);
  });

  const footer = document.createElement("div");
  footer.className = "resource-meta-footer";

  const metaLine = document.createElement("p");
  metaLine.className = "media-meta-line";
  const countryLbl = tJs("resources_country_label", "Country/Region:");
  const langLbl = tJs("resources_language_label", "Language:");
  const verifiedLbl = tJs("resources_verified_label", "Last Verified:");
  metaLine.textContent = `${countryLbl} ${res.country_or_region} • ${langLbl} ${String(
    res.language
  ).toUpperCase()} • ${verifiedLbl} ${res.last_verified_date}`;

  const linkWrap = document.createElement("p");
  linkWrap.className = "mt-sm";
  const extLink = document.createElement("a");
  extLink.className = "module-link";
  extLink.href = res.official_url;
  extLink.target = "_blank";
  extLink.rel = "noopener noreferrer";
  extLink.textContent = tJs("resources_visit_link", "Visit Official Source →");
  linkWrap.appendChild(extLink);

  footer.append(metaLine, linkWrap);
  card.append(badges, titleEl, orgEl, descEl, chips, footer);
  return card;
}

/**
 * Progressive JS live search & filter for /resources via /api/resources.
 */
function initResourceDirectoryFilter() {
  const form = document.getElementById("resource-filter-form");
  const grid = document.getElementById("resource-results-grid");
  const countEl = document.getElementById("resource-result-count");

  if (!form || !grid || !countEl) {
    return;
  }

  let debounceTimer = null;
  let activeController = null;

  async function runFilterFetch() {
    // Cancel any older in-flight search request so stale results never overwrite newer input.
    if (activeController) {
      activeController.abort();
    }
    const controller = new AbortController();
    activeController = controller;

    const params = new URLSearchParams(new FormData(form));
    try {
      const response = await fetch(`/api/resources?${params.toString()}`, {
        headers: { Accept: "application/json" },
        signal: controller.signal,
      });
      if (!response.ok || controller.signal.aborted) {
        return;
      }

      const data = await response.json();
      if (controller.signal.aborted) {
        return;
      }

      grid.innerHTML = "";

      if (!data.resources || data.resources.length === 0) {
        const emptyCard = document.createElement("article");
        emptyCard.className = "card";
        const heading = document.createElement("h3");
        heading.textContent = tJs("resources_empty_title", "No matching resources found");
        const note = document.createElement("p");
        note.textContent = tJs(
          "resources_empty_body",
          "Try clearing one of the filters or searching a broader keyword."
        );
        emptyCard.append(heading, note);
        grid.appendChild(emptyCard);
      } else {
        data.resources.forEach((res) => {
          grid.appendChild(buildResourceCardElement(res));
        });
      }

      countEl.textContent = tJs(
        "resources_count_template",
        "Showing {count} verified resources",
        { count: data.count }
      );
      const queryString = params.toString();
      const targetUrl = queryString
        ? `${window.location.pathname}?${queryString}`
        : window.location.pathname;
      window.history.replaceState(null, "", targetUrl);
    } catch (error) {
      if (error && error.name === "AbortError") {
        return;
      }
      // Allow regular form submission if fetch fails.
    } finally {
      if (activeController === controller) {
        activeController = null;
      }
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    clearTimeout(debounceTimer);
    runFilterFetch();
  });

  form.querySelectorAll("select").forEach((selectEl) => {
    selectEl.addEventListener("change", () => {
      clearTimeout(debounceTimer);
      runFilterFetch();
    });
  });

  const searchInput = document.getElementById("res-q");
  if (searchInput) {
    searchInput.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(runFilterFetch, 250);
    });
  }
}

function initSurveyLauncher() {
  const modalEl = document.getElementById("waste-survey-modal");
  const openBtn = document.getElementById("open-waste-survey-btn");

  if (!modalEl) {
    return;
  }

  const SURVEY_STORAGE_KEY = "smsi_waste_survey_v2";
  let controllerPromise = null;

  function loadSurveyController() {
    if (controllerPromise) {
      return controllerPromise;
    }
    const moduleUrl = modalEl.dataset.surveyUrl;
    if (!moduleUrl) {
      return Promise.resolve(null);
    }
    controllerPromise = import(moduleUrl)
      .then((mod) => mod.initWasteSurveyModal(modalEl, { tJs }))
      .catch(() => {
        controllerPromise = null;
        return null;
      });
    return controllerPromise;
  }

  function hasExistingSurveyDecision() {
    try {
      const raw = window.localStorage.getItem(SURVEY_STORAGE_KEY);
      if (!raw) {
        return false;
      }
      const parsed = JSON.parse(raw);
      return Boolean(parsed && typeof parsed.status === "string");
    } catch (_error) {
      return false;
    }
  }

  function notifySurveyOpening() {
    if (typeof Event === "function") {
      document.dispatchEvent(new Event("smsi:survey-opening"));
    }
  }

  if (openBtn) {
    openBtn.addEventListener("click", () => {
      notifySurveyOpening();
      loadSurveyController().then((controller) => {
        if (controller) {
          controller.openSurvey({ openerEl: openBtn });
        }
      });
    });
  }

  // Show once automatically on the visitor's first visit when no skip/dismiss/submit exists.
  if (!hasExistingSurveyDecision()) {
    loadSurveyController().then((controller) => {
      if (controller) {
        notifySurveyOpening();
        controller.openSurvey();
      }
    });
  }
}

function renderWtbOpportunityCards(grid, opportunities, form) {
  grid.replaceChildren();
  if (!opportunities.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state-card";
    const heading = document.createElement("h3");
    heading.textContent = tJs("wtb_empty_title", "");
    const body = document.createElement("p");
    body.textContent = tJs("wtb_empty_body", "");
    empty.append(heading, body);
    grid.appendChild(empty);
    return;
  }

  let difficultyLabels = {};
  let investmentLabels = {};
  try {
    difficultyLabels = JSON.parse(form.dataset.difficultyLabels || "{}");
    investmentLabels = JSON.parse(form.dataset.investmentLabels || "{}");
  } catch (_err) {
    difficultyLabels = {};
    investmentLabels = {};
  }

  const detailBase = form.dataset.detailBase || "/waste-to-business/";
  const exploreLabel = form.dataset.exploreLabel || "";
  const restrictedLabel = form.dataset.restrictedLabel || "";
  const diffPrefix = form.dataset.difficultyPrefix || "";
  const invPrefix = form.dataset.investmentPrefix || "";

  opportunities.forEach((opp) => {
    const card = document.createElement("article");
    card.className = opp.restricted_education_only
      ? "wtb-opp-card wtb-opp-restricted"
      : "wtb-opp-card";

    const media = document.createElement("div");
    media.className = "wtb-card-media";
    const img = document.createElement("img");
    const mainImg = opp.main_image || {};
    img.src = mainImg.path || "";
    img.alt = mainImg.alt || opp.title || "";
    img.width = Number(mainImg.width || 480);
    img.height = Number(mainImg.height || 280);
    img.loading = "lazy";
    media.appendChild(img);

    const cardBody = document.createElement("div");
    cardBody.className = "wtb-card-body";

    const badges = document.createElement("div");
    badges.className = "wtb-card-badges";
    const catPill = document.createElement("span");
    catPill.className = "badge-pill";
    catPill.textContent = opp.category_title || opp.category || "";
    badges.appendChild(catPill);

    if (opp.restricted_education_only && restrictedLabel) {
      const cautionPill = document.createElement("span");
      cautionPill.className = "wtb-badge-caution";
      cautionPill.textContent = restrictedLabel;
      badges.appendChild(cautionPill);
    }

    const title = document.createElement("h3");
    title.textContent = opp.title || "";

    const desc = document.createElement("p");
    desc.className = "wtb-opp-desc";
    desc.textContent = opp.short_description || "";

    const specs = document.createElement("ul");
    specs.className = "wtb-opp-specs";

    const diffLi = document.createElement("li");
    const diffStrong = document.createElement("strong");
    diffStrong.textContent = `${diffPrefix}: `;
    diffLi.append(diffStrong, document.createTextNode(difficultyLabels[opp.difficulty] || opp.difficulty || ""));

    const invLi = document.createElement("li");
    const invStrong = document.createElement("strong");
    invStrong.textContent = `${invPrefix}: `;
    invLi.append(invStrong, document.createTextNode(investmentLabels[opp.investment] || opp.investment || ""));

    specs.append(diffLi, invLi);

    const footer = document.createElement("div");
    footer.className = "wtb-card-footer";
    const link = document.createElement("a");
    link.className = "btn btn-dark";
    link.href = `${detailBase}${encodeURIComponent(opp.id || "")}`;
    link.textContent = exploreLabel;
    footer.appendChild(link);

    cardBody.append(badges, title, desc, specs, footer);
    card.append(media, cardBody);
    grid.appendChild(card);
  });
}

function initWtbDirectoryFilter() {
  const form = document.getElementById("wtb-filter-form");
  const grid = document.getElementById("wtb-opportunities-grid");
  const countNode = document.getElementById("wtb-results-count");
  if (!form || !grid || !countNode) {
    return;
  }

  const keywordInput = document.getElementById("wtb-filter-q");
  const categorySelect = document.getElementById("wtb-filter-category");
  const difficultySelect = document.getElementById("wtb-filter-difficulty");
  const investmentSelect = document.getElementById("wtb-filter-investment");
  const resetLink = document.getElementById("wtb-filter-reset");
  const apiUrl = form.dataset.apiUrl || "/api/waste-to-business";
  const langCode = form.dataset.lang || "en";

  let activeController = null;
  let debounceTimer = null;

  async function applyFilters() {
    const params = new URLSearchParams();
    const q = keywordInput ? keywordInput.value.trim() : "";
    const cat = categorySelect ? categorySelect.value.trim() : "";
    const diff = difficultySelect ? difficultySelect.value.trim() : "";
    const inv = investmentSelect ? investmentSelect.value.trim() : "";

    if (q) params.set("q", q);
    if (cat) params.set("category", cat);
    if (diff) params.set("difficulty", diff);
    if (inv) params.set("investment", inv);

    const apiParams = new URLSearchParams(params);
    if (langCode) apiParams.set("lang", langCode);

    if (activeController) {
      activeController.abort();
    }
    activeController = new AbortController();

    try {
      const response = await fetch(`${apiUrl}?${apiParams.toString()}`, {
        signal: activeController.signal,
        headers: { Accept: "application/json" },
      });
      if (!response.ok) {
        return;
      }
      const data = await response.json();
      const opportunities = Array.isArray(data.opportunities) ? data.opportunities : [];
      renderWtbOpportunityCards(grid, opportunities, form);
      countNode.textContent = tJs("wtb_count_template", "{count}").replace(
        "{count}",
        String(opportunities.length)
      );

      const urlQuery = params.toString();
      const targetUrl = urlQuery
        ? `${window.location.pathname}?${urlQuery}#wtb-opportunities`
        : `${window.location.pathname}#wtb-opportunities`;
      window.history.replaceState(null, "", targetUrl);
    } catch (err) {
      if (err && err.name === "AbortError") {
        return;
      }
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyFilters();
  });

  [categorySelect, difficultySelect, investmentSelect].forEach((selectEl) => {
    if (selectEl) {
      selectEl.addEventListener("change", applyFilters);
    }
  });

  if (keywordInput) {
    keywordInput.addEventListener("input", () => {
      window.clearTimeout(debounceTimer);
      debounceTimer = window.setTimeout(applyFilters, 250);
    });
  }

  if (resetLink) {
    resetLink.addEventListener("click", (event) => {
      event.preventDefault();
      if (keywordInput) keywordInput.value = "";
      if (categorySelect) categorySelect.value = "";
      if (difficultySelect) difficultySelect.value = "";
      if (investmentSelect) investmentSelect.value = "";
      applyFilters();
    });
  }

  document.querySelectorAll("[data-wtb-category-jump]").forEach((jumpLink) => {
    jumpLink.addEventListener("click", (event) => {
      const catId = jumpLink.getAttribute("data-wtb-category-jump") || "";
      if (!catId || !categorySelect) {
        return;
      }
      event.preventDefault();
      categorySelect.value = catId;
      applyFilters();
      const targetSection = document.getElementById("wtb-opportunities");
      if (targetSection) {
        targetSection.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });
}

function initWtbCalculator() {
  const form = document.getElementById("wtb-calculator-form");
  if (!form) {
    return;
  }

  const qtyInput = document.getElementById("wtb-calc-qty");
  const matCostInput = document.getElementById("wtb-calc-mat-cost");
  const otherCostInput = document.getElementById("wtb-calc-other-cost");
  const packCostInput = document.getElementById("wtb-calc-pack-cost");
  const productsInput = document.getElementById("wtb-calc-products");
  const priceInput = document.getElementById("wtb-calc-price");

  const errorBox = document.getElementById("wtb-calc-error");
  const outTotalCost = document.getElementById("wtb-out-total-cost");
  const outRevenue = document.getElementById("wtb-out-revenue");
  const outProfit = document.getElementById("wtb-out-profit");
  const outUnitCost = document.getElementById("wtb-out-unit-cost");
  const statusNode = document.getElementById("wtb-calc-status");

  const numberFormatter = new Intl.NumberFormat(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

  function showCalcError(key) {
    if (errorBox) {
      errorBox.textContent = tJs(key, "");
      errorBox.hidden = false;
    }
    if (statusNode) {
      statusNode.textContent = "";
      statusNode.hidden = true;
    }
  }

  function clearCalcOutputs() {
    if (errorBox) {
      errorBox.textContent = "";
      errorBox.hidden = true;
    }
    [outTotalCost, outRevenue, outProfit, outUnitCost].forEach((node) => {
      if (node) node.textContent = "—";
    });
    if (statusNode) {
      statusNode.textContent = "";
      statusNode.hidden = true;
      statusNode.classList.remove("is-profit", "is-loss");
    }
  }

  function parseNumericField(inputEl) {
    if (!inputEl) return { ok: false, key: "wtb_calc_err_missing" };
    const raw = inputEl.value.trim();
    if (!raw) return { ok: false, key: "wtb_calc_err_missing" };
    const num = Number(raw);
    if (!Number.isFinite(num)) return { ok: false, key: "wtb_calc_err_invalid" };
    if (num < 0) return { ok: false, key: "wtb_calc_err_negative" };
    return { ok: true, value: num };
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const fields = [
      qtyInput,
      matCostInput,
      otherCostInput,
      packCostInput,
      productsInput,
      priceInput,
    ];
    const parsed = [];
    for (let i = 0; i < fields.length; i += 1) {
      const res = parseNumericField(fields[i]);
      if (!res.ok) {
        showCalcError(res.key);
        return;
      }
      parsed.push(res.value);
    }

    const [_qty, matCost, otherCost, packCost, numProducts, price] = parsed;
    if (numProducts <= 0) {
      showCalcError("wtb_calc_err_products");
      return;
    }

    if (errorBox) {
      errorBox.textContent = "";
      errorBox.hidden = true;
    }

    const totalCost = matCost + otherCost + packCost;
    const revenue = numProducts * price;
    const profitOrLoss = revenue - totalCost;
    const costPerProduct = totalCost / numProducts;

    if (outTotalCost) outTotalCost.textContent = numberFormatter.format(totalCost);
    if (outRevenue) outRevenue.textContent = numberFormatter.format(revenue);
    if (outProfit) outProfit.textContent = numberFormatter.format(profitOrLoss);
    if (outUnitCost) outUnitCost.textContent = numberFormatter.format(costPerProduct);

    if (statusNode) {
      statusNode.classList.remove("is-profit", "is-loss");
      let statusLine = "";
      if (profitOrLoss > 0) {
        statusNode.classList.add("is-profit");
        statusLine = tJs("wtb_calc_status_profit", "{amount}").replace(
          "{amount}",
          numberFormatter.format(profitOrLoss)
        );
      } else if (profitOrLoss < 0) {
        statusNode.classList.add("is-loss");
        statusLine = tJs("wtb_calc_status_loss", "{amount}").replace(
          "{amount}",
          numberFormatter.format(profitOrLoss)
        );
      } else {
        statusLine = tJs("wtb_calc_status_breakeven", "");
      }
      const userNote = tJs("wtb_calc_user_note", "");
      statusNode.textContent = userNote ? `${statusLine} ${userNote}` : statusLine;
      statusNode.hidden = false;
    }
  });

  form.addEventListener("reset", () => {
    window.setTimeout(clearCalcOutputs, 0);
  });
}

function initGlobalCountryDirectory() {
  const form = document.getElementById("country-filter-form");
  const grid = document.getElementById("country-directory-grid");
  const searchInput = document.getElementById("country-search-input");
  const continentSelect = document.getElementById("country-continent-select");
  const featuredCheckbox = document.getElementById("country-featured-checkbox");
  const resetBtn = document.getElementById("country-reset-btn");
  const countEl = document.getElementById("country-visible-count");
  const emptyEl = document.getElementById("country-empty-state");

  if (!form || !grid) {
    return;
  }

  const cards = Array.from(grid.querySelectorAll(".country-compact-card"));

  function applyCountryFilters(allowAutoUncheckFeatured = false) {
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    const continent = continentSelect ? continentSelect.value.trim().toLowerCase() : "";

    if (allowAutoUncheckFeatured && featuredCheckbox && featuredCheckbox.checked && continent) {
      const hasFeaturedInContinent = cards.some(
        (card) => card.dataset.continent === continent && card.dataset.featured === "true"
      );
      if (!hasFeaturedInContinent) {
        featuredCheckbox.checked = false;
      }
    }

    let featuredOnly = featuredCheckbox ? featuredCheckbox.checked : false;
    let visibleCount = 0;

    const evaluateVisibility = (requireFeatured) => {
      let count = 0;
      cards.forEach((card) => {
        const haystack = (card.dataset.countryName || "").toLowerCase();
        const cardContinent = card.dataset.continent || "";
        const isFeatured = card.dataset.featured === "true";

        const matchesQuery = !query || haystack.includes(query);
        const matchesContinent = !continent || cardContinent === continent;
        const matchesFeatured = !requireFeatured || isFeatured;
        const isVisible = matchesQuery && matchesContinent && matchesFeatured;

        card.hidden = !isVisible;
        if (isVisible) {
          count += 1;
        }
      });
      return count;
    };

    visibleCount = evaluateVisibility(featuredOnly);
    if (featuredOnly && query && visibleCount === 0) {
      const anyNonFeaturedMatch = evaluateVisibility(false);
      if (anyNonFeaturedMatch > 0) {
        if (featuredCheckbox) featuredCheckbox.checked = false;
        visibleCount = anyNonFeaturedMatch;
      } else {
        visibleCount = evaluateVisibility(true);
      }
    }

    if (countEl) {
      countEl.textContent = tJs(
        "countries_showing_template",
        "Showing {count} countries",
        { count: visibleCount }
      );
    }
    if (emptyEl) {
      emptyEl.hidden = visibleCount > 0;
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyCountryFilters(true);
  });

  if (searchInput) {
    searchInput.addEventListener("input", () => applyCountryFilters(false));
  }
  if (continentSelect) {
    continentSelect.addEventListener("change", () => applyCountryFilters(true));
  }
  if (featuredCheckbox) {
    featuredCheckbox.addEventListener("change", () => applyCountryFilters(false));
  }
  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      if (searchInput) searchInput.value = "";
      if (continentSelect) continentSelect.value = "";
      if (featuredCheckbox) featuredCheckbox.checked = false;
      applyCountryFilters(false);
    });
  }
}

function initGlobalCountryCompare() {
  const form = document.getElementById("country-compare-form");
  const selectA = document.getElementById("compare-country-a");
  const selectB = document.getElementById("compare-country-b");
  const thA = document.getElementById("compare-th-a");
  const thB = document.getElementById("compare-th-b");
  const tbody = document.getElementById("compare-table-body");

  if (!form || !selectA || !selectB || !thA || !thB || !tbody) {
    return;
  }

  let activeController = null;

  function renderHeaderLink(thCell, country) {
    thCell.innerHTML = "";
    const anchor = document.createElement("a");
    anchor.href = `/countries/${encodeURIComponent(country.slug)}`;
    const flag = document.createElement("span");
    flag.setAttribute("aria-hidden", "true");
    flag.textContent = `${country.flag_emoji} `;
    anchor.append(flag, document.createTextNode(country.name));
    thCell.appendChild(anchor);
  }

  async function refreshComparison(fallbackSubmit = false) {
    if (activeController) {
      activeController.abort();
    }
    const controller = new AbortController();
    activeController = controller;

    const lang = document.documentElement.lang || "en";
    const params = new URLSearchParams({
      a: selectA.value,
      b: selectB.value,
      lang,
    });

    try {
      const response = await fetch(`/api/countries/compare?${params.toString()}`, {
        headers: { Accept: "application/json" },
        signal: controller.signal,
      });
      if (!response.ok || controller.signal.aborted) {
        if (fallbackSubmit) form.submit();
        return;
      }

      const payload = await response.json();
      if (controller.signal.aborted || !payload.rows) {
        return;
      }

      renderHeaderLink(thA, payload.country_a);
      renderHeaderLink(thB, payload.country_b);

      tbody.innerHTML = "";
      payload.rows.forEach((row) => {
        const tr = document.createElement("tr");
        tr.dataset.compareKey = row.key;

        const thRow = document.createElement("th");
        thRow.scope = "row";
        thRow.textContent = row.label;

        const tdA = document.createElement("td");
        tdA.textContent = row.value_a;

        const tdB = document.createElement("td");
        tdB.textContent = row.value_b;

        tr.append(thRow, tdA, tdB);
        tbody.appendChild(tr);
      });
    } catch (error) {
      if (error && error.name === "AbortError") {
        return;
      }
      if (fallbackSubmit) {
        form.submit();
      }
    } finally {
      if (activeController === controller) {
        activeController = null;
      }
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    refreshComparison(true);
  });

  [selectA, selectB].forEach((sel) => {
    sel.addEventListener("change", () => refreshComparison(false));
  });
}

const _GA4_ALLOWED_EVENTS = new Set([
  "sign_up",
  "login",
  "community_view",
  "post_create",
  "comment_create",
  "post_like",
  "waste_report_submit",
  "booking_start",
  "booking_complete",
]);

const _GA4_SAFE_PARAM_ALLOWLIST = new Set([
  "method",
  "has_country",
  "page_language",
  "waste_category",
  "has_image",
  "has_external_link",
  "moderation_status",
  "is_reply",
  "vote_type",
  "feed_filter_category",
  "feed_sort",
  "has_search_query",
  "posts_shown",
  "page_number",
  "viewer_status",
]);

const _GA4_BLOCKED_KEY_RE =
  /(email|user.?name|password|token|phone|address|secret|message|title|description|body|reason|comment|ip)/i;

const _dispatchedGa4EventIds = new Set();

function sanitizeGa4Params(rawParams) {
  const safe = {};
  if (!rawParams || typeof rawParams !== "object") {
    return safe;
  }
  Object.entries(rawParams).forEach(([key, value]) => {
    if (
      !_GA4_SAFE_PARAM_ALLOWLIST.has(key) ||
      _GA4_BLOCKED_KEY_RE.test(key) ||
      value === null ||
      value === undefined
    ) {
      return;
    }
    if (typeof value === "boolean" || typeof value === "number") {
      safe[key] = value;
    } else if (typeof value === "string") {
      safe[key] = value.slice(0, 64);
    }
  });
  return safe;
}

function trackGa4Event(eventName, rawParams = {}, eventId = "") {
  if (!_GA4_ALLOWED_EVENTS.has(eventName) || !document.body) {
    return false;
  }
  const gaId = (document.body.dataset.ga4Id || "").trim();
  if (!gaId) {
    return false;
  }
  const dedupKey = eventId ? `${eventName}:${eventId}` : "";
  if (dedupKey) {
    if (_dispatchedGa4EventIds.has(dedupKey)) {
      return false;
    }
    _dispatchedGa4EventIds.add(dedupKey);
  }
  if (typeof window.gtag !== "function") {
    return false;
  }
  const safeParams = sanitizeGa4Params(rawParams);
  window.gtag("event", eventName, safeParams);
  return true;
}

function initSmsiAnalytics() {
  if (!document.body || !(document.body.dataset.ga4Id || "").trim()) {
    return;
  }

  const rawQueued = document.body.dataset.ga4Events || "";
  if (rawQueued && rawQueued !== "[]") {
    document.body.dataset.ga4Events = "[]";
    try {
      const events = JSON.parse(rawQueued);
      if (Array.isArray(events)) {
        events.forEach((ev) => {
          if (ev && typeof ev.name === "string") {
            trackGa4Event(ev.name, ev.params || {}, String(ev.event_id || ""));
          }
        });
      }
    } catch (_err) {}
  }

  const rawPageEv = (document.body.dataset.ga4PageEvent || "").trim();
  if (rawPageEv) {
    document.body.dataset.ga4PageEvent = "";
    try {
      const pageEv = JSON.parse(rawPageEv);
      if (pageEv && typeof pageEv.name === "string") {
        trackGa4Event(
          pageEv.name,
          pageEv.params || {},
          String(pageEv.event_id || `page:${window.location.pathname}`)
        );
      }
    } catch (_err) {}
  }
}

window.smsiAnalytics = {
  track: trackGa4Event,
  sanitizeParams: sanitizeGa4Params,
};

function bootSmsiClient() {
  [
    initMobileNavigation,
    initLanguageSwitcher,
    renderVisitorLocalTime,
    initModuleQuiz,
    initResourceDirectoryFilter,
    initWtbDirectoryFilter,
    initWtbCalculator,
    initGlobalCountryDirectory,
    initGlobalCountryCompare,
    initSurveyLauncher,
    initSmsiAnalytics,
  ].forEach((initializer) => {
    try {
      initializer();
    } catch (err) {
      if (typeof console !== "undefined" && typeof console.error === "function") {
        console.error("SMSI client initializer error:", err);
      }
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", bootSmsiClient);
} else {
  bootSmsiClient();
}
