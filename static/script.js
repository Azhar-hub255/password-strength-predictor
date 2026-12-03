// Password Strength Predictor - frontend
// Talks to the backend endpoint POST /api/predict
// with {"password": "..."} and reads back {"strength": "...", "class": 0|1|2}.

const form = document.getElementById("checkForm");
const passwordInput = document.getElementById("password");
const togglePassword = document.getElementById("togglePassword");
const checkButton = document.getElementById("checkButton");
const formError = document.getElementById("formError");

const teeth = document.getElementById("teeth");
const teethMore = document.getElementById("teethMore");
const keyEl = document.querySelector(".key");

const featureFields = {
    length: document.getElementById("featLength"),
    uppercase: document.getElementById("featUpper"),
    lowercase: document.getElementById("featLower"),
    numeric: document.getElementById("featDigits"),
    special: document.getElementById("featSymbols")
};

const result = document.getElementById("result");
const strengthText = document.getElementById("strengthText");
const scale = document.getElementById("scale");
const scaleSteps = scale.querySelectorAll(".scale-step");
const resultMessage = document.getElementById("resultMessage");
const resultEmpty = document.getElementById("resultEmpty");

const MAX_TEETH = 64;
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

function hasResult() {
    return "level" in result.dataset;
}

const messages = {
    0: "This password is weak. Make it longer and add more variety.",
    1: "This password has medium strength. Making it longer would improve it.",
    2: "The model classifies this password as strong."
};

let renderedLength = 0;

// Same character rules as extract_features() in app.py:
// A-Z, a-z and 0-9 are counted by ASCII range, everything else is a symbol.
function classify(char) {
    if (char >= "A" && char <= "Z") return "upper";
    if (char >= "a" && char <= "z") return "lower";
    if (char >= "0" && char <= "9") return "digit";
    return "symbol";
}

function countFeatures(chars) {
    const counts = { length: chars.length, uppercase: 0, lowercase: 0, numeric: 0, special: 0 };

    for (const char of chars) {
        const type = classify(char);
        if (type === "upper") counts.uppercase++;
        else if (type === "lower") counts.lowercase++;
        else if (type === "digit") counts.numeric++;
        else counts.special++;
    }

    return counts;
}

// How many teeth fit on the key at the current screen width.
// If the password is longer, leave room for the "+N more" label.
function teethCapacity(total) {
    const toothWidth = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--tooth-w")) || 14;
    const fixedParts = 56 + 19 + 18; // bow + shank + tip, in px (see style.css)
    const room = keyEl.clientWidth - fixedParts;
    const fitAll = Math.floor(room / toothWidth);

    if (total <= Math.min(fitAll, MAX_TEETH)) return total;
    return Math.max(4, Math.min(MAX_TEETH, Math.floor((room - 90) / toothWidth)));
}

function renderKey(chars) {
    const shown = chars.slice(0, teethCapacity(chars.length));
    const fragment = document.createDocumentFragment();

    shown.forEach(function (char, index) {
        const tooth = document.createElement("span");
        tooth.className = "tooth " + classify(char);
        if (index >= renderedLength) tooth.classList.add("is-new");
        fragment.appendChild(tooth);
    });

    teeth.replaceChildren(fragment);
    renderedLength = shown.length;

    const extra = chars.length - shown.length;
    teethMore.hidden = extra <= 0;
    teethMore.textContent = extra > 0 ? "+" + extra + " more" : "";
}

function renderFeatures(counts) {
    for (const key in featureFields) {
        featureFields[key].textContent = counts[key];
    }
}

function showError(message) {
    formError.textContent = message;
    formError.hidden = false;
}

function clearError() {
    formError.hidden = true;
    formError.textContent = "";
}

function showResult(level, label) {
    result.dataset.level = level;
    result.classList.remove("is-stale", "is-empty");
    resultEmpty.hidden = true;
    strengthText.hidden = false;
    strengthText.textContent = label;
    resultMessage.textContent = messages[level];
    scale.setAttribute("aria-label", label + ", level " + (level + 1) + " of 3");

    scaleSteps.forEach(function (step) {
        const stepLevel = Number(step.dataset.step);
        step.classList.toggle("is-filled", stepLevel <= level);
        step.classList.toggle("is-current", stepLevel === level);
    });

    // On narrow screens the result sits below the form, so bring it into view.
    const box = result.getBoundingClientRect();
    if (box.bottom > window.innerHeight) {
        result.scrollIntoView({ behavior: reduceMotion.matches ? "auto" : "smooth", block: "end" });
    }
}

// Live update of the key and the five counts while typing.
// Array.from splits by code point, so an emoji counts as one character,
// the same way Python's len() counts it on the server.
passwordInput.addEventListener("input", function () {
    const chars = Array.from(passwordInput.value);

    renderKey(chars);
    renderFeatures(countFeatures(chars));
    clearError();

    if (hasResult()) {
        result.classList.add("is-stale");
        checkButton.textContent = "Check again";
    }
});

// Redraw the key when the screen size changes, without replaying the cut animation.
window.addEventListener("resize", function () {
    const chars = Array.from(passwordInput.value);
    renderedLength = chars.length;
    renderKey(chars);
});

// Show or hide password
togglePassword.addEventListener("click", function () {
    const reveal = passwordInput.type === "password";

    passwordInput.type = reveal ? "text" : "password";
    togglePassword.textContent = reveal ? "Hide" : "Show";
    togglePassword.setAttribute("aria-pressed", String(reveal));
});

// Check password strength (button click or Enter key)
form.addEventListener("submit", async function (event) {
    event.preventDefault();

    const password = passwordInput.value;

    if (password.length === 0) {
        showError("Type a password first.");
        passwordInput.focus();
        return;
    }

    clearError();
    checkButton.disabled = true;
    checkButton.textContent = "Checking…";

    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                password: password
            })
        });

        let data = {};
        try {
            data = await response.json();
        } catch (parseError) {
            data = {};
        }

        if (!response.ok) {
            throw new Error(data.error || "The server could not make a prediction (HTTP " + response.status + ").");
        }

        const level = Number(data.class);

        if (![0, 1, 2].includes(level)) {
            throw new Error("The server sent back a result this page doesn't recognise.");
        }

        showResult(level, data.strength);
        checkButton.textContent = "Check strength";

    } catch (error) {
        if (error instanceof TypeError) {
            showError("Can't reach the prediction server. Make sure app.py is running, then try again.");
        } else {
            showError(error.message);
        }
        checkButton.textContent = hasResult() ? "Check again" : "Check strength";
    } finally {
        checkButton.disabled = false;
    }
});
