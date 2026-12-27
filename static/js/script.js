const matchId = "demo";

// ===============================
// LIVE SCOREBOARD - WEBSOCKET
// ===============================

const connectionStatus = document.getElementById("connection-status");
const runsElement = document.getElementById("runs");
const wicketsElement = document.getElementById("wickets");
const oversElement = document.getElementById("overs");
const runRateElement = document.getElementById("run-rate");
const ballUpdates = document.getElementById("ball-updates");

const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";

const socket = new WebSocket(
    `${protocol}//${window.location.host}/ws/live/${matchId}`
);

socket.onopen = () => {
    connectionStatus.textContent = "🟢 Connected - Live updates active";
};

socket.onmessage = (event) => {
    const message = JSON.parse(event.data);

    if (message.type === "scoreboard") {
        const data = message.data;

        runsElement.textContent = data.runs;
        wicketsElement.textContent = data.wickets;
        oversElement.textContent = data.overs;
        runRateElement.textContent = Number(data.run_rate).toFixed(2);
    }

    if (message.type === "ball") {
        const ball = message.data;
        const update = document.createElement("p");

        update.textContent =
            `Ball ${ball.over} | Runs: ${ball.runs} | ` +
            `Wicket: ${ball.wicket ? "Yes" : "No"}`;

        ballUpdates.prepend(update);
    }

    if (message.error) {
        connectionStatus.textContent = "⚠️ " + message.error;
    }
};

socket.onerror = () => {
    connectionStatus.textContent = "Connection error";
};

socket.onclose = () => {
    connectionStatus.textContent = "Connection closed";
};


// ===============================
// API HELPER
// ===============================

const API = "";

function getToken() {
    return sessionStorage.getItem("krikbuzz_token");
}

async function apiRequest(url, options = {}) {
    const headers = {
        "Content-Type": "application/json",
        ...options.headers
    };

    const token = getToken();

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(API + url, {
        ...options,
        headers
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || data.message || "Request failed");
    }

    return data;
}


async function registerUser() {
    const name = document.getElementById("auth-name").value.trim();
    const email = document.getElementById("auth-email").value.trim();
    const password = document.getElementById("auth-password").value;
    const result = document.getElementById("auth-result");

    if (!name || !email || !password) {
        result.textContent = "Please complete all fields.";
        return;
    }

    try {
        const data = await apiRequest("/api/auth/register", {
            method: "POST",
            body: JSON.stringify({ name, email, password })
        });

        const token = data.token || data.access_token;

        if (token) {
            sessionStorage.setItem("krikbuzz_token", token);
        }

        if (data.user) {
            sessionStorage.setItem("krikbuzz_user", JSON.stringify(data.user));
        }

        result.textContent = "Registration successful! You can now log in.";
    } catch (error) {
        result.textContent = error.message;
    }
}

async function loginUser() {
    const email = document.getElementById("auth-email").value.trim();
    const password = document.getElementById("auth-password").value;
    const result = document.getElementById("auth-result");

    if (!email || !password) {
        result.textContent = "Enter your email and password.";
        return;
    }

    try {
        const data = await apiRequest("/api/auth/login", {
            method: "POST",
            body: JSON.stringify({ email, password })
        });

        const token = data.token || data.access_token;

        if (!token) {
            throw new Error("Login response did not contain a token.");
        }

        sessionStorage.setItem("krikbuzz_token", token);

        if (data.user) {
            sessionStorage.setItem("krikbuzz_user", JSON.stringify(data.user));
        }

        result.textContent = "Login successful! You can submit predictions and chat.";
    } catch (error) {
        result.textContent = error.message;
    }
}

// ===============================
// LOGOUT
// ===============================

function logoutUser() {
    sessionStorage.removeItem("krikbuzz_token");
    sessionStorage.removeItem("krikbuzz_user");

    const result = document.getElementById("auth-result");

    if (result) {
        result.textContent = "Logged out successfully.";
    }
}


// ===============================
// MATCH COMMENTARY
// ===============================

async function loadCommentary() {
    const result = document.getElementById("commentary-result");

    try {
        const data = await apiRequest(`/api/commentary/${matchId}`);

        result.textContent = data.commentary;
    } catch (error) {
        result.textContent = error.message;
    }
}


// ===============================
// ASK THE MATCH
// ===============================

async function askMatch() {
    const question = document.getElementById("match-question").value.trim();
    const result = document.getElementById("ask-result");

    if (!question) {
        result.textContent = "Please enter a question.";
        return;
    }

    try {
        const data = await apiRequest("/api/ask/", {
            method: "POST",
            body: JSON.stringify({
                match_id: matchId,
                question: question
            })
        });

        result.textContent = data.answer || data.assistant_response;
    } catch (error) {
        result.textContent = error.message;
    }
}


// ===============================
// SUBMIT PREDICTION
// ===============================

async function submitPrediction() {
    const winner = document.getElementById("predicted-winner").value;
    const result = document.getElementById("prediction-result");

    if (!getToken()) {
        result.textContent = "Please log in before submitting a prediction.";
        return;
    }

    try {
        const data = await apiRequest("/api/predictions/", {
            method: "POST",
            body: JSON.stringify({
                match_id: matchId,
                predicted_winner: winner
            })
        });

        result.textContent = data.message || "Prediction submitted successfully!";
    } catch (error) {
        result.textContent = error.message;
    }
}


// ===============================
// LEADERBOARD
// ===============================

async function loadLeaderboard() {
    const result = document.getElementById("leaderboard-result");

    try {
        const data = await apiRequest("/api/predictions/leaderboard");

        result.replaceChildren();

        const users = Array.isArray(data) ? data : data.leaderboard || [];

        if (!users.length) {
            result.textContent = "No leaderboard entries yet.";
            return;
        }

        users.forEach((user, index) => {
            const row = document.createElement("p");

            row.textContent =
                `${index + 1}. ${user.name} - ${user.total_points ?? user.points ?? 0} points`;

            result.appendChild(row);
        });
    } catch (error) {
        result.textContent = error.message;
    }
}


// ===============================
// FAN CHAT - SEND MESSAGE
// ===============================

async function sendChatMessage() {
    const input = document.getElementById("chat-message");
    const message = input.value.trim();
    const result = document.getElementById("chat-result");

    if (!getToken()) {
        result.textContent = "Please log in before sending a chat message.";
        return;
    }

    if (!message) {
        result.textContent = "Please enter a message.";
        return;
    }

    try {
        await apiRequest("/api/chat/", {
            method: "POST",
            body: JSON.stringify({
                match_id: matchId,
                message: message
            })
        });

        input.value = "";
        result.textContent = "Message sent successfully!";

        await loadChat();
    } catch (error) {
        result.textContent = error.message;
    }
}


// ===============================
// FAN CHAT - LOAD MESSAGES
// ===============================

async function loadChat() {
    const container = document.getElementById("chat-messages");

    try {
        const data = await apiRequest(`/api/chat/${matchId}`);

        container.replaceChildren();

        const messages = Array.isArray(data) ? data : data.messages || [];

        if (!messages.length) {
            container.textContent = "No chat messages yet.";
            return;
        }

        messages.forEach((message) => {
            const row = document.createElement("p");

            row.textContent =
                `${message.user_name || message.name || "Fan"}: ${message.message}`;

            container.appendChild(row);
        });
    } catch (error) {
        container.textContent = error.message;
    }
}