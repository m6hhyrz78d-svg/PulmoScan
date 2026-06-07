/* PulmoScan frontend logic
 * Handles file selection (click + drag/drop), preview, the /api/predict
 * request, and rendering of results. No framework -- kept deliberately
 * small and dependency-free so it is easy to read and explain.
 */
(() => {
  "use strict";

  const MALIGNANT = new Set([
    "Adenocarcinoma",
    "Large Cell Carcinoma",
    "Squamous Cell Carcinoma",
  ]);

  // --- element refs ---
  const el = (id) => document.getElementById(id);
  const dropzone = el("dropzone");
  const fileInput = el("fileInput");
  const dropzoneEmpty = el("dropzoneEmpty");
  const preview = el("preview");
  const analyzeBtn = el("analyzeBtn");
  const clearBtn = el("clearBtn");

  const resultEmpty = el("resultEmpty");
  const resultLoading = el("resultLoading");
  const resultError = el("resultError");
  const result = el("result");
  const errorText = el("errorText");

  const verdictBox = result.querySelector(".verdict");
  const verdictClass = el("verdictClass");
  const verdictDesc = el("verdictDesc");
  const confidenceVal = el("confidenceVal");
  const bars = el("bars");

  let selectedFile = null;

  // --- model status check ---
  async function checkHealth() {
    const dot = el("statusDot");
    const text = el("statusText");
    try {
      const res = await fetch("/api/health");
      const data = await res.json();
      if (data.model_loaded) {
        dot.className = "status-dot online";
        text.textContent = "model ready";
      } else {
        dot.className = "status-dot offline";
        text.textContent = "model loads on first run";
      }
    } catch {
      dot.className = "status-dot offline";
      text.textContent = "server offline";
    }
  }

  // --- file handling ---
  function handleFile(file) {
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      showError("Please select an image file (PNG, JPG, or WEBP).");
      return;
    }
    selectedFile = file;
    const url = URL.createObjectURL(file);
    preview.src = url;
    preview.hidden = false;
    dropzoneEmpty.hidden = true;
    analyzeBtn.disabled = false;
    clearBtn.disabled = false;
    showState(resultEmpty);
  }

  function reset() {
    selectedFile = null;
    fileInput.value = "";
    preview.hidden = true;
    preview.removeAttribute("src");
    dropzoneEmpty.hidden = false;
    analyzeBtn.disabled = true;
    clearBtn.disabled = true;
    showState(resultEmpty);
  }

  // --- prediction ---
  async function analyze() {
    if (!selectedFile) return;
    showState(resultLoading);
    analyzeBtn.disabled = true;

    const form = new FormData();
    form.append("file", selectedFile);

    try {
      const res = await fetch("/api/predict", { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || `Request failed (${res.status})`);
      }
      renderResult(data);
    } catch (err) {
      showError(err.message || "Something went wrong.");
    } finally {
      analyzeBtn.disabled = false;
    }
  }

  // --- rendering ---
  function renderResult(data) {
    verdictClass.textContent = data.predicted_class;
    verdictDesc.textContent = data.description || "";
    confidenceVal.textContent = formatPct(data.confidence);
    verdictBox.classList.toggle("malignant", MALIGNANT.has(data.predicted_class));

    // sort descending so the strongest class sits on top
    const sorted = [...data.probabilities].sort(
      (a, b) => b.probability - a.probability
    );
    bars.innerHTML = "";
    sorted.forEach((item, i) => {
      const li = document.createElement("li");
      li.className = "bar-row" + (i === 0 ? " top" : "");
      li.innerHTML = `
        <span class="bar-name">${item.label}</span>
        <span class="bar-pct">${formatPct(item.probability)}</span>
        <div class="bar-track"><div class="bar-fill"></div></div>`;
      bars.appendChild(li);
      // animate fill on next frame
      requestAnimationFrame(() => {
        li.querySelector(".bar-fill").style.width =
          (item.probability * 100).toFixed(1) + "%";
      });
    });

    showState(result);
  }

  function showError(msg) {
    errorText.textContent = msg;
    showState(resultError);
  }

  function showState(active) {
    [resultEmpty, resultLoading, resultError, result].forEach((node) => {
      node.hidden = node !== active;
    });
  }

  const formatPct = (v) => (v * 100).toFixed(1) + "%";

  // --- events ---
  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      fileInput.click();
    }
  });
  fileInput.addEventListener("change", (e) => handleFile(e.target.files[0]));

  ["dragenter", "dragover"].forEach((evt) =>
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    })
  );
  ["dragleave", "drop"].forEach((evt) =>
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
    })
  );
  dropzone.addEventListener("drop", (e) => {
    const file = e.dataTransfer.files[0];
    handleFile(file);
  });

  analyzeBtn.addEventListener("click", analyze);
  clearBtn.addEventListener("click", reset);

  checkHealth();
})();
