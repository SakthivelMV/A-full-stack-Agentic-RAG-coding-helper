export async function askBackend(query: string, top_k = 8, lang: string = "auto") {
  const res = await fetch("http://localhost:8000/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, top_k, lang }),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Backend error ${res.status}`);
  }
  return res.json();
}
