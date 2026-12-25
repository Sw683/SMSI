/**
 * static/js/community.js - Client-side UX enhancements for SMSI Community pages.
 *
 * Loaded ONLY on Community pages (never added to unrelated homepage/education templates).
 * Provides:
 * 1. Client-side local image preview on /community/new for JPEG, PNG, and WebP files.
 * 2. Early rejection notice for disallowed videos/SVGs or oversized raw uploads.
 * 3. Safe textContent messaging using SMSI's existing <body data-i18n="..."> dictionary.
 */

(function () {
  const ALLOWED_MIME_TYPES = new Set(["image/jpeg", "image/png", "image/webp"]);
  const MAX_RAW_BYTES = 8 * 1024 * 1024;

  function getCommunityJsTranslation(key, fallback) {
    try {
      const raw = document.body ? document.body.dataset.i18n : "";
      if (!raw) return fallback;
      const parsed = JSON.parse(raw);
      return typeof parsed[key] === "string" && parsed[key] ? parsed[key] : fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function initImageUploadPreview() {
    const fileInput = document.getElementById("community-image-input");
    const previewWrap = document.getElementById("community-image-preview-wrap");
    const previewImg = document.getElementById("community-image-preview-img");
    const feedbackEl = document.getElementById("community-image-feedback");

    if (!fileInput || !previewWrap || !previewImg || !feedbackEl) {
      return;
    }

    let currentObjectUrl = null;

    function resetPreview(message, isError) {
      if (currentObjectUrl) {
        URL.revokeObjectURL(currentObjectUrl);
        currentObjectUrl = null;
      }
      previewImg.removeAttribute("src");
      previewWrap.hidden = true;
      feedbackEl.textContent = message || "";
      feedbackEl.classList.toggle("is-error", Boolean(isError));
    }

    fileInput.addEventListener("change", () => {
      const file = fileInput.files && fileInput.files[0];
      if (!file) {
        resetPreview("", false);
        return;
      }

      if (!ALLOWED_MIME_TYPES.has((file.type || "").toLowerCase())) {
        fileInput.value = "";
        resetPreview(
          getCommunityJsTranslation(
            "community_invalid_image_type",
            "Only JPEG, PNG, and WebP images are allowed."
          ),
          true
        );
        return;
      }

      if (file.size > MAX_RAW_BYTES) {
        fileInput.value = "";
        resetPreview(
          getCommunityJsTranslation(
            "community_image_too_large",
            "Selected image exceeds the maximum allowed upload size."
          ),
          true
        );
        return;
      }

      if (currentObjectUrl) {
        URL.revokeObjectURL(currentObjectUrl);
      }
      currentObjectUrl = URL.createObjectURL(file);
      previewImg.onload = () => {
        if (currentObjectUrl) {
          URL.revokeObjectURL(currentObjectUrl);
          currentObjectUrl = null;
        }
      };
      previewImg.src = currentObjectUrl;
      previewImg.alt = file.name || "Preview";
      previewWrap.hidden = false;
      feedbackEl.classList.remove("is-error");
      feedbackEl.textContent = getCommunityJsTranslation(
        "community_preview_ready",
        "Image preview ready (EXIF and GPS metadata will be stripped on upload)."
      );
    });
  }

  function initGoogleIdentitySignIn() {
    const configEl = document.getElementById("google-oauth-signin-config");
    const oauthForm = document.getElementById("google-oauth-form");
    const credentialInput = document.getElementById("google-credential-input");
    const slotEl = document.getElementById("google-gis-button-slot");

    if (!configEl || !oauthForm || !credentialInput || !slotEl) {
      return;
    }

    const clientId = (configEl.dataset.clientId || "").trim();
    const nonce = (configEl.dataset.nonce || "").trim();
    if (!clientId || !nonce) {
      return;
    }

    let initialized = false;
    function tryRenderGoogleButton() {
      if (
        initialized ||
        !window.google ||
        !window.google.accounts ||
        !window.google.accounts.id
      ) {
        return false;
      }

      initialized = true;
      window.google.accounts.id.initialize({
        client_id: clientId,
        nonce: nonce,
        callback: (response) => {
          if (!response || typeof response.credential !== "string" || !response.credential) {
            return;
          }
          credentialInput.value = response.credential;
          oauthForm.submit();
        },
      });
      window.google.accounts.id.renderButton(slotEl, {
        theme: "outline",
        size: "large",
        shape: "rectangular",
        text: "continue_with",
        width: Math.min(360, Math.max(240, slotEl.clientWidth || 320)),
      });
      return true;
    }

    if (!tryRenderGoogleButton()) {
      let attempts = 0;
      const timer = window.setInterval(() => {
        attempts += 1;
        if (tryRenderGoogleButton() || attempts >= 25) {
          window.clearInterval(timer);
        }
      }, 200);
    }
  }

  function initCommunityTopicStarters() {
    const buttons = document.querySelectorAll("[data-topic-fill]");
    const titleInput = document.getElementById("post-title");
    const categorySelect = document.getElementById("post-category");
    const descInput = document.getElementById("post-description");
    if (!buttons.length || !titleInput || !categorySelect || !descInput) {
      return;
    }

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextCat = (btn.dataset.topicCategory || "").trim();
        const nextTitle = (btn.dataset.topicTitle || "").trim();
        const nextPrompt = (btn.dataset.topicPrompt || "").trim();
        if (nextCat) {
          categorySelect.value = nextCat;
        }
        if (nextTitle && !titleInput.value.trim()) {
          titleInput.value = nextTitle;
        }
        if (nextPrompt && !descInput.value.trim()) {
          descInput.value = nextPrompt;
        }
        buttons.forEach((other) => other.setAttribute("aria-pressed", String(other === btn)));
        titleInput.dispatchEvent(new Event("input"));
        descInput.dispatchEvent(new Event("input"));
        titleInput.focus();
      });
    });
  }

  function initCommunityCharCounters() {
    const counters = document.querySelectorAll("[data-char-counter-for]");
    counters.forEach((counter) => {
      const targetId = counter.dataset.charCounterFor;
      const input = targetId ? document.getElementById(targetId) : null;
      if (!input) {
        return;
      }
      const maxLen = input.getAttribute("maxlength") || "";
      const updateCounter = () => {
        const currentLen = (input.value || "").length;
        counter.textContent = maxLen ? `${currentLen} / ${maxLen}` : String(currentLen);
      };
      input.addEventListener("input", updateCounter);
      updateCounter();
    });
  }

  function initCommunitySubmitGuard() {
    const forms = document.querySelectorAll("form.community-form");
    const submittingText = getCommunityJsTranslation("community_submitting", "Submitting...");
    forms.forEach((form) => {
      form.addEventListener("submit", (event) => {
        if (form.dataset.submitting === "1") {
          event.preventDefault();
          return;
        }
        form.dataset.submitting = "1";
        const submitButtons = form.querySelectorAll('button[type="submit"]');
        submitButtons.forEach((btn) => {
          btn.disabled = true;
          if (!btn.name) {
            btn.textContent = submittingText;
          }
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initImageUploadPreview();
    initGoogleIdentitySignIn();
    initCommunityTopicStarters();
    initCommunityCharCounters();
    initCommunitySubmitGuard();
  });
})();
