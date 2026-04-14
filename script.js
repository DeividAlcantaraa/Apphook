const form = document.getElementById("script-form");
const button = document.getElementById("submit-button");
const statusBox = document.getElementById("status");
const resultBox = document.getElementById("result");
const hookOutput = document.getElementById("hook-output");
const actsOutput = document.getElementById("acts-output");
const scriptOutput = document.getElementById("script-output");
const researchOutput = document.getElementById("research-output");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const niche = document.getElementById("niche").value.trim();
  const context = document.getElementById("context").value.trim();
  const goal = document.getElementById("goal").value.trim();

  if (!niche || !context) {
    statusBox.textContent = "Preencha nicho e contexto para continuar.";
    return;
  }

  button.disabled = true;
  statusBox.textContent = "Pesquisando hooks na internet e montando o roteiro...";
  resultBox.classList.add("hidden");

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ niche, context, goal })
    });

    if (!response.ok) {
      throw new Error("Falha ao gerar o roteiro.");
    }

    const data = await response.json();
    renderResult(data);
    statusBox.textContent = "Roteiro pronto. Você pode ajustar o briefing e gerar outra versão.";
    resultBox.classList.remove("hidden");
  } catch (error) {
    statusBox.textContent = "Não consegui gerar agora. Verifique se o servidor está rodando e tente novamente.";
    console.error(error);
  } finally {
    button.disabled = false;
  }
});

function renderResult(data) {
  hookOutput.textContent = data.selected_hook;
  scriptOutput.textContent = data.full_script;

  actsOutput.innerHTML = "";
  data.acts.forEach((act) => {
    const article = document.createElement("article");
    article.className = "act-card";
    article.innerHTML = `<strong>${act.title}</strong><span>${act.content}</span>`;
    actsOutput.appendChild(article);
  });

  researchOutput.innerHTML = "";
  data.research.forEach((item) => {
    const div = document.createElement("div");
    div.className = "research-item";
    div.innerHTML = `
      <a href="${item.link}" target="_blank" rel="noreferrer">${item.title}</a>
      <p>${item.snippet}</p>
    `;
    researchOutput.appendChild(div);
  });
}
