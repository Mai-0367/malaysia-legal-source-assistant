const form = document.querySelector("#ask-form");
const result = document.querySelector("#result");
const button = document.querySelector("#ask-button");

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function showResult(data) {
  result.replaceChildren();
  result.classList.remove("hidden");
  const head = node("div", undefined, "result-head");
  head.append(node("span", data.status === "answered" ? "SOURCE-BASED ANSWER" : "NOT ENOUGH EVIDENCE", "badge" + (data.status === "answered" ? "" : " abstained")));
  head.append(node("span", `核对于 ${data.reviewed_on || "—"}`, "meta"));
  result.append(head, node("h2", data.status === "answered" ? "检索结果" : "暂不能回答"), node("p", data.answer || data.error || "发生错误"));
  if (data.jurisdiction) result.append(node("div", `适用范围：${data.jurisdiction}`, "meta"));
  if (data.sources && data.sources.length) {
    const section = node("div", undefined, "sources");
    section.append(node("b", "官方来源"));
    for (const source of data.sources) {
      const link = node("a", source.title + " ↗");
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      section.append(link);
    }
    result.append(section);
  }
  result.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  button.disabled = true;
  button.firstChild.textContent = "正在查询... ";
  try {
    const response = await fetch("/api/ask", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: form.question.value.trim(), domain: form.domain.value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request failed");
    showResult(data);
  } catch (error) {
    showResult({ status: "abstained", answer: `查询失败：${error.message}`, reviewed_on: "—", sources: [] });
  } finally {
    button.disabled = false;
    button.firstChild.textContent = "查询官方资料 ";
  }
});

document.querySelectorAll("[data-question]").forEach(example => {
  example.addEventListener("click", () => {
    form.question.value = example.dataset.question;
    form.domain.value = example.dataset.domain;
    form.question.focus();
  });
});
