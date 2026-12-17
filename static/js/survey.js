/**
 * static/js/survey.js - Multilingual Language-First Controller for SMSI Survey V2.
 *
 * Loaded dynamically from static/js/main.js on first eligible visit or when
 * a visitor clicks the footer reopen trigger ("Take Anonymous Survey").
 *
 * Flow:
 * - Step 0: Explicit language selection (English / हिन्दी / Hinglish) — never auto-skipped.
 * - Steps 1–5: Five neutral waste-awareness questions (one question per screen).
 * - Step 6: Optional "Your Opinion Matters" section with character limits & privacy guidance.
 * - Step 7: Review answers before final submission (preserves state across edits/language switches).
 * - Confirmation: Shown ONLY after Google Sheets confirms appending the row (HTTP 201).
 */

export const SURVEY_STORAGE_KEY = "smsi_waste_survey_v2";

function safeReadSurveyState() {
  try {
    const raw = window.localStorage.getItem(SURVEY_STORAGE_KEY);
    if (!raw) {
      return null;
    }
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed.status === "string" ? parsed : null;
  } catch (_error) {
    return null;
  }
}

function safeWriteSurveyState(statusValue) {
  try {
    const payload = {
      status: statusValue,
      updated_at_utc: new Date().toISOString(),
    };
    window.localStorage.setItem(SURVEY_STORAGE_KEY, JSON.stringify(payload));
  } catch (_error) {
    // Ignore storage failures in restricted browsing modes; page remains usable.
  }
}

