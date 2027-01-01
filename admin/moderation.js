const endpoint = "https://api.github.com/repos/degeferreira/website-moderation/contents/queue.json";
const form = document.querySelector("form");
const status = document.querySelector("[role=status]");
const list = document.querySelector("section");
let token;
let queue;
let sha;

async function request(options = {}) {
  const response = await fetch(endpoint, {
    ...options,
    cache: "no-store",
    headers: { Authorization: "Bearer " + token, Accept: "application/vnd.github+json" },
  });
  if (!response.ok) throw new Error("GitHub: " + response.status);
  return response.json();
}

function render() {
  list.replaceChildren();
  for (const [id, item] of Object.entries(queue)) {
    if (item.status !== "pending") continue;
    const article = document.createElement("article");
    const title = document.createElement("strong");
    title.textContent = item.author + " · " + item.source;
    const target = document.createElement("p");
    target.textContent = item.target;
    const body = document.createElement("p");
    body.textContent = item.text;
    article.append(title, target, body);
    for (const [label, decision] of [["Aprovar", "approved"], ["Rejeitar", "rejected"]]) {
      const button = document.createElement("button");
      button.textContent = label;
      button.onclick = () => decide(id, decision);
      article.append(button);
    }
    list.append(article);
  }
  status.textContent = list.children.length ? "Pendências: " + list.children.length : "Nenhuma resposta pendente.";
}

async function decide(id, decision) {
  list.querySelectorAll("button").forEach(button => button.disabled = true);
  const updated = { ...queue, [id]: { ...queue[id], status: decision } };
  const bytes = new TextEncoder().encode(JSON.stringify(updated, null, 2) + "\n");
  try {
    const result = await request({
      method: "PUT",
      body: JSON.stringify({
        sha, message: "Revisar resposta",
        content: btoa(Array.from(bytes, byte => String.fromCharCode(byte)).join("")),
      }),
    });
    sha = result.content.sha;
    queue = updated;
    render();
    status.textContent += " Decisão salva. A próxima coleta atualizará o site.";
  } catch (error) {
    status.textContent = error.message + ". Busque as pendências novamente antes de decidir.";
  }
}

form.onsubmit = async event => {
  event.preventDefault();
  token = form.elements.token.value.trim();
  form.reset();
  list.replaceChildren();
  status.textContent = "Carregando…";
  try {
    const file = await request();
    sha = file.sha;
    queue = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(file.content), c => c.charCodeAt(0))));
    render();
  } catch (error) {
    status.textContent = error.message + ". Confira o acesso ao repositório privado.";
  }
};
