/*
 * SafeGuard — Comment Moderation System
 * Handles feed comments + real comment checker
 */

const API_BASE = "";
let totalScanned = 0;
let totalApproved = 0;
let totalBlocked = 0;

const USER_AVATAR = "https://api.dicebear.com/7.x/avataaars/svg?seed=user1";

// ══════════════════════════════════════════════
//  TAB SWITCHING (Feed vs Comment Checker)
// ══════════════════════════════════════════════
function showTab(tab) {
    const feedSection = document.getElementById("feed-section");
    const checkerSection = document.getElementById("checker-section");
    const tabs = document.querySelectorAll(".nav-tab");

    tabs.forEach(t => t.classList.remove("active"));

    if (tab === "feed") {
        feedSection.style.display = "grid";
        checkerSection.style.display = "none";
        tabs[0].classList.add("active");
    } else {
        feedSection.style.display = "none";
        checkerSection.style.display = "block";
        tabs[1].classList.add("active");
    }
}

// ══════════════════════════════════════════════
//  SUBMIT COMMENT ON FEED POSTS
// ══════════════════════════════════════════════
async function submitComment(event, postId) {
    event.preventDefault();

    const input = document.getElementById(`comment-input-${postId}`);
    const comment = input.value.trim();
    if (!comment) return;

    input.disabled = true;

    try {
        const res = await fetch(`${API_BASE}/api/predict`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ comment }),
        });

        if (!res.ok) {
            const err = await res.json();
            alert(err.error || "Server error");
            input.disabled = false;
            return;
        }

        const data = await res.json();

        totalScanned++;
        if (data.is_toxic) {
            totalBlocked++;
            showToxicModal(data, comment);
            addRemovedComment(postId);
            addToModLog(data, comment, "blocked");
        } else {
            totalApproved++;
            addApprovedComment(postId, comment);
            showToast("Comment posted successfully!");
            addToModLog(data, comment, "approved");
            updateCommentCount(postId, 1);
        }
        updateShieldStats();
        updateNotifBadge();
        input.value = "";
    } catch (err) {
        console.error(err);
        alert("Cannot reach server. Run: python run.py");
    } finally {
        input.disabled = false;
        input.focus();
    }
}

