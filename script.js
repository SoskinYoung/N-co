const BACKEND_URL = "https://docs-c4ti.onrender.com/chat";

const form = document.getElementById("question-form");
const textarea = document.getElementById("question");
const answerDiv = document.getElementById("answer");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const text = textarea.value.trim();
  if (!text) {
    answerDiv.textContent = "Napiš dotaz.";
    return;
  }

  answerDiv.textContent = "Načítám odpověď…";

  try {
    const res = await fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text })
    });

    const data = await res.json();
    answerDiv.textContent = data.reply || data.error || `Chyba ${res.status}`;
  } catch (err) {
    answerDiv.textContent = "Nepodařilo se spojit se serverem.";
  }
});
