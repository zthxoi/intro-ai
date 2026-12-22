
// Элементы страницы
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chat = document.getElementById("chat");
const sendButton = document.getElementById("send-button");
const status = document.getElementById("status");

const temperatureInput = document.getElementById("temperature");
const temperatureValue = document.getElementById("temperature-value");
const maxTokensSelect = document.getElementById("max-tokens");
const clearChatButton = document.getElementById("clear-chat");

// Настройки Ollama
const OLLAMA_URL = "http://localhost:11434/api/chat";
const MODEL_NAME = "qwen2.5:3b";

// Ключ для хранения истории в браузере
const STORAGE_KEY = "local-ai-chat-history";

// История переписки
const history = [];

const WELCOME_MESSAGE =
    "Привет! Я твой локальный AI-помощник. Задавай вопросы!";

// Загружаем историю из localStorage
function loadHistory() {
    try {
        const savedHistory = localStorage.getItem(STORAGE_KEY);

        if (!savedHistory) return;

        const parsedHistory = JSON.parse(savedHistory);

        if (!Array.isArray(parsedHistory)) return;

        parsedHistory.forEach(message => {
            if (
                (message.role === "user" ||
                 message.role === "assistant") &&
                typeof message.content === "string"
            ) {
                history.push(message);
            }
        });
    } catch (error) {
        console.error("Не удалось загрузить историю:", error);
    }
}

// Сохраняем историю в localStorage
function saveHistory() {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
    } catch (error) {
        console.error("Не удалось сохранить историю:", error);
    }
}

// Добавление сообщения на страницу
function addMessage(text, role) {
    const message = document.createElement("div");

    message.classList.add("message", role);
    message.textContent = text;

    chat.appendChild(message);
    chat.scrollTop = chat.scrollHeight;

    return message;
}

// Отображение сохранённой истории
function renderHistory() {
    chat.innerHTML = "";

    if (history.length === 0) {
        addMessage(WELCOME_MESSAGE, "assistant");
        return;
    }

    history.forEach(message => {
        addMessage(message.content, message.role);
    });
}

// Отправка запроса Ollama
async function sendMessage(text) {
    const requestMessages = [
        ...history,
        {
            role: "user",
            content: text
        }
    ];

    const response = await fetch(OLLAMA_URL, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            model: MODEL_NAME,
            messages: requestMessages,
            stream: false,
            options: {
                temperature: Number(temperatureInput.value),
                num_predict: Number(maxTokensSelect.value)
            }
        })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Ошибка сервера Ollama");
    }

    const answer = data.message?.content;

    if (!answer) {
        throw new Error("Модель вернула пустой ответ");
    }

    // Записываем диалог в историю
    history.push(
        { role: "user", content: text },
        { role: "assistant", content: answer }
    );

    saveHistory();

    return answer;
}

// Обновляем отображение температуры
temperatureInput.addEventListener("input", () => {
    temperatureValue.textContent = Number(
        temperatureInput.value
    ).toFixed(1);
});

// Обработка отправки сообщения
chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (sendButton.disabled) return;

    const text = userInput.value.trim();

    if (!text) return;

    addMessage(text, "user");
    userInput.value = "";

    sendButton.disabled = true;
    clearChatButton.disabled = true;

    sendButton.textContent = "Думаю...";
    status.textContent = "Модель генерирует ответ...";

    try {
        const answer = await sendMessage(text);

        addMessage(answer, "assistant");

        status.textContent = "Ollama подключена";
    } catch (error) {
        console.error("Ошибка:", error);

        let errorText = error.message;

        if (error instanceof TypeError) {
            errorText =
                "Не удалось подключиться к Ollama. " +
                "Проверь, запущен ли сервер.";
        }

        addMessage("Ошибка: " + errorText, "error");

        status.textContent = "Ошибка соединения";
    } finally {
        sendButton.disabled = false;
        clearChatButton.disabled = false;

        sendButton.textContent = "Отправить";
        userInput.focus();
    }
});

// Очистка истории
clearChatButton.addEventListener("click", () => {
    history.length = 0;

    localStorage.removeItem(STORAGE_KEY);

    renderHistory();

    status.textContent = "История очищена";
});

// При открытии страницы восстанавливаем переписку
loadHistory();
renderHistory();
