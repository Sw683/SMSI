/**
 * static/js/main.js - Client-side behavior for SMSI (Phase 2 - Step 3.5).
 *
 * Handles:
 * 1. Mobile navigation drawer toggle with accessible ARIA states.
 * 2. Language switcher dropdown submission.
 * 3. Converting backend UTC timestamps into the visitor's local browser time.
 * 4. Communicating with Flask backend (/api/health).
 * 5. Grading interactive Knowledge Quizzes on educational module pages.
 * 6. Live search & filtering on the Global Resource Directory (/resources).
 */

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
    return "Invalid UTC timestamp";
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "medium",
    timeZoneName: "short",
  }).format(parsedDate);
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

async function checkBackendHealth() {
  const statusElement = document.getElementById("api-health-status");
  const utcElement = document.getElementById("server-utc-time");
  const localElement = document.getElementById("visitor-local-time");

  if (!statusElement) {
    return;
  }

  try {
    const response = await fetch("/api/health", {
      headers: { Accept: "application/json" },
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();
    const dbLabel = data.database_connected ? "MongoDB Connected" : "DB Offline";
    statusElement.textContent = `Online (Phase ${data.phase} • ${dbLabel})`;
    statusElement.classList.add("is-healthy");

    if (data.utc_timestamp && utcElement && localElement) {
      utcElement.dataset.utc = data.utc_timestamp;
      utcElement.textContent = data.utc_timestamp;
      localElement.textContent = formatUtcToLocalTime(data.utc_timestamp);
    }
  } catch (error) {
    statusElement.textContent = `Unavailable (${error.message})`;
  }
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
        feedbackEl.textContent = "Please choose an answer option before checking.";
        feedbackEl.classList.add("is-incorrect");
        return;
      }

      const chosenIndex = Number(selectedInput.value);
      if (chosenIndex === correctIndex) {
        correctCount += 1;
        feedbackEl.textContent = `Correct! ${explanation}`;
        feedbackEl.classList.add("is-correct");
      } else {
        feedbackEl.textContent = `Not quite. ${explanation}`;
        feedbackEl.classList.add("is-incorrect");
      }
    });

    if (scoreBanner) {
      if (unansweredCount > 0) {
        scoreBanner.textContent = `Score: ${correctCount} / ${questionBlocks.length} correct (${unansweredCount} unanswered).`;
      } else {
        scoreBanner.textContent = `Quiz Result: You scored ${correctCount} out of ${questionBlocks.length}!`;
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
  orgStrong.textContent = "Organization: ";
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
  metaLine.textContent = `Country/Region: ${res.country_or_region} • Language: ${String(
    res.language
  ).toUpperCase()} • Last Verified: ${res.last_verified_date}`;

  const linkWrap = document.createElement("p");
  linkWrap.className = "mt-sm";
  const extLink = document.createElement("a");
  extLink.className = "module-link";
  extLink.href = res.official_url;
  extLink.target = "_blank";
  extLink.rel = "noopener noreferrer";
  extLink.textContent = "Visit Official Source →";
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

  async function runFilterFetch() {
    const params = new URLSearchParams(new FormData(form));
    try {
      const response = await fetch(`/api/resources?${params.toString()}`, {
        headers: { Accept: "application/json" },
      });
      if (!response.ok) {
        return;
      }

      const data = await response.json();
      grid.innerHTML = "";

      if (!data.resources || data.resources.length === 0) {
        const emptyCard = document.createElement("article");
        emptyCard.className = "card";
        const heading = document.createElement("h3");
        heading.textContent = "No matching resources found";
        const note = document.createElement("p");
        note.textContent = "Try clearing one of the filters or searching a broader keyword.";
        emptyCard.append(heading, note);
        grid.appendChild(emptyCard);
      } else {
        data.resources.forEach((res) => {
          grid.appendChild(buildResourceCardElement(res));
        });
      }

      countEl.textContent = `Showing ${data.count} verified resources`;
      const queryString = params.toString();
      const targetUrl = queryString ? `${window.location.pathname}?${queryString}` : window.location.pathname;
      window.history.replaceState(null, "", targetUrl);
    } catch (_error) {
      // Allow regular form submission if fetch fails.
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    runFilterFetch();
  });

  form.querySelectorAll("select").forEach((selectEl) => {
    selectEl.addEventListener("change", runFilterFetch);
  });

  const searchInput = document.getElementById("res-q");
  if (searchInput) {
    searchInput.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(runFilterFetch, 250);
    });
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initMobileNavigation();
  initLanguageSwitcher();
  renderVisitorLocalTime();
  checkBackendHealth();
  initModuleQuiz();
  initResourceDirectoryFilter();
});
