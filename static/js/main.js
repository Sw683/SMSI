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

  if (!toggleButton || !primaryNav) {
    return;
  }

  toggleButton.addEventListener("click", () => {
    const isExpanded = toggleButton.getAttribute("aria-expanded") === "true";
    toggleButton.setAttribute("aria-expanded", String(!isExpanded));
    primaryNav.classList.toggle("is-open", !isExpanded);
  });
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

  const SURVEY_STORAGE_KEY = "smsi_waste_survey_v1";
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

  if (openBtn) {
    openBtn.addEventListener("click", () => {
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
        controller.openSurvey();
      }
    });
  }
}

function bootSmsiClient() {
  [
    initMobileNavigation,
    initLanguageSwitcher,
    renderVisitorLocalTime,
    initModuleQuiz,
    initResourceDirectoryFilter,
    initSurveyLauncher,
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
