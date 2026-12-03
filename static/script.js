const fileInput = document.getElementById("file-input");
const askButton = document.getElementById("ask-button");
const questionInput = document.getElementById("question");
const chatContainer = document.getElementById("chat-container");


fileInput.addEventListener("change", async function () {

    const file = this.files[0];

    if (!file) {
        return;
    }

    if (file.type !== "application/pdf") {

        alert("Please upload a PDF file.");

        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    const originalText = this.parentElement.innerHTML;

    this.parentElement.innerHTML = `
        <div class="upload-icon">...</div>
        <strong>Indexing document...</strong>
        <span>Please wait</span>
    `;

    try {

        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (data.success) {

            alert(
                `${data.document.filename} indexed successfully.`
            );

            location.reload();

        } else {

            alert(data.message);

        }

    } catch (error) {

        alert("Upload failed. Please try again.");

    }

});


askButton.addEventListener("click", askQuestion);


questionInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        askQuestion();

    }

});


async function askQuestion() {

    const question =
        questionInput.value.trim();

    if (!question) {
        return;
    }

    addUserMessage(question);

    questionInput.value = "";

    addLoadingMessage();

    askButton.disabled = true;

    try {

        const response = await fetch("/ask", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        const data = await response.json();

        removeLoadingMessage();

        if (data.success) {

            addAIMessage(
                data.answer,
                data.sources
            );

        } else {

            addAIMessage(
                data.message,
                []
            );

        }

    } catch (error) {

        removeLoadingMessage();

        addAIMessage(
            "Something went wrong while processing your question.",
            []
        );

    }

    askButton.disabled = false;
}


function addUserMessage(text) {

    const wrapper =
        document.createElement("div");

    wrapper.className = "user-message";

    wrapper.innerHTML = `
        <div class="message">
            <p>${escapeHtml(text)}</p>
        </div>
    `;

    chatContainer.appendChild(wrapper);

    scrollToBottom();
}


function addAIMessage(answer, sources) {

    const wrapper =
        document.createElement("div");

    wrapper.className = "welcome-message";

    let sourceHTML = "";

    sources.forEach(source => {

        sourceHTML += `
            <span class="source">
                📄 ${escapeHtml(source.filename)}
                · Page ${source.page}
            </span>
        `;

    });

    wrapper.innerHTML = `

        <div class="ai-avatar">
            AI
        </div>

        <div class="message">

            <strong>
                Knowledge Assistant
            </strong>

            <p>
                ${escapeHtml(answer)}
            </p>

            ${sourceHTML}

        </div>
    `;

    chatContainer.appendChild(wrapper);

    scrollToBottom();
}


function addLoadingMessage() {

    const wrapper =
        document.createElement("div");

    wrapper.id = "loading-message";

    wrapper.className = "welcome-message";

    wrapper.innerHTML = `

        <div class="ai-avatar">
            AI
        </div>

        <div class="message">

            <strong>
                Knowledge Assistant
            </strong>

            <p>
                Searching your knowledge base...
            </p>

        </div>
    `;

    chatContainer.appendChild(wrapper);

    scrollToBottom();
}


function removeLoadingMessage() {

    const loading =
        document.getElementById(
            "loading-message"
        );

    if (loading) {
        loading.remove();
    }
}


function scrollToBottom() {

    chatContainer.scrollTop =
        chatContainer.scrollHeight;
}


function escapeHtml(text) {

    const div =
        document.createElement("div");

    div.textContent = text;

    return div.innerHTML;
}