// ══════════════════════════════════════════════
//  ADD COMMENTS TO FEED
// ══════════════════════════════════════════════
function addApprovedComment(postId, text) {
    const container = document.getElementById(`comments-${postId}`);
    const html = `
        <div class="comment-item">
            <img src="${USER_AVATAR}" alt="" class="comment-avatar" />
            <div class="comment-body">
                <span class="comment-user">You</span>
                <span class="comment-text">${escapeHtml(text)}</span>
                <div class="comment-actions-small"><span>Like</span><span>Reply</span><span>Just now</span></div>
            </div>
        </div>`;
    container.insertAdjacentHTML("beforeend", html);
    container.lastElementChild.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function addRemovedComment(postId) {
    const container = document.getElementById(`comments-${postId}`);
    const html = `
        <div class="comment-item">
            <img src="${USER_AVATAR}" alt="" class="comment-avatar" />
            <div class="comment-body removed">
                <span class="comment-user">You</span>
                <span class="comment-text">🚫 This comment was removed for violating community guidelines</span>
                <div class="comment-actions-small"><span style="color:var(--red)">Removed</span><span>Just now</span></div>
            </div>
        </div>`;
    container.insertAdjacentHTML("beforeend", html);
    container.lastElementChild.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

// ══════════════════════════════════════════════
//  TOXIC MODAL POPUP
// ══════════════════════════════════════════════
function showToxicModal(data, comment) {
    const overlay = document.getElementById("modal-overlay");
    document.getElementById("modal-title").textContent = "Comment Blocked";
    document.getElementById("modal-message").textContent =
        `Detected as "${data.category.replace(/_/g, " ")}" — removed automatically.`;
    document.getElementById("modal-category").textContent = data.category.replace(/_/g, " ");
    document.getElementById("modal-confidence").textContent = `${(data.confidence * 100).toFixed(1)}%`;

    const bwRow = document.getElementById("modal-badwords-row");
    if (data.bad_words_flagged && data.bad_words_flagged.length > 0) {
        bwRow.style.display = "flex";
        document.getElementById("modal-badwords").textContent = data.bad_words_flagged.join(", ");
    } else {
        bwRow.style.display = "none";
    }

    renderModalProbs(data.probabilities || {});
    overlay.classList.add("active");
    overlay.onclick = (e) => { if (e.target === overlay) closeModal(); };
}

function closeModal() {
    document.getElementById("modal-overlay").classList.remove("active");
}

function renderModalProbs(probs) {
    const container = document.getElementById("modal-probs");
    container.innerHTML = "";
    const entries = Object.entries(probs).sort((a, b) => b[1] - a[1]);
    for (const [cat, prob] of entries) {
        const pct = (prob * 100).toFixed(1);
        const row = document.createElement("div");
        row.className = "modal-prob-row";
        row.innerHTML = `
            <span class="modal-prob-label">${cat.replace(/_/g, " ")}</span>
            <div class="modal-prob-track">
                <div class="modal-prob-fill ${cat}" style="width:${pct}%"></div>
            </div>
            <span class="modal-prob-val">${pct}%</span>`;
        container.appendChild(row);
    }
}

// ══════════════════════════════════════════════
//  COMMENT CHECKER (Tab 2 — for real testing)
// ══════════════════════════════════════════════

// Single comment check
document.getElementById("single-check-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const textarea = document.getElementById("single-comment");
    const comment = textarea.value.trim();
    if (!comment) return;

    const resultDiv = document.getElementById("single-result");
    resultDiv.style.display = "block";
    resultDiv.innerHTML = '<div style="text-align:center;padding:16px;color:var(--gray-400);">Checking...</div>';

    try {
        const data = await checkComment(comment);
        resultDiv.innerHTML = buildCheckResult(comment, data);
    } catch (err) {
        resultDiv.innerHTML = '<div class="check-result toxic">Error connecting to server</div>';
    }
});

// Bulk comment check
document.getElementById("bulk-check-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const textarea = document.getElementById("bulk-comments");
    const text = textarea.value.trim();
    if (!text) return;

    const comments = text.split("\n").map(c => c.trim()).filter(c => c.length > 0);
    const resultsDiv = document.getElementById("bulk-results");
    resultsDiv.innerHTML = '<div style="text-align:center;padding:16px;color:var(--gray-400);">Checking all comments...</div>';

    let html = "";
    let toxicCount = 0;
    let safeCount = 0;

    for (const comment of comments) {
        try {
            const data = await checkComment(comment);
            const isToxic = data.is_toxic;
            if (isToxic) toxicCount++; else safeCount++;

            html += `
                <div class="bulk-result-item ${isToxic ? 'toxic' : 'safe'}">
                    <span class="bulk-icon">${isToxic ? '🚫' : '✅'}</span>
                    <div class="bulk-body">
                        <div class="bulk-comment">${escapeHtml(comment)}</div>
                        <div class="bulk-meta">
                            <strong>${isToxic ? 'TOXIC' : 'SAFE'}</strong> ·
                            ${data.category.replace(/_/g, " ")} ·
                            ${(data.confidence * 100).toFixed(1)}% confidence
                            ${data.bad_words_flagged && data.bad_words_flagged.length > 0
                                ? ' · Flagged: ' + data.bad_words_flagged.join(", ")
                                : ''}
                        </div>
                    </div>
                </div>`;
        } catch (err) {
            html += `<div class="bulk-result-item toxic">
                <span class="bulk-icon">❌</span>
                <div class="bulk-body">
                    <div class="bulk-comment">${escapeHtml(comment)}</div>
                    <div class="bulk-meta">Error checking this comment</div>
                </div>
            </div>`;
        }
    }

    // Summary at top
    const summary = `
        <div style="text-align:center;padding:12px;margin-bottom:8px;background:var(--gray-50);border-radius:10px;">
            <strong>Results:</strong>
            ${comments.length} checked ·
            <span style="color:var(--green)">${safeCount} safe</span> ·
            <span style="color:var(--red)">${toxicCount} toxic</span>
        </div>`;

    resultsDiv.innerHTML = summary + html;
});

// Sample button click
function trySample(btn) {
    const comment = btn.textContent;
    document.getElementById("single-comment").value = comment;
    showTab("checker");
    // Auto submit
    document.getElementById("single-check-form").dispatchEvent(new Event("submit"));
}

