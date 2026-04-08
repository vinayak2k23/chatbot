// ─── Vardaan Chatbot – Enhanced Script ───

document.addEventListener("DOMContentLoaded", () => {
    showWelcome();
    document.getElementById("userInput").focus();
});

// ─── Welcome Card ───
function showWelcome() {
    const chatBox = document.getElementById("chatBox");
    const welcome = document.createElement("div");
    welcome.className = "welcome-card";
    welcome.id = "welcomeCard";
    welcome.innerHTML = `
        <span class="welcome-emoji">👋</span>
        <h2>Hey there!</h2>
        <p>I'm <strong>Vardaan</strong>, your AI assistant powered by Google Search. Ask me anything!</p>
        <div class="suggestion-chips">
            <span class="chip" onclick="useSuggestion('What is the capital of France?')">🌍 World facts</span>
            <span class="chip" onclick="useSuggestion('Latest tech news')">📰 Tech news</span>
            <span class="chip" onclick="useSuggestion('Open youtube')">▶️ Open YouTube</span>
            <span class="chip" onclick="useSuggestion('Hello')">👋 Say hi</span>
        </div>
    `;
    chatBox.appendChild(welcome);
}

function useSuggestion(text) {
    document.getElementById("userInput").value = text;
    sendMessage();
}

// ─── Timestamp helper ───
function getTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

// ─── Append message ───
function appendMessage(text, sender) {
    const chatBox = document.getElementById("chatBox");

    // Remove welcome card on first message
    const welcome = document.getElementById("welcomeCard");
    if (welcome) welcome.remove();

    const row = document.createElement("div");
    row.className = `message-row ${sender}`;

    const avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    avatar.textContent = sender === "bot" ? "🤖" : "👤";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.innerHTML = `${escapeHtml(text)}<span class="msg-time">${getTime()}</span>`;

    row.appendChild(avatar);
    row.appendChild(bubble);
    chatBox.appendChild(row);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML.replace(/\n/g, "<br>");
}

// ─── Send message ───
function sendMessage() {
    const inputField = document.getElementById("userInput");
    const userMessage = inputField.value.trim();
    if (userMessage === "") return;

    appendMessage(userMessage, "user");
    inputField.value = "";

    // Show typing
    const typing = document.getElementById("typingIndicator");
    typing.classList.add("active");
    const chatBox = document.getElementById("chatBox");
    chatBox.scrollTop = chatBox.scrollHeight;

    fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage })
    })
    .then(res => res.json())
    .then(data => {
        typing.classList.remove("active");
        appendMessage(data.reply, "bot");
    })
    .catch(() => {
        typing.classList.remove("active");
        appendMessage("⚠️ Network error. Please try again.", "bot");
    });
}

// ─── Key press handler ───
function handleKeyPress(event) {
    if (event.key === "Enter") sendMessage();
}

// ─── Voice input ───
function startVoiceInput() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        appendMessage("⚠️ Voice input is not supported in this browser.", "bot");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";

    const micBtn = document.getElementById("micBtn");
    micBtn.classList.add("listening");

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        document.getElementById("userInput").value = transcript;
        micBtn.classList.remove("listening");
        sendMessage();
    };
    recognition.onerror = () => micBtn.classList.remove("listening");
    recognition.onend = () => micBtn.classList.remove("listening");

    recognition.start();
}

// ─── Clear chat ───
function clearChat() {
    const chatBox = document.getElementById("chatBox");
    chatBox.innerHTML = "";
    showWelcome();
}
