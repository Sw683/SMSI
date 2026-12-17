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

  document.addEventListener("DOMContentLoaded", initImageUploadPreview);
})();
