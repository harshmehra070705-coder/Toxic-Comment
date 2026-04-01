const API = "http://localhost:5000/api/predict";
let scanResults = [];

// Check server status
async function checkServer() {
    const statusDiv = document.getElementById("server-status");
    const dot = document.getElementById("status-dot");
    const text = document.getElementById("status-text");

    try {
        const res = await fetch("http://localhost:5000/api/stats");
        if (res.ok) {
            statusDiv.className = "status online";
            dot.className = "dot green";
            text.textContent = "Server Connected";
            document.getElementById("scan-btn").disabled = false;
            return true;
        }
    } catch (e) {}

    statusDiv.className = "status offline";
    dot.className = "dot red";
    text.textContent = "Server Offline — Run: python run.py";
    document.getElementById("scan-btn").disabled = true;
    return false;
}

// Manual check
document.getElementById("manual-btn").addEventListener("click", async () => {
    const input = document.getElementById("manual-input");
    const resultDiv = document.getElementById("manual-result");
    const comment = input.value.trim();
    if (!comment) return;

    resultDiv.className = "manual-result";
    resultDiv.style.display = "block";
    resultDiv.textContent = "Checking...";

    try {
        const res = await fetch(API, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ comment }),
        });
        const data = await res.json();

        if (data.is_toxic) {
            resultDiv.className = "manual-result toxic";
            resultDiv.innerHTML = `🚫 <strong>TOXIC</strong> — ${data.category.replace(/_/g, " ")} (${(data.confidence * 100).toFixed(1)}%)
                ${data.bad_words_flagged && data.bad_words_flagged.length > 0
                    ? '<br>Flagged: ' + data.bad_words_flagged.join(", ") : ''}`;
        } else {
            resultDiv.className = "manual-result safe";
            resultDiv.innerHTML = `✅ <strong>SAFE</strong> — This comment would be allowed (${(data.confidence * 100).toFixed(1)}%)`;
        }
    } catch (err) {
        resultDiv.className = "manual-result toxic";
        resultDiv.textContent = "Error: Cannot connect to server";
    }
});

// Allow Enter key
document.getElementById("manual-input").addEventListener("keypress", (e) => {
    if (e.key === "Enter") document.getElementById("manual-btn").click();
});

// Scan page comments
document.getElementById("scan-btn").addEventListener("click", async () => {
    const btn = document.getElementById("scan-btn");
    btn.textContent = "⏳ Scanning...";
    btn.disabled = true;

    // Send message to content script to get comments
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

    try {
        const response = await chrome.tabs.sendMessage(tab.id, { action: "getComments" });
        const comments = response.comments || [];

        document.getElementById("total-count").textContent = comments.length;

        if (comments.length === 0) {
            document.getElementById("results").innerHTML =
                '<div style="text-align:center;padding:16px;color:#9ca3af;">No comments found on this page. Open an Instagram or Facebook post with comments.</div>';
            btn.textContent = "🔍 Scan Comments on This Page";
            btn.disabled = false;
            return;
        }

        // Check each comment
        let safeCount = 0;
        let toxicCount = 0;
        let resultsHTML = "";

        for (const comment of comments.slice(0, 50)) { // max 50
            try {
                const res = await fetch(API, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ comment }),
                });
                const data = await res.json();

                if (data.is_toxic) {
                    toxicCount++;
                    resultsHTML += `
                        <div class="result-item toxic">
                            <span class="result-icon">🚫</span>
                            <div class="result-text">
                                ${escapeHtml(comment.substring(0, 100))}${comment.length > 100 ? '...' : ''}
                                <div class="result-meta">${data.category.replace(/_/g, " ")} · ${(data.confidence * 100).toFixed(0)}%</div>
                            </div>
                        </div>`;
                } else {
                    safeCount++;
                    resultsHTML += `
                        <div class="result-item safe">
                            <span class="result-icon">✅</span>
                            <div class="result-text">
                                ${escapeHtml(comment.substring(0, 100))}${comment.length > 100 ? '...' : ''}
                                <div class="result-meta">safe · ${(data.confidence * 100).toFixed(0)}%</div>
                            </div>
                        </div>`;
                }
            } catch (e) {
                console.error("Check failed:", e);
            }
        }

        document.getElementById("safe-count").textContent = safeCount;
        document.getElementById("toxic-count").textContent = toxicCount;
        document.getElementById("results").innerHTML = resultsHTML;

        // Tell content script to highlight toxic comments
        chrome.tabs.sendMessage(tab.id, {
            action: "highlightToxic",
            toxicCount: toxicCount,
        });

    } catch (err) {
        document.getElementById("results").innerHTML =
            '<div style="text-align:center;padding:16px;color:#e74c3c;">Could not access this page. Make sure you are on Instagram or Facebook.</div>';
    }

    btn.textContent = "🔍 Scan Again";
    btn.disabled = false;
});

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

// Init
checkServer();