export async function analyzePolynomial(input) {
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input }),
  });

  const payload = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(payload.detail || "分析请求失败");
  }

  return payload;
}

export async function checkHealth() {
  const response = await fetch("/api/health");
  if (!response.ok) {
    throw new Error("后端不可用");
  }
  return response.json();
}

export function exportRootsCsv(roots) {
  const lines = ["index,root"];
  if (roots.length === 0) {
    lines.push("1,无实根");
  } else {
    roots.forEach((root, index) => {
      lines.push(`${index + 1},${root.toFixed(8)}`);
    });
  }

  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "roots.csv";
  anchor.click();
  URL.revokeObjectURL(url);
}
