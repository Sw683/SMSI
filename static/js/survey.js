/**
 * static/js/survey.js - Modular interactive controller for SMSI Waste Awareness Survey.
 *
 * Loaded dynamically from static/js/main.js on first visit or when a visitor
 * clicks the footer trigger button ("Take Anonymous Survey").
 *
 * Handles:
 * 1. Accessible dialog open/close, keyboard focus trapping, and Escape dismissal.
 * 2. Anonymous localStorage state persistence (dismissed / skipped / submitted).
 * 3. 5-step multiple-choice validation, stepper progression, and Back/Next navigation.
 * 4. Voluntary submission to POST /api/survey/responses (Google Sheets backend)
 *    without ever storing or exposing Google credentials or personal data.
 */

export const SURVEY_STORAGE_KEY = "smsi_waste_survey_v1";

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

export function initWasteSurveyModal(modalEl, deps = {}) {
  if (!modalEl) {
    return null;
  }

  const tJs =
    typeof deps.tJs === "function"
      ? deps.tJs
      : (_key, fallback, replacements = null) => {
          let out = fallback;
          if (replacements) {
            Object.entries(replacements).forEach(([k, v]) => {
              out = out.replaceAll(`{${k}}`, String(v));
            });
          }
          return out;
        };

  const dialogEl = modalEl.querySelector(".survey-dialog");
  const titleEl = document.getElementById("survey-modal-title");
  const formEl = document.getElementById("waste-survey-form");
  const stepperWrapEl = document.getElementById("survey-stepper-wrap");
  const stepStatusEl = document.getElementById("survey-step-status");
  const stepIndicators = Array.from(modalEl.querySelectorAll("[data-step-indicator]"));
  const fieldsets = Array.from(modalEl.querySelectorAll(".survey-step-fieldset"));
  const footerBarEl = document.getElementById("survey-footer-bar");
  const confirmationEl = document.getElementById("survey-confirmation");
  const confirmTitleEl = document.getElementById("survey-confirm-title");

  const closeBtn = document.getElementById("survey-close-btn");
  const skipBtn = document.getElementById("survey-skip-btn");
  const prevBtn = document.getElementById("survey-prev-btn");
  const nextBtn = document.getElementById("survey-next-btn");
  const submitBtn = document.getElementById("survey-submit-btn");
  const confirmCloseBtn = document.getElementById("survey-confirm-close-btn");
  const backdropEl = modalEl.querySelector('[data-survey-backdrop="true"]');

  const validationMsgEl = document.getElementById("survey-validation-msg");
  const submitErrorEl = document.getElementById("survey-submit-error");

  const totalSteps = fieldsets.length || 5;
  let currentStep = 1;
  let isSubmitting = false;
  let lastFocusedEl = null;
  let attemptSubmissionId = "";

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

  function renderStep(stepNumber) {
    currentStep = Math.min(Math.max(1, stepNumber), totalSteps);
    clearMessages();

    fieldsets.forEach((fs) => {
      const stepVal = Number(fs.dataset.step);
      fs.hidden = stepVal !== currentStep;
    });

    stepIndicators.forEach((indicator) => {
      const idx = Number(indicator.dataset.stepIndicator);
      indicator.classList.toggle("is-active", idx === currentStep);
      indicator.classList.toggle("is-done", idx < currentStep);
      if (idx === currentStep) {
        indicator.setAttribute("aria-current", "step");
      } else {
        indicator.removeAttribute("aria-current");
      }
    });

    if (stepStatusEl) {
      stepStatusEl.textContent = tJs(
        "survey_step_of",
        "Step {current} of {total}",
        { current: currentStep, total: totalSteps }
      );
    }

    if (prevBtn) {
      prevBtn.hidden = currentStep === 1;
    }
    if (nextBtn) {
      nextBtn.hidden = currentStep === totalSteps;
    }
    if (submitBtn) {
      submitBtn.hidden = currentStep !== totalSteps;
    }
  }

  function getActiveFieldset() {
    return fieldsets.find((fs) => Number(fs.dataset.step) === currentStep) || null;
  }

  function hasStepSelection() {
    const activeFs = getActiveFieldset();
    if (!activeFs) {
      return false;
    }
    return Boolean(activeFs.querySelector('input[type="radio"]:checked'));
  }

  function collectAnonymousAnswers() {
    if (!attemptSubmissionId) {
      attemptSubmissionId = generateAnonymousSubmissionId();
    }
    const payload = {
      language: document.documentElement.lang || "en",
      submission_id: attemptSubmissionId,
    };
    fieldsets.forEach((fs) => {
      const key = fs.dataset.questionKey;
      const checked = fs.querySelector('input[type="radio"]:checked');
      if (key && checked) {
        payload[key] = checked.value;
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
    // Preserve prior 'submitted' state so submitted visitors are never auto-prompted again.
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
    if (submitBtn && submitBtn.dataset.originalLabel) {
      submitBtn.textContent = submitBtn.dataset.originalLabel;
      submitBtn.disabled = false;
    }
    syncOptionCardStyles();
    renderStep(1);
  }

  function showConfirmationView() {
    clearMessages();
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
    if (submitBtn) {
      submitBtn.disabled = submitting;
      submitBtn.setAttribute("aria-busy", String(submitting));
      if (submitting) {
        if (!submitBtn.dataset.originalLabel) {
          submitBtn.dataset.originalLabel = submitBtn.textContent;
        }
        submitBtn.textContent = tJs("survey_submitting", "Submitting...");
      } else if (allowRetryLabel) {
        submitBtn.textContent = tJs("survey_retry_btn", "Retry Submission");
      } else if (submitBtn.dataset.originalLabel) {
        submitBtn.textContent = submitBtn.dataset.originalLabel;
      }
    }
    [prevBtn, skipBtn, closeBtn].forEach((btn) => {
      if (btn) {
        btn.disabled = submitting;
      }
    });
  }

  function openSurvey(openOptions = {}) {
    lastFocusedEl = openOptions.openerEl || document.activeElement;
    const existing = safeReadSurveyState();
    modalEl.hidden = false;
    document.body.classList.add("has-survey-open");

    // Prevent accidental duplicate submissions if visitor already submitted cleanly.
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
    formEl.addEventListener("change", () => {
      clearMessages();
      syncOptionCardStyles();
    });

    formEl.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (isSubmitting) {
        return;
      }

      if (!hasStepSelection()) {
        showWarning(
          tJs(
            "survey_select_option",
            "Please select an option to continue, or choose Skip Survey."
          )
        );
        return;
      }

      clearMessages();
      setSubmittingState(true);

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
              tJs(
                "survey_duplicate_notice",
                "This response has already been recorded. Thank you!"
              )
          );
          return;
        }

        retryAfterError = !(data && data.retryable === false);
        const serverMessage =
          data && typeof data.error === "string" && data.error
            ? data.error
            : tJs(
                "survey_storage_unavailable",
                "Google Sheets survey storage is not configured yet, so your response could not be recorded."
              );
        showSubmitError(serverMessage);
      } catch (_networkErr) {
        retryAfterError = true;
        showSubmitError(
          tJs(
            "survey_network_error",
            "Could not reach the server to save your survey response. Your selections are kept—please retry in a moment."
          )
        );
      } finally {
        if (isSubmitting) {
          setSubmittingState(false, retryAfterError);
        }
      }
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener("click", () => {
      if (!hasStepSelection()) {
        showWarning(
          tJs(
            "survey_select_option",
            "Please select an option to continue, or choose Skip Survey."
          )
        );
        return;
      }
      renderStep(currentStep + 1);
    });
  }

  if (prevBtn) {
    prevBtn.addEventListener("click", () => {
      renderStep(currentStep - 1);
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

  modalEl.addEventListener("keydown", (event) => {
    if (modalEl.hidden) {
      return;
    }

    if (event.key === "Escape") {
      event.preventDefault();
      closeSurvey("dismissed");
      return;
    }

    if (event.key === "Tab") {
      const focusables = getVisibleFocusableElements();
      if (focusables.length === 0) {
        return;
      }
      const firstEl = focusables[0];
      const lastEl = focusables[focusables.length - 1];
      if (event.shiftKey && (document.activeElement === firstEl || !dialogEl.contains(document.activeElement))) {
        event.preventDefault();
        lastEl.focus();
      } else if (!event.shiftKey && document.activeElement === lastEl) {
        event.preventDefault();
        firstEl.focus();
      }
    }
  });

  return {
    openSurvey,
    closeSurvey,
  };
}