// API call helper
async function checkComment(comment) {
    const res = await fetch(`${API_BASE}/api/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ comment }),
    });
    return await res.json();
}

// Build single check result HTML
function buildCheckResult(comment, data) {
    const isToxic = data.is_toxic;
    const statusClass = isToxic ? "toxic" : "safe";
    const icon = isToxic ? "🚫" : "✅";
    const status = isToxic ? "TOXIC — Would be REMOVED" : "SAFE — Would be ALLOWED";

    let probsHtml = "";
    if (data.probabilities) {
        const entries = Object.entries(data.probabilities).sort((a, b) => b[1] - a[1]);
        for (const [cat, prob] of entries) {
            const pct = (prob * 100).toFixed(1);
            probsHtml += `
                <div class="modal-prob-row">
                    <span class="modal-prob-label">${cat.replace(/_/g, " ")}</span>
                    <div class="modal-prob-track">
                        <div class="modal-prob-fill ${cat}" style="width:${pct}%"></div>
                    </div>
                    <span class="modal-prob-val">${pct}%</span>
                </div>`;
        }
    }

    let badwordsHtml = "";
    if (data.bad_words_flagged && data.bad_words_flagged.length > 0) {
        badwordsHtml = `<div style="margin-top:8px;font-size:12px;">
            <strong style="color:var(--red)">Flagged words:</strong> ${data.bad_words_flagged.join(", ")}
        </div>`;
    }

    return `
        <div class="check-result ${statusClass}">
            <div class="check-result-header">${icon} ${status}</div>
            <div class="check-result-details">
                <span>Category:</span> ${data.category.replace(/_/g, " ")} ·
                <span>Confidence:</span> ${(data.confidence * 100).toFixed(1)}%
                ${badwordsHtml}
            </div>
            <div style="margin-top:12px;">${probsHtml}</div>
        </div>`;
}

// ══════════════════════════════════════════════
//  UTILITIES
// ══════════════════════════════════════════════
function showToast(message) {
    const toast = document.getElementById("success-toast");
    toast.querySelector(".toast-text").textContent = message;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 3000);
}

function addToModLog(data, comment, status) {
    const log = document.getElementById("mod-log");
    const empty = log.querySelector(".empty-log");
    if (empty) empty.remove();

    const icon = status === "blocked" ? "🚫" : "✅";
    const truncated = comment.length > 50 ? comment.substring(0, 50) + "…" : comment;
    const item = document.createElement("div");
    item.className = "log-item";
    item.innerHTML = `
        <span class="log-icon">${icon}</span>
        <div class="log-body">
            <div class="log-text">${escapeHtml(truncated)}</div>
            <div class="log-meta">
                <span class="log-badge ${status}">${status}</span>
                <span>${data.category.replace(/_/g, " ")}</span>
                <span>${(data.confidence * 100).toFixed(0)}%</span>
            </div>
        </div>`;
    log.insertBefore(item, log.firstChild);
    while (log.children.length > 20) log.removeChild(log.lastChild);
}

function updateShieldStats() {
    document.getElementById("shield-total").textContent = totalScanned;
    document.getElementById("shield-safe").textContent = totalApproved;
    document.getElementById("shield-blocked").textContent = totalBlocked;
}

function updateNotifBadge() {
    const badge = document.getElementById("notif-badge");
    badge.textContent = totalBlocked;
    badge.style.display = totalBlocked > 0 ? "block" : "none";
}

function updateCommentCount(postId, increment) {
    const countSpan = document.querySelector(`.comment-count[data-post="${postId}"] .count-num`);
    if (countSpan) {
        countSpan.textContent = (parseInt(countSpan.textContent) || 0) + increment;
    }
}

function toggleLike(btn) {
    if (btn.classList.contains("liked")) {
        btn.classList.remove("liked");
        btn.textContent = "🤍 Like";
    } else {
        btn.classList.add("liked");
        btn.textContent = "❤️ Liked";
    }
}

function focusComment(postId) {
    const input = document.getElementById(`comment-input-${postId}`);
    if (input) { input.focus(); input.scrollIntoView({ behavior: "smooth", block: "center" }); }
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

// Load initial stats
async function loadInitialStats() {
    try {
        const res = await fetch(`${API_BASE}/api/stats`);
        const data = await res.json();
        totalScanned = data.total_comments || 0;
        totalApproved = data.safe_comments || 0;
        totalBlocked = data.toxic_comments || 0;
        updateShieldStats();
        updateNotifBadge();
    } catch (e) { console.log("Stats not loaded:", e); }
}
loadInitialStats();