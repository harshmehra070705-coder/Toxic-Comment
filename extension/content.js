/*
 * Content Script — runs on Instagram and Facebook pages
 * Extracts comments from the DOM and highlights toxic ones
 */

const API = "http://localhost:5000/api/predict";

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "getComments") {
        const comments = extractComments();
        sendResponse({ comments });
    }

    if (request.action === "highlightToxic") {
        scanAndHighlight();
    }

    return true; // keep message channel open
});

// Extract comment texts from page
function extractComments() {
    const comments = [];
    const hostname = window.location.hostname;

    if (hostname.includes("instagram.com")) {
        // Instagram comment selectors
        const selectors = [
            'ul ul span',                              // comment text spans
            '[class*="C4VMK"] span',                   // older layout
            'div[role="button"] + span',               // some layouts
            'span[dir="auto"]',                        // general text spans
        ];

        for (const sel of selectors) {
            document.querySelectorAll(sel).forEach(el => {
                const text = el.textContent.trim();
                if (text.length > 3 && text.length < 500 && !comments.includes(text)) {
                    // Filter out UI text
                    const skip = ["Reply", "Like", "View", "Load", "See", "Hide",
                                  "Liked", "Follow", "Send", "Share", "Save",
                                  "more", "less", "ago", "hour", "minute", "day"];
                    const isUI = skip.some(s => text === s || text.startsWith(s + " "));
                    if (!isUI) comments.push(text);
                }
            });
            if (comments.length > 5) break; // found enough with this selector
        }
    }

    if (hostname.includes("facebook.com")) {
        // Facebook comment selectors
        const selectors = [
            'div[dir="auto"][style]',                  // comment divs
            '[data-ad-preview="message"]',             // comment text
            'div[class*="x1lliihq"]',                  // React class names
            'span[dir="auto"]',                        // text spans
        ];

        for (const sel of selectors) {
            document.querySelectorAll(sel).forEach(el => {
                const text = el.textContent.trim();
                if (text.length > 3 && text.length < 500 && !comments.includes(text)) {
                    const skip = ["Reply", "Like", "View", "Comment", "Share",
                                  "Most relevant", "All comments", "Write a comment",
                                  "See more", "Hide", "Edited"];
                    const isUI = skip.some(s => text === s || text.startsWith(s));
                    if (!isUI) comments.push(text);
                }
            });
            if (comments.length > 5) break;
        }
    }

    // Remove duplicates and very short texts
    return [...new Set(comments)].filter(c => c.length > 3);
}

// Scan all visible text elements and highlight toxic ones
async function scanAndHighlight() {
    const hostname = window.location.hostname;
    let commentElements = [];

    if (hostname.includes("instagram.com")) {
        commentElements = document.querySelectorAll('span[dir="auto"], ul ul span');
    } else if (hostname.includes("facebook.com")) {
        commentElements = document.querySelectorAll('div[dir="auto"], span[dir="auto"]');
    }

    for (const el of commentElements) {
        const text = el.textContent.trim();
        if (text.length < 4 || text.length > 500) continue;

        try {
            const res = await fetch(API, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ comment: text }),
            });
            const data = await res.json();

            if (data.is_toxic) {
                el.style.backgroundColor = "#fdecea";
                el.style.border = "2px solid #e74c3c";
                el.style.borderRadius = "4px";
                el.style.padding = "2px 4px";
                el.style.position = "relative";
                el.title = `TOXIC: ${data.category} (${(data.confidence * 100).toFixed(0)}%)`;
            }
        } catch (e) {
            // Silently fail for individual comments
        }
    }
}