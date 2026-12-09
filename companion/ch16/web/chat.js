// The chat page's behavior. You don't need to write JavaScript for this
// book. Read it like a map: find which server address each part calls.

// A random ID nobody can guess, made fresh each time the page opens.
const sessionId = crypto.randomUUID();

const messages = document.querySelector("#messages");
const form = document.querySelector("#chat-form");
const input = document.querySelector("#question");
const sendButton = document.querySelector("#send");
const resetButton = document.querySelector("#reset");

// Add one speech bubble to the page and return it.
function addMessage(role, text) {
  const bubble = document.createElement("div");
  bubble.className = "message " + role;
  bubble.textContent = text;
  messages.appendChild(bubble);
  return bubble;
}

// When you click Send: POST the question to /chat/stream,
// then add each piece of the answer to the bubble as it arrives.
async function sendQuestion(event) {
  event.preventDefault();
  const question = input.value.trim();
  if (question === "") {
    return;
  }
  input.value = "";
  sendButton.disabled = true;  // one question at a time
  addMessage("user", question);
  const bubble = addMessage("assistant", "");

  try {
    const response = await fetch("/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: question }),
    });
    if (!response.ok) {
      bubble.textContent = "Something went wrong: " + response.status;
      return;
    }
    const stream = response.body.pipeThrough(new TextDecoderStream());
    const reader = stream.getReader();
    while (true) {
      const result = await reader.read();
      if (result.done) {
        break;
      }
      bubble.textContent += result.value;
    }
  } catch (error) {
    bubble.textContent = "Can't reach the server. Is it running?";
  } finally {
    sendButton.disabled = false;
  }
}

// When you click Start over: POST to /reset/{session_id}.
async function startOver() {
  await fetch("/reset/" + sessionId, { method: "POST" });
  messages.textContent = "";
}

form.addEventListener("submit", sendQuestion);
resetButton.addEventListener("click", startOver);
