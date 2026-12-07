const form = document.getElementById("note-form");
const input = document.getElementById("note-input");
const list = document.getElementById("notes-list");
const error = document.getElementById("error");
const API_BASE = "http://localhost:5000";

function showError(message) {
  error.textContent = message;
  error.hidden = false;
}

function clearError() {
  error.textContent = "";
  error.hidden = true;
}

function renderNotes(notes) {
  list.replaceChildren();
  for (const note of notes) {
    const item = document.createElement("li");
    item.textContent = note.text;
    list.append(item);
  }
}

async function loadNotes() {
  try {
    const response = await fetch(`${API_BASE}/api/notes`);
    if (!response.ok) throw new Error("Could not load notes.");
    renderNotes(await response.json());
  } catch (err) {
    showError(err.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) {
    showError("Please enter a note.");
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/api/notes`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.error || "Could not add note.");
    }
    input.value = "";
    clearError();
    await loadNotes();
  } catch (err) {
    showError(err.message);
  }
});

loadNotes();