export function initWasteSurveyModal(modalEl, _deps = {}) {
  if (!modalEl) {
    return null;
  }
  if (modalEl._smsiSurveyController) {
    return modalEl._smsiSurveyController;
  }

  const dialogEl = modalEl.querySelector(".survey-dialog");
  const titleEl = document.getElementById("survey-modal-title");
  const descEl = document.getElementById("survey-modal-desc");
  const brandSubEl = document.getElementById("survey-brand-sub");
  const formEl = document.getElementById("waste-survey-form");
  const liveLangBarEl = document.getElementById("survey-live-lang-bar");
  const liveLangLabelEl = document.getElementById("survey-live-lang-label");
  const liveLangButtons = Array.from(modalEl.querySelectorAll("[data-survey-lang-switch]"));

  const stepperWrapEl = document.getElementById("survey-stepper-wrap");
  const stepStatusEl = document.getElementById("survey-step-status");
  const stepIndicators = Array.from(modalEl.querySelectorAll("[data-flow-indicator]"));

  const langStepEl = document.getElementById("survey-lang-step");
  const langHeadingEl = document.getElementById("survey-lang-heading");
  const langSubheadingEl = document.getElementById("survey-lang-subheading");
  const questionFieldsets = Array.from(modalEl.querySelectorAll(".survey-step-fieldset"));
  const opinionStepEl = document.getElementById("survey-opinion-step");
  const opinionHeadingEl = document.getElementById("survey-opinion-heading");
  const opinionSubheadingEl = document.getElementById("survey-opinion-subheading");
  const opinionPrivacyEl = document.getElementById("survey-opinion-privacy");
  const opinionTextareas = Array.from(modalEl.querySelectorAll("[data-opinion-input]"));

  const reviewStepEl = document.getElementById("survey-review-step");
  const reviewHeadingEl = document.getElementById("survey-review-heading");
  const reviewSubheadingEl = document.getElementById("survey-review-subheading");
  const reviewListEl = document.getElementById("survey-review-list");

  const footerBarEl = document.getElementById("survey-footer-bar");
  const privacyTitleEl = document.getElementById("survey-privacy-title");
  const privacyBodyEl = document.getElementById("survey-privacy-body");
  const confirmationEl = document.getElementById("survey-confirmation");
  const confirmTitleEl = document.getElementById("survey-confirm-title");
  const confirmBodyEl = document.getElementById("survey-confirm-body");
  const confirmNoteEl = document.getElementById("survey-confirm-note");

  const closeBtn = document.getElementById("survey-close-btn");
  const skipBtn = document.getElementById("survey-skip-btn");
  const prevBtn = document.getElementById("survey-prev-btn");
  const nextBtn = document.getElementById("survey-next-btn");
  const submitBtn = document.getElementById("survey-submit-btn");
  const confirmCloseBtn = document.getElementById("survey-confirm-close-btn");
  const backdropEl = modalEl.querySelector('[data-survey-backdrop="true"]');

  const validationMsgEl = document.getElementById("survey-validation-msg");
  const submitErrorEl = document.getElementById("survey-submit-error");

  const opinionMaxLen = Number(modalEl.dataset.opinionMax) || 500;
  const totalFlowSteps = 8; // 0: Lang, 1..5: Q1..Q5, 6: Opinion, 7: Review

  let currentFlowStep = 0;
  let selectedSurveyLang = "";
  let isSubmitting = false;
  let hasRetryableError = false;
  let lastFocusedEl = null;
  let attemptSubmissionId = "";
  let catalogData = null;
  let catalogPromise = null;

  function formatTokens(template, replacements) {
    let out = String(template || "");
    if (!replacements) {
      return out;
    }
    Object.entries(replacements).forEach(([key, value]) => {
      out = out.replaceAll(`{${key}}`, String(value));
    });
    return out;
  }

  function loadSurveyCatalog() {
    if (catalogData) {
      return Promise.resolve(catalogData);
    }
    if (catalogPromise) {
      return catalogPromise;
    }
    const i18nUrl = modalEl.dataset.surveyI18nUrl;
    if (!i18nUrl || typeof window.fetch !== "function") {
      return Promise.resolve(null);
    }
    catalogPromise = window
      .fetch(i18nUrl, { headers: { Accept: "application/json" } })
      .then((resp) => (resp.ok ? resp.json() : null))
      .then((parsed) => {
        if (parsed && parsed.bundles) {
          catalogData = parsed;
        }
        return catalogData;
      })
      .catch(() => null);
    return catalogPromise;
  }

  // Start prefetching multilingual bundle cleanly as soon as survey module loads.
  loadSurveyCatalog();

  function getActiveUiLangCode() {
    if (selectedSurveyLang && catalogData && catalogData.bundles[selectedSurveyLang]) {
      return selectedSurveyLang;
    }
    const siteLang = (document.documentElement.lang || "en").toLowerCase();
    return siteLang === "hi" ? "hi" : "en";
  }

  function getBundle(langCode = null) {
    const code = langCode || getActiveUiLangCode();
    if (catalogData && catalogData.bundles) {
      return catalogData.bundles[code] || catalogData.bundles.en || null;
    }
    return null;
  }

  function getLanguageMeta(langCode) {
    if (!catalogData || !Array.isArray(catalogData.languages)) {
      return { code: langCode, native_name: langCode.toUpperCase() };
    }
    return (
      catalogData.languages.find((item) => item.code === langCode) || {
        code: langCode,
        native_name: langCode.toUpperCase(),
      }
    );
  }

  function generateAnonymousSubmissionId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return window.crypto.randomUUID().toLowerCase();
    }
    if (window.crypto && typeof window.crypto.getRandomValues === "function") {
      const bytes = new Uint8Array(16);
      window.crypto.getRandomValues(bytes);
      return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
    }
    let fallback = "";
    for (let i = 0; i < 32; i += 1) {
      fallback += Math.floor(Math.random() * 16).toString(16);
    }
    return fallback;
  }

  function clearMessages() {
    if (validationMsgEl) {
      validationMsgEl.textContent = "";
      validationMsgEl.hidden = true;
    }
    if (submitErrorEl) {
      submitErrorEl.textContent = "";
      submitErrorEl.hidden = true;
    }
  }

  function showWarning(message) {
    if (!validationMsgEl) {
      return;
    }
    validationMsgEl.textContent = message;
    validationMsgEl.hidden = false;
  }

  function showSubmitError(message) {
    if (!submitErrorEl) {
      return;
    }
    submitErrorEl.textContent = message;
    submitErrorEl.hidden = false;
  }

  function syncOptionCardStyles() {
    modalEl.querySelectorAll(".survey-option-card").forEach((card) => {
      const radio = card.querySelector('input[type="radio"]');
      card.classList.toggle("is-selected", Boolean(radio && radio.checked));
    });
  }

  function updateOpinionCounters() {
    const bundle = getBundle();
    const template =
      bundle && bundle.opinion_section && bundle.opinion_section.chars_remaining_template
        ? bundle.opinion_section.chars_remaining_template
        : "{count} / {max} characters";

    opinionTextareas.forEach((textarea) => {
      const fieldId = textarea.dataset.opinionInput;
      const counterEl = modalEl.querySelector(`[data-counter-for="${fieldId}"]`);
      if (!counterEl) {
        return;
      }
      const len = textarea.value.length;
      counterEl.textContent = formatTokens(template, {
        count: len,
        max: opinionMaxLen,
      });
      counterEl.classList.toggle("is-near-limit", len >= Math.floor(opinionMaxLen * 0.9));
    });
  }

  function updateProgressAndButtons() {
    const bundle = getBundle();
    const panels = [langStepEl, ...questionFieldsets, opinionStepEl, reviewStepEl].filter(Boolean);
    panels.forEach((panel) => {
      panel.hidden = Number(panel.dataset.flowStep) !== currentFlowStep;
    });

    if (liveLangBarEl) {
      liveLangBarEl.hidden = currentFlowStep === 0;
    }
    liveLangButtons.forEach((btn) => {
      const active = btn.dataset.surveyLangSwitch === selectedSurveyLang;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", String(active));
    });

    stepIndicators.forEach((indicator) => {
      const idx = Number(indicator.dataset.flowIndicator);
      indicator.classList.toggle("is-active", idx === currentFlowStep);
      indicator.classList.toggle("is-done", idx < currentFlowStep);
      if (idx === currentFlowStep) {
        indicator.setAttribute("aria-current", "step");
      } else {
        indicator.removeAttribute("aria-current");
      }
    });

    if (stepStatusEl) {
      const stepPrefix = formatTokens(bundle ? bundle.step_of : "Step {current} of {total}", {
        current: currentFlowStep + 1,
        total: totalFlowSteps,
      });
      let sectionLabel = "";
      if (bundle && bundle.step_labels) {
        if (currentFlowStep === 0) {
          sectionLabel = bundle.step_labels.lang;
        } else if (currentFlowStep >= 1 && currentFlowStep <= 5) {
          sectionLabel = formatTokens(bundle.step_labels.questions, { q_index: currentFlowStep });
        } else if (currentFlowStep === 6) {
          sectionLabel = bundle.step_labels.opinion;
        } else {
          sectionLabel = bundle.step_labels.review;
        }
      }
      stepStatusEl.textContent = sectionLabel ? `${stepPrefix} — ${sectionLabel}` : stepPrefix;
    }

    if (prevBtn) {
      prevBtn.hidden = currentFlowStep === 0;
      if (bundle) {
        prevBtn.textContent = bundle.prev_btn;
      }
    }
    if (nextBtn) {
      nextBtn.hidden = currentFlowStep === 7;
      if (bundle) {
        if (currentFlowStep === 0) {
          nextBtn.textContent = bundle.continue_btn;
        } else if (currentFlowStep === 6) {
          nextBtn.textContent = bundle.review_btn;
        } else {
          nextBtn.textContent = bundle.next_btn;
        }
      }
    }
    if (submitBtn) {
      submitBtn.hidden = currentFlowStep !== 7;
      if (!isSubmitting && bundle) {
        submitBtn.textContent = hasRetryableError ? bundle.retry_btn : bundle.submit_btn;
      }
    }
  }

  function renderReviewSummary() {
    if (!reviewListEl) {
      return;
    }
    const bundle = getBundle();
    const editLabel = bundle ? bundle.edit_btn : "Edit";
    reviewListEl.innerHTML = "";

    function makeReviewRow(labelText, valueText, jumpStep, isMuted = false) {
      const item = document.createElement("div");
      item.className = "survey-review-item";

      const head = document.createElement("div");
      head.className = "survey-review-head";

      const title = document.createElement("strong");
      title.className = "survey-review-title";
      title.textContent = labelText;

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "survey-review-edit-btn";
      editBtn.textContent = editLabel;
      editBtn.addEventListener("click", () => {
        renderFlowStep(jumpStep);
      });

      head.append(title, editBtn);

      const valEl = document.createElement("p");
      valEl.className = isMuted ? "survey-review-value survey-review-muted" : "survey-review-value";
      valEl.textContent = valueText;

      item.append(head, valEl);
      return item;
    }

    const langTitle =
      bundle && bundle.review_section ? bundle.review_section.language_label : "Survey Language";
    const langMeta = getLanguageMeta(selectedSurveyLang || getActiveUiLangCode());
    reviewListEl.appendChild(makeReviewRow(langTitle, langMeta.native_name, 0));

    questionFieldsets.forEach((fs) => {
      const qKey = fs.dataset.questionKey;
      const qStep = Number(fs.dataset.step);
      const checked = fs.querySelector('input[type="radio"]:checked');
      let qHeading = qKey;
      let answerText = "—";
      if (bundle && Array.isArray(bundle.questions)) {
        const qObj = bundle.questions.find((q) => q.id === qKey);
        if (qObj) {
          qHeading = qObj.legend;
          if (checked) {
            const matchedOpt = qObj.options.find((o) => o.value === checked.value);
            answerText = matchedOpt ? matchedOpt.label : checked.value;
          }
        }
      } else if (checked) {
        const span = checked.closest(".survey-option-card")?.querySelector(".survey-option-label");
        answerText = span ? span.textContent : checked.value;
      }
      reviewListEl.appendChild(makeReviewRow(qHeading, answerText, qStep));
    });

    const skippedText =
      bundle && bundle.review_section
        ? bundle.review_section.skipped_opinion
        : "No comment entered (optional)";
    const opHeading =
      bundle && bundle.review_section
        ? bundle.review_section.opinions_heading
        : "Your Opinion Matters (Optional)";

    const opCard = document.createElement("div");
    opCard.className = "survey-review-item";

    const opHead = document.createElement("div");
    opHead.className = "survey-review-head";
    const opTitle = document.createElement("strong");
    opTitle.className = "survey-review-title";
    opTitle.textContent = opHeading;
    const opEditBtn = document.createElement("button");
    opEditBtn.type = "button";
    opEditBtn.className = "survey-review-edit-btn";
    opEditBtn.textContent = editLabel;
    opEditBtn.addEventListener("click", () => {
      renderFlowStep(6);
    });
    opHead.append(opTitle, opEditBtn);

    const opWrap = document.createElement("div");
    opWrap.className = "survey-review-opinions";
    opinionTextareas.forEach((textarea) => {
      const fieldId = textarea.dataset.opinionInput;
      const labelEl = modalEl.querySelector(`[data-opinion-label="${fieldId}"]`);
      const trimmedVal = textarea.value.trim();

      const line = document.createElement("p");
      line.className = trimmedVal
        ? "survey-review-opinion-line"
        : "survey-review-opinion-line survey-review-muted";
      const lblStrong = document.createElement("strong");
      lblStrong.textContent = `${labelEl ? labelEl.textContent : fieldId}: `;
      line.append(lblStrong, document.createTextNode(trimmedVal || skippedText));
      opWrap.appendChild(line);
    });

    opCard.append(opHead, opWrap);
    reviewListEl.appendChild(opCard);
  }

  function applySurveyLanguage(langCode) {
    if (langCode && ["en", "hi", "hinglish"].includes(langCode)) {
      selectedSurveyLang = langCode;
      const matchingLangRadio = modalEl.querySelector(
        `input[name="survey_language"][value="${langCode}"]`
      );
      if (matchingLangRadio) {
        matchingLangRadio.checked = true;
      }
    }

    syncOptionCardStyles();

    const bundle = getBundle(langCode || getActiveUiLangCode());
    if (!bundle) {
      updateProgressAndButtons();
      return;
    }

    if (titleEl) {
      titleEl.textContent = bundle.title;
    }
    if (descEl) {
      descEl.textContent = bundle.subtitle;
    }
    if (brandSubEl) {
      brandSubEl.textContent = bundle.brand_subtitle;
    }
    if (closeBtn) {
      closeBtn.setAttribute("aria-label", bundle.close_aria);
    }
    if (liveLangLabelEl) {
      liveLangLabelEl.textContent = bundle.switch_lang_label;
    }
    if (privacyTitleEl) {
      privacyTitleEl.textContent = bundle.privacy_title;
    }
    if (privacyBodyEl) {
      privacyBodyEl.textContent = bundle.privacy_body;
    }
    if (skipBtn) {
      skipBtn.textContent = bundle.skip_btn;
    }
    if (langHeadingEl && bundle.language_step) {
      langHeadingEl.textContent = bundle.language_step.heading;
    }
    if (langSubheadingEl && bundle.language_step) {
      langSubheadingEl.textContent = bundle.language_step.subheading;
    }

    if (Array.isArray(bundle.questions)) {
      bundle.questions.forEach((qObj) => {
        const legendEl = modalEl.querySelector(`[data-question-legend="${qObj.id}"]`);
        if (legendEl) {
          legendEl.textContent = qObj.legend;
        }
        qObj.options.forEach((opt) => {
          const optSpan = modalEl.querySelector(
            `[data-option-label="${qObj.id}::${opt.value}"]`
          );
          if (optSpan) {
            optSpan.textContent = opt.label;
          }
        });
      });
    }

    if (bundle.opinion_section) {
      if (opinionHeadingEl) {
        opinionHeadingEl.textContent = bundle.opinion_section.heading;
      }
      if (opinionSubheadingEl) {
        opinionSubheadingEl.textContent = bundle.opinion_section.subheading;
      }
      if (opinionPrivacyEl) {
        opinionPrivacyEl.textContent = bundle.opinion_section.privacy_warning;
      }
      if (Array.isArray(bundle.opinion_section.fields)) {
        bundle.opinion_section.fields.forEach((opField) => {
          const lbl = modalEl.querySelector(`[data-opinion-label="${opField.id}"]`);
          if (lbl) {
            lbl.textContent = opField.label;
          }
          const textarea = modalEl.querySelector(`[data-opinion-input="${opField.id}"]`);
          if (textarea) {
            textarea.placeholder = opField.placeholder;
          }
        });
      }
    }

    if (bundle.review_section) {
      if (reviewHeadingEl) {
        reviewHeadingEl.textContent = bundle.review_section.heading;
      }
      if (reviewSubheadingEl) {
        reviewSubheadingEl.textContent = bundle.review_section.subheading;
      }
    }

    if (bundle.confirmation) {
      if (confirmTitleEl) {
        confirmTitleEl.textContent = bundle.confirmation.title;
      }
      if (confirmBodyEl) {
        confirmBodyEl.textContent = bundle.confirmation.body;
      }
      if (confirmNoteEl) {
        confirmNoteEl.textContent = bundle.confirmation.note;
      }
      if (confirmCloseBtn) {
        confirmCloseBtn.textContent = bundle.confirmation.close_btn;
      }
    }

    updateOpinionCounters();
    if (currentFlowStep === 7) {
      renderReviewSummary();
    }
    updateProgressAndButtons();
  }

  function renderFlowStep(stepNumber) {
    currentFlowStep = Math.min(Math.max(0, stepNumber), totalFlowSteps - 1);
    clearMessages();
    if (currentFlowStep === 7) {
      renderReviewSummary();
    }
    updateProgressAndButtons();
  }

  function validateCurrentStep() {
    const bundle = getBundle();

    if (currentFlowStep === 0) {
      const chosen = modalEl.querySelector('input[name="survey_language"]:checked');
      if (!chosen) {
        showWarning(
          bundle && bundle.language_step
            ? bundle.language_step.select_warning
            : "Please choose a language before continuing, or select Skip Survey."
        );
        return false;
      }
      selectedSurveyLang = chosen.value;
      return true;
    }

    if (currentFlowStep >= 1 && currentFlowStep <= 5) {
      const activeFs = questionFieldsets.find((fs) => Number(fs.dataset.step) === currentFlowStep);
      const hasChoice = Boolean(activeFs && activeFs.querySelector('input[type="radio"]:checked'));
      if (!hasChoice) {
        showWarning(
          bundle
            ? bundle.select_option_warning
            : "Please select one option to continue, or choose Skip Survey."
        );
        return false;
      }
      return true;
    }

    if (currentFlowStep === 6) {
      const oversized = opinionTextareas.some((ta) => ta.value.trim().length > opinionMaxLen);
      if (oversized) {
        showWarning(
          formatTokens(
            bundle ? bundle.opinion_too_long : "Each opinion response must be {max} characters or fewer.",
            { max: opinionMaxLen }
          )
        );
        return false;
      }
      return true;
    }

    return true;
  }

  function collectAnonymousAnswers() {
    if (!attemptSubmissionId) {
      attemptSubmissionId = generateAnonymousSubmissionId();
    }
    const payload = {
      survey_version: "2.0",
      language: selectedSurveyLang || "en",
      submission_id: attemptSubmissionId,
    };
    questionFieldsets.forEach((fs) => {
      const key = fs.dataset.questionKey;
      const checked = fs.querySelector('input[type="radio"]:checked');
      if (key && checked) {
        payload[key] = checked.value;
      }
    });
    opinionTextareas.forEach((ta) => {
      const opKey = ta.dataset.opinionInput;
      if (opKey) {
        payload[opKey] = ta.value.trim();
      }
    });
    return payload;
  }

  function getVisibleFocusableElements() {
    if (!dialogEl) {
      return [];
    }
    const selectors =
      'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
    return Array.from(dialogEl.querySelectorAll(selectors)).filter(
      (el) => !el.hidden && el.offsetParent !== null && !el.closest("[hidden]")
    );
  }

  function persistNonSubmittedChoice(statusValue) {
    const existing = safeReadSurveyState();
    if (existing && existing.status === "submitted") {
      return;
    }
    safeWriteSurveyState(statusValue);
  }

  function closeSurvey(reasonStatus = null) {
    if (isSubmitting) {
      return;
    }
    if (reasonStatus) {
      persistNonSubmittedChoice(reasonStatus);
    }
    modalEl.hidden = true;
    document.body.classList.remove("has-survey-open");

    if (lastFocusedEl && typeof lastFocusedEl.focus === "function") {
      lastFocusedEl.focus();
    }
    lastFocusedEl = null;
  }

  function resetToFormView() {
    attemptSubmissionId = generateAnonymousSubmissionId();
    selectedSurveyLang = "";
    hasRetryableError = false;
    clearMessages();

    if (confirmationEl) {
      confirmationEl.hidden = true;
    }
    if (formEl) {
      formEl.reset();
      formEl.hidden = false;
    }
    if (stepperWrapEl) {
      stepperWrapEl.hidden = false;
    }
    if (footerBarEl) {
      footerBarEl.hidden = false;
    }
    if (submitBtn) {
      submitBtn.disabled = false;
    }

    syncOptionCardStyles();
    applySurveyLanguage("");
    renderFlowStep(0);
  }

  function showConfirmationView() {
    clearMessages();
    if (liveLangBarEl) {
      liveLangBarEl.hidden = true;
    }
    if (formEl) {
      formEl.hidden = true;
    }
    if (stepperWrapEl) {
      stepperWrapEl.hidden = true;
    }
    if (footerBarEl) {
      footerBarEl.hidden = true;
    }
    if (confirmationEl) {
      confirmationEl.hidden = false;
    }
    if (confirmTitleEl && typeof confirmTitleEl.focus === "function") {
      confirmTitleEl.focus();
    }
  }

  function setSubmittingState(submitting, allowRetryLabel = false) {
    isSubmitting = submitting;
    hasRetryableError = !submitting && allowRetryLabel;
    const bundle = getBundle();

    if (submitBtn) {
      submitBtn.disabled = submitting;
      submitBtn.setAttribute("aria-busy", String(submitting));
      if (submitting) {
        submitBtn.textContent = bundle ? bundle.submitting_btn : "Submitting...";
      } else if (hasRetryableError) {
        submitBtn.textContent = bundle ? bundle.retry_btn : "Retry Submission";
      } else {
        submitBtn.textContent = bundle ? bundle.submit_btn : "Submit Survey";
      }
    }
    [prevBtn, skipBtn, closeBtn, ...liveLangButtons].forEach((btn) => {
      if (btn) {
        btn.disabled = submitting;
      }
    });
  }

  function openSurvey(openOptions = {}) {
    if (typeof Event === "function") {
      document.dispatchEvent(new Event("smsi:survey-opening"));
    }
    lastFocusedEl = openOptions.openerEl || document.activeElement;
    loadSurveyCatalog();

    const existing = safeReadSurveyState();
    modalEl.hidden = false;
    document.body.classList.add("has-survey-open");

    if (existing && existing.status === "submitted") {
      showConfirmationView();
      return;
    }

    resetToFormView();
    if (titleEl && typeof titleEl.focus === "function") {
      titleEl.focus();
    }
  }

  if (formEl) {
    formEl.addEventListener("change", (event) => {
      clearMessages();
      const target = event.target;
      if (target && target.name === "survey_language") {
        loadSurveyCatalog().then(() => {
          applySurveyLanguage(target.value);
        });
        return;
      }
      syncOptionCardStyles();
    });

    opinionTextareas.forEach((textarea) => {
      textarea.addEventListener("input", () => {
        clearMessages();
        updateOpinionCounters();
      });
    });

    formEl.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (isSubmitting) {
        return;
      }

      if (!validateCurrentStep()) {
        return;
      }

      clearMessages();
      setSubmittingState(true, false);

      const bundle = getBundle();
      const apiUrl = modalEl.dataset.apiUrl || "/api/survey/responses";
      let retryAfterError = false;

      try {
        const response = await fetch(apiUrl, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
          },
          body: JSON.stringify(collectAnonymousAnswers()),
        });

        let data = null;
        try {
          data = await response.json();
        } catch (_parseErr) {
          data = null;
        }

        if (response.ok && data && data.status === "submitted") {
          safeWriteSurveyState("submitted");
          setSubmittingState(false, false);
          showConfirmationView();
          return;
        }

        if (response.status === 409 || (data && (data.status === "duplicate" || data.duplicate))) {
          safeWriteSurveyState("submitted");
          setSubmittingState(false, false);
          if (submitBtn) {
            submitBtn.disabled = true;
          }
          showWarning(
            (data && typeof data.error === "string" && data.error) ||
              (bundle ? bundle.duplicate_notice : "This response has already been recorded. Thank you!")
          );
          return;
        }

        retryAfterError = !(data && data.retryable === false);
        const serverMessage =
          data && typeof data.error === "string" && data.error
            ? data.error
            : bundle
              ? bundle.storage_unavailable
              : "Google Sheets survey storage is not configured yet, so your response could not be recorded.";
        showSubmitError(serverMessage);
      } catch (_networkErr) {
        retryAfterError = true;
        showSubmitError(
          bundle
            ? bundle.network_error
            : "Could not reach the server to save your survey response. Your selections and comments are preserved—please retry."
        );
      } finally {
        if (isSubmitting) {
          setSubmittingState(false, retryAfterError);
        }
      }
    });
  }

  liveLangButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const langCode = btn.dataset.surveyLangSwitch;
      if (!langCode || isSubmitting) {
        return;
      }
      loadSurveyCatalog().then(() => {
        applySurveyLanguage(langCode);
      });
    });
  });

  if (nextBtn) {
    nextBtn.addEventListener("click", () => {
      if (!validateCurrentStep()) {
        return;
      }
      if (currentFlowStep === 0) {
        loadSurveyCatalog().then(() => {
          applySurveyLanguage(selectedSurveyLang);
          renderFlowStep(1);
        });
        return;
      }
      renderFlowStep(currentFlowStep + 1);
    });
  }

  if (prevBtn) {
    prevBtn.addEventListener("click", () => {
      renderFlowStep(currentFlowStep - 1);
    });
  }

  if (closeBtn) {
    closeBtn.addEventListener("click", () => closeSurvey("dismissed"));
  }

  if (skipBtn) {
    skipBtn.addEventListener("click", () => closeSurvey("skipped"));
  }

  if (confirmCloseBtn) {
    confirmCloseBtn.addEventListener("click", () => closeSurvey(null));
  }

  if (backdropEl) {
    backdropEl.addEventListener("click", () => closeSurvey("dismissed"));
  }

  document.addEventListener("keydown", (event) => {
    if (modalEl.hidden || event.key !== "Escape") {
      return;
    }
    event.preventDefault();
    closeSurvey("dismissed");
  });

  modalEl.addEventListener("keydown", (event) => {
    if (modalEl.hidden) {
      return;
    }

    if (event.key === "Tab") {
      const focusables = getVisibleFocusableElements();
      if (focusables.length === 0) {
        return;
      }
      const firstEl = focusables[0];
      const lastEl = focusables[focusables.length - 1];
      if (
        event.shiftKey &&
        (document.activeElement === firstEl || !dialogEl.contains(document.activeElement))
      ) {
        event.preventDefault();
        lastEl.focus();
      } else if (!event.shiftKey && document.activeElement === lastEl) {
        event.preventDefault();
        firstEl.focus();
      }
    }
  });

  const controller = {
    openSurvey,
    closeSurvey,
    applySurveyLanguage,
  };
  modalEl._smsiSurveyController = controller;
  return controller;
}
