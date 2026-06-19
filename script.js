// Loading element
function getLoading() {
    return document.getElementById("loading");
}

// Detect button
function getDetectBtn() {
    return document.getElementById("detect-btn");
}

// Spam Sample
function spamSample() {

    const textarea = document.getElementById("msg");

    if (textarea) {

        textarea.value =
        "Congratulations! You have won ₹50,000 cash prize. Click the link now to claim your reward.";

    }

}

// Ham Sample
function hamSample() {

    const textarea = document.getElementById("msg");

    if (textarea) {

        textarea.value =
        "Hi, are we still meeting tomorrow at 10 AM? Let me know.";

    }

}

// Analyze Message
async function analyze() {

    const textarea = document.getElementById("msg");
    const loading = getLoading();
    const detectBtn = getDetectBtn();

    if (!textarea) {

        alert("Please enter a message.");

        return;

    }

    const message = textarea.value.trim();

    if (message === "") {

        alert("Please enter a message.");

        return;

    }

    // Show loading
    if (detectBtn) {

        detectBtn.disabled = true;

    }

    if (loading) {

        loading.style.display = "block";

    }

    try {

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        // Hide loading
        if (loading) {

            loading.style.display = "none";

        }

        if (detectBtn) {

            detectBtn.disabled = false;

        }

        if (data.error) {

            alert(data.error);

            return;

        }

        // Save latest result
        localStorage.setItem(
            "ss_latest",
            JSON.stringify(data)
        );

        // Save history
        let history =
            JSON.parse(
                localStorage.getItem("ss_history")
            ) || [];

        history.unshift({

            message: message,

            verdict: data.verdict,

            confidence: data.confidence,

            risk_level: data.risk_level,

            spam_probability: data.spam_probability,

            spam_keywords: data.spam_keywords,

            timestamp: new Date().toLocaleString()

        });

        // Keep only last 100 records
        if (history.length > 100) {

            history = history.slice(0, 100);

        }

        localStorage.setItem(
            "ss_history",
            JSON.stringify(history)
        );

        // Redirect to result page
        window.location.href = "/result";

    }

    catch (error) {

        console.error(error);

        if (loading) {

            loading.style.display = "none";

        }

        if (detectBtn) {

            detectBtn.disabled = false;

        }

        alert(
            "Server error. Please try again."
        );

    }

}


// Event Listeners
document.addEventListener(
    "DOMContentLoaded",

    function () {

        const spamBtn =
            document.getElementById(
                "spam-btn"
            );

        if (spamBtn) {

            spamBtn.addEventListener(
                "click",
                spamSample
            );

        }

        const hamBtn =
            document.getElementById(
                "ham-btn"
            );

        if (hamBtn) {

            hamBtn.addEventListener(
                "click",
                hamSample
            );

        }

        const detectBtn =
            document.getElementById(
                "detect-btn"
            );

        if (detectBtn) {

            detectBtn.addEventListener(
                "click",
                analyze
            );

        }

    }
);
