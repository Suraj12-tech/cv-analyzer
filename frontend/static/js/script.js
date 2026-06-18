let currentUser = null;

// ─── FILE CHANGE ──────────────────────────────────────────
function onFileChange() {
  const file = document.getElementById("cvFile").files[0];
  document.getElementById("uploadText").textContent = file
    ? "✅ " + file.name
    : "Click to choose PDF file";
}

// ─── MAIN ANALYSIS ────────────────────────────────────────
async function runAnalysis() {
  const fileInput = document.getElementById("cvFile");
  const githubInput = document.getElementById("githubInput").value.trim();
  const linkedinInput = document.getElementById("linkedinInput").value.trim();

  if (!fileInput.files[0] && !githubInput) {
    alert("CV ya GitHub username dono mein se kuch toh do!");
    return;
  }

  // UI: show loading
  document.getElementById("loadingCard").style.display = "block";
  document.getElementById("resultsCard").style.display = "none";

  const formData = new FormData();
  if (fileInput.files[0]) formData.append("cv", fileInput.files[0]);
  if (githubInput) formData.append("github_username", githubInput);
  if (linkedinInput) formData.append("linkedin_url", linkedinInput);

  try {
    const res = await fetch("/analyze", { method: "POST", body: formData });
    const data = await res.json();

    document.getElementById("loadingCard").style.display = "none";

    if (data.error) {
      alert("Error: " + data.error);
      return;
    }

    showResults(data);
  } catch (err) {
    document.getElementById("loadingCard").style.display = "none";
    alert("Server error: " + err.message);
  }
}

// ─── SHOW RESULTS ─────────────────────────────────────────
function showResults(data) {
  document.getElementById("overallScore").textContent =
    data.overall_score + "/100";
  document.getElementById("cvScore").textContent = data.cv_score + "/100";
  document.getElementById("githubScore").textContent =
    data.github_score + "/100";

  // Skills found
  const sfEl = document.getElementById("skillsFound");
  sfEl.innerHTML = (data.skills_found || []).length
    ? data.skills_found.map((s) => `<span class="tag">${s}</span>`).join("")
    : '<span style="color:#888;font-size:.9rem">Skills detect nahi hue</span>';

  // Missing skills
  const smEl = document.getElementById("skillsMissing");
  smEl.innerHTML = (data.missing_skills || []).length
    ? data.missing_skills.map((s) => `<span class="tag">${s}</span>`).join("")
    : '<span style="color:#2e7d32;font-size:.9rem">Sabhi key skills present hain!</span>';

  // AI Report
  document.getElementById("aiReport").textContent = data.ai_report || "";

  // Recommendations
  const recEl = document.getElementById("recommendations");
  const recs = data.recommendations || {};
  let recHtml = "";
  if (recs.message) {
    recHtml += `<p style="margin-bottom:12px;color:#555;font-size:.9rem">💡 ${recs.message}</p>`;
  }
  (recs.skill_based || []).forEach((r) => {
    recHtml += `<div class="rec-item">
            <span>${r.name}</span>
            <a class="rec-link" href="${r.url}" target="_blank">Enroll →</a>
        </div>`;
  });
  if (!recHtml)
    recHtml =
      '<p style="color:#888;font-size:.9rem">Great! Koi major gap nahi mila.</p>';
  recEl.innerHTML = recHtml;

  document.getElementById("resultsCard").style.display = "block";
  document.getElementById("resultsCard").scrollIntoView({ behavior: "smooth" });
}

// ─── RESET ────────────────────────────────────────────────
function resetForm() {
  document.getElementById("resultsCard").style.display = "none";
  document.getElementById("cvFile").value = "";
  document.getElementById("uploadText").textContent =
    "Click to choose PDF file";
  document.getElementById("githubInput").value = "";
  document.getElementById("linkedinInput").value = "";
  window.scrollTo({ top: 0, behavior: "smooth" });
}
