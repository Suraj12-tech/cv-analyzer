
let currentUser = null;

// ─── FILE CHANGE ──────────────────────────────────────────
function onFileChange() {
    const file = document.getElementById('cvFile').files[0];
    document.getElementById('uploadText').textContent = file
        ? '✅ ' + file.name
        : 'Click to choose PDF file';
}

// ─── MAIN ANALYSIS ────────────────────────────────────────
async function runAnalysis() {
    const fileInput     = document.getElementById('cvFile');
    const githubInput   = document.getElementById('githubInput').value.trim();
    const linkedinInput = document.getElementById('linkedinInput').value.trim();

    if (!fileInput.files[0] && !githubInput) {
        alert('CV ya GitHub username dono mein se kuch toh do!');
        return;
    }

    // UI: show loading
    document.getElementById('loadingCard').style.display  = 'block';
    document.getElementById('resultsCard').style.display  = 'none';
    document.getElementById('historyCard').style.display  = 'none';

    const formData = new FormData();
    if (fileInput.files[0])  formData.append('cv', fileInput.files[0]);
    if (githubInput)          formData.append('github_username', githubInput);
    if (linkedinInput)        formData.append('linkedin_url', linkedinInput);

    try {
        const res  = await fetch('/analyze', { method: 'POST', body: formData });
        const data = await res.json();

        document.getElementById('loadingCard').style.display = 'none';

        if (data.error) { alert('Error: ' + data.error); return; }

        showResults(data);

    } catch (err) {
        document.getElementById('loadingCard').style.display = 'none';
        alert('Server error: ' + err.message);
    }
}

// ─── SHOW RESULTS ─────────────────────────────────────────
function showResults(data) {
    document.getElementById('overallScore').textContent = data.overall_score + '/100';
    document.getElementById('cvScore').textContent      = data.cv_score      + '/100';
    document.getElementById('githubScore').textContent  = data.github_score  + '/100';

    // Skills found
    const sfEl = document.getElementById('skillsFound');
    sfEl.innerHTML = (data.skills_found || []).length
        ? data.skills_found.map(s => `<span class="tag">${s}</span>`).join('')
        : '<span style="color:#888;font-size:.9rem">Skills detect nahi hue</span>';

    // Missing skills
    const smEl = document.getElementById('skillsMissing');
    smEl.innerHTML = (data.missing_skills || []).length
        ? data.missing_skills.map(s => `<span class="tag">${s}</span>`).join('')
        : '<span style="color:#2e7d32;font-size:.9rem">Sabhi key skills present hain!</span>';

    // AI Report
    document.getElementById('aiReport').textContent = data.ai_report || '';

    // Recommendations
    const recEl = document.getElementById('recommendations');
    const recs  = data.recommendations || {};
    let recHtml = '';
    if (recs.message) {
        recHtml += `<p style="margin-bottom:12px;color:#555;font-size:.9rem">💡 ${recs.message}</p>`;
    }
    (recs.skill_based || []).forEach(r => {
        recHtml += `<div class="rec-item">
            <span>${r.name}</span>
            <a class="rec-link" href="${r.url}" target="_blank">Enroll →</a>
        </div>`;
    });
    if (!recHtml) recHtml = '<p style="color:#888;font-size:.9rem">Great! Koi major gap nahi mila.</p>';
    recEl.innerHTML = recHtml;

    document.getElementById('resultsCard').style.display = 'block';
    document.getElementById('resultsCard').scrollIntoView({ behavior: 'smooth' });
}

// ─── RESET ────────────────────────────────────────────────
function resetForm() {
    document.getElementById('resultsCard').style.display = 'none';
    document.getElementById('cvFile').value = '';
    document.getElementById('uploadText').textContent = 'Click to choose PDF file';
    document.getElementById('githubInput').value  = '';
    document.getElementById('linkedinInput').value = '';
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ─── AUTH MODAL ───────────────────────────────────────────
function showModal(type) {
    const overlay = document.getElementById('modalOverlay');
    const content = document.getElementById('modalContent');
    overlay.classList.add('active');

    if (type === 'login') {
        content.innerHTML = `
            <h2>Login</h2>
            <div class="modal-err" id="authErr"></div>
            <input class="modal-input" type="email"    id="authEmail" placeholder="Email">
            <input class="modal-input" type="password" id="authPass"  placeholder="Password">
            <button class="btn-modal" onclick="doLogin()">Login</button>`;
    } else {
        content.innerHTML = `
            <h2>Register</h2>
            <div class="modal-err" id="authErr"></div>
            <input class="modal-input" type="text"     id="authName"  placeholder="Full Name">
            <input class="modal-input" type="email"    id="authEmail" placeholder="Email">
            <input class="modal-input" type="password" id="authPass"  placeholder="Password">
            <button class="btn-modal" onclick="doRegister()">Register</button>`;
    }
}

function closeModal() {
    document.getElementById('modalOverlay').classList.remove('active');
}

async function doLogin() {
    const email = document.getElementById('authEmail').value.trim();
    const pass  = document.getElementById('authPass').value;
    const res   = await fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password: pass })
    });
    const data = await res.json();
    if (data.error) {
        document.getElementById('authErr').textContent = data.error;
    } else {
        setLoggedIn(data.name);
        closeModal();
    }
}

async function doRegister() {
    const name  = document.getElementById('authName').value.trim();
    const email = document.getElementById('authEmail').value.trim();
    const pass  = document.getElementById('authPass').value;
    const res   = await fetch('/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password: pass })
    });
    const data = await res.json();
    if (data.error) {
        document.getElementById('authErr').textContent = data.error;
    } else {
        setLoggedIn(data.name);
        closeModal();
    }
}

async function doLogout() {
    await fetch('/logout');
    setLoggedOut();
}

function setLoggedIn(name) {
    currentUser = name;
    document.getElementById('navUser').textContent    = '👤 ' + name;
    document.getElementById('navUser').style.display  = 'inline';
    document.getElementById('btnLogin').style.display    = 'none';
    document.getElementById('btnRegister').style.display = 'none';
    document.getElementById('btnHistory').style.display  = 'inline';
    document.getElementById('btnLogout').style.display   = 'inline';
}

function setLoggedOut() {
    currentUser = null;
    document.getElementById('navUser').style.display     = 'none';
    document.getElementById('btnLogin').style.display    = 'inline';
    document.getElementById('btnRegister').style.display = 'inline';
    document.getElementById('btnHistory').style.display  = 'none';
    document.getElementById('btnLogout').style.display   = 'none';
}

// ─── HISTORY ──────────────────────────────────────────────
async function loadHistory() {
    const res  = await fetch('/history');
    const data = await res.json();

    const listEl = document.getElementById('historyList');
    if (!data.length) {
        listEl.innerHTML = '<p style="color:#888">Abhi koi analysis nahi hai.</p>';
    } else {
        listEl.innerHTML = data.map(a => `
            <div class="history-item">
                <div class="h-date">${a.date}</div>
                <div class="h-score">Overall: ${a.overall_score}/100</div>
                <div style="font-size:.83rem;color:#666;margin-top:4px">
                    CV: ${a.cv_score} | GitHub: ${a.github_score}
                </div>
            </div>`).join('');
    }

    document.getElementById('historyCard').style.display = 'block';
    document.getElementById('historyCard').scrollIntoView({ behavior: 'smooth' });
}