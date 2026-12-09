// The page and the API come from the same server (Section 16.8).
const sessionId = crypto.randomUUID();

const documentList = document.querySelector("#documents");
const uploadForm = document.querySelector("#upload-form");
const fileInput = document.querySelector("#file");
const uploadStatus = document.querySelector("#upload-status");
const messages = document.querySelector("#messages");
const uploadButton = document.querySelector("#upload-form button");
const chatForm = document.querySelector("#chat-form");
const questionInput = document.querySelector("#question");
const askButton = document.querySelector("#chat-form button");

function showDocuments(names) {
  documentList.textContent = "";
  for (const name of names) {
    const item = document.createElement("li");
    item.textContent = name;
    documentList.appendChild(item);
  }
}

function addBubble(className, text) {
  const bubble = document.createElement("div");
  bubble.className = className;
  bubble.textContent = text;
  messages.appendChild(bubble);
  return bubble;
}

async function loadDocuments() {
  const response = await fetch("/documents/" + sessionId);
  const data = await response.json();
  showDocuments(data.documents);
}

async function uploadFile(event) {
  event.preventDefault();
  if (fileInput.files.length === 0) {
    uploadStatus.textContent = "Choose a .txt file first.";
    return;
  }
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  uploadStatus.textContent = "Reading the file...";
  uploadButton.disabled = true;
  try {
    const response = await fetch("/documents/" + sessionId, {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) {
      const msg = typeof data.detail === "string"
        ? data.detail : "Invalid file.";
      uploadStatus.textContent = "Upload failed: " + msg;
      return;
    }
    uploadStatus.textContent = "Done. You can ask about it now.";
    fileInput.value = "";
    showDocuments(data.documents);
  } catch (error) {
    uploadStatus.textContent = "Upload failed. Please try again.";
  } finally {
    uploadButton.disabled = false;
  }
}

async function postJson(path, body) {
  return await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

async function askQuestion(event) {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (question === "") {
    return;
  }
  questionInput.value = "";
  askButton.disabled = true;
  addBubble("message user", question);
  const bubble = addBubble("message assistant", "Searching...");
  const body = { session_id: sessionId, question: question };

  try {
    const found = await postJson("/sources", body);
    const data = await found.json();
    if (!found.ok) {
      const msg = typeof data.detail === "string"
        ? data.detail : "Invalid request.";
      bubble.textContent = "Sorry: " + msg;
      return;
    }
    addBubble("sources", "Sources: " + data.sources.join(", "));
    bubble.textContent = "Writing an answer...";

    const response = await postJson("/ask/stream", body);
    if (!response.ok) {
      const problem = await response.json();
      const msg = typeof problem.detail === "string"
        ? problem.detail : "Invalid request.";
      bubble.textContent = "Sorry: " + msg;
      return;
    }
    const stream = response.body.pipeThrough(new TextDecoderStream());
    const reader = stream.getReader();
    bubble.textContent = "";
    while (true) {
      const result = await reader.read();
      if (result.done) {
        break;
      }
      bubble.textContent += result.value;
    }
  } catch (error) {
    bubble.textContent = "Something went wrong. Please try again.";
  } finally {
    askButton.disabled = false;
  }
}

uploadForm.addEventListener("submit", uploadFile);
chatForm.addEventListener("submit", askQuestion);
loadDocuments();
