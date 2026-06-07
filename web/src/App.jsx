import { useEffect, useState } from "react";
import { HeroDecor, SiteHeader } from "./components/Layout.jsx";
import { LatexPreview } from "./components/LatexPreview.jsx";
import { MetricWell, NeuCard, SectionLabel } from "./components/NeuCard.jsx";
import { NeuButton } from "./components/NeuButton.jsx";
import { PlotChart } from "./components/PlotChart.jsx";
import { StatusBar } from "./components/StatusBar.jsx";
import { analyzePolynomial, checkHealth, exportRootsCsv } from "./lib/api.js";

const DOCS_URL =
  "https://taten.cn-nb1.rains3.com/sturm%E6%B1%82%E6%A0%B9%E8%BD%AF%E4%BB%B6%E8%AF%B4%E6%98%8E%E4%B9%A6.pdf";

export default function App() {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("idle");
  const [statusMessage, setStatusMessage] = useState("就绪");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [apiReady, setApiReady] = useState(true);

  useEffect(() => {
    checkHealth()
      .then((health) => {
        if (!health.api_key_configured) {
          setApiReady(false);
          setStatusMessage("后端未配置 API Key");
        }
      })
      .catch(() => {
        setApiReady(false);
        setStatusMessage("后端未连接，请先启动 API 服务");
      });
  }, []);

  async function handleAnalyze() {
    const text = input.trim();
    if (!text) {
      setError("请输入数学表达式或自然语言需求");
      setStatus("error");
      setStatusMessage("请输入表达式后再运行");
      return;
    }

    setLoading(true);
    setError("");
    setStatus("running");
    setStatusMessage("正在分析…");
    setResult(null);

    try {
      const data = await analyzePolynomial(text);
      setResult(data);
      setStatus("success");
      setStatusMessage("分析完成");
    } catch (err) {
      setError(err.message || "分析失败");
      setStatus("error");
      setStatusMessage("分析失败，请检查输入与网络");
    } finally {
      setLoading(false);
    }
  }

  function copyLatex() {
    if (!result?.latex) return;
    navigator.clipboard.writeText(result.latex);
    setStatusMessage("LaTeX 已复制");
  }

  function copyRoots() {
    if (!result) return;
    const text =
      result.roots.length > 0
        ? result.roots.map((root) => root.toFixed(8)).join("\n")
        : "无实根";
    navigator.clipboard.writeText(text);
    setStatusMessage("实根已复制");
  }

  return (
    <div className="min-h-screen bg-background">
      <SiteHeader
        docsUrl={DOCS_URL}
        mobileOpen={mobileOpen}
        onToggleMobile={() => setMobileOpen((open) => !open)}
      />

      <main className="mx-auto max-w-7xl px-4 pb-16 pt-6 md:px-8 md:pt-10">
        <section className="mb-10 grid items-center gap-10 lg:grid-cols-[1.1fr_0.9fr] lg:gap-12">
          <div>
            <SectionLabel>Polynomial Studio</SectionLabel>
            <h1 className="font-display text-5xl font-extrabold tracking-tight text-foreground md:text-6xl">
              清晰结构，
              <span className="bg-gradient-to-r from-accent to-accent-light bg-clip-text text-transparent">
                柔和深度
              </span>
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-relaxed text-muted md:text-lg">
              输入表达式或自然语言描述，自动标准化后完成不可约性判断、实根区间估计、Sturm
              序列求根与函数可视化。
            </p>
            {!apiReady && (
              <p className="mt-4 rounded-2xl bg-background px-4 py-3 text-sm text-muted shadow-neu-inset">
                请先在 Python 后端配置 DeepSeek API Key，并运行
                <code className="mx-1 text-foreground">uvicorn sturm_app.api.server:app --reload</code>
              </p>
            )}
          </div>
          <HeroDecor />
        </section>

        <div className="mb-8">
          <StatusBar status={status} message={statusMessage} />
        </div>

        <div className="grid gap-8 lg:grid-cols-[1.15fr_0.85fr] lg:gap-12">
          <div className="space-y-8">
            <NeuCard>
              <SectionLabel>Input</SectionLabel>
              <div className="relative">
                <textarea
                  value={input}
                  onChange={(event) => setInput(event.target.value)}
                  placeholder="例：x**4 - x - 1  或  生成一个四次不可约多项式"
                  rows={4}
                  className="focus-ring min-h-[120px] w-full resize-none rounded-2xl bg-background px-5 py-4 font-mono text-sm text-foreground shadow-neu-inset placeholder:text-placeholder focus:shadow-neu-inset-deep"
                />
                <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-sm text-muted">支持非标准写法与自然语言生成</p>
                  <NeuButton variant="primary" disabled={loading} onClick={handleAnalyze}>
                    {loading ? "分析中…" : "运行分析 →"}
                  </NeuButton>
                </div>
              </div>
            </NeuCard>

            <NeuCard>
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <SectionLabel>Formula</SectionLabel>
                <NeuButton variant="ghost" className="min-h-11 px-4" onClick={copyLatex} disabled={!result}>
                  复制 LaTeX
                </NeuButton>
              </div>
              <LatexPreview latex={result?.latex} fallback={error || "等待输入…"} />
            </NeuCard>

            <NeuCard>
              <SectionLabel>Visualization</SectionLabel>
              <div className="mt-2">
                <PlotChart
                  plot={result?.plot}
                  roots={result?.roots || []}
                  leftBound={result?.left_bound ?? -1}
                  rightBound={result?.right_bound ?? 1}
                />
              </div>
            </NeuCard>
          </div>

          <div className="space-y-8">
            <NeuCard hover={false} className="shadow-neu-inset-deep">
              <SectionLabel>Analysis</SectionLabel>
              <div className="grid gap-4 md:grid-cols-1">
                <MetricWell
                  label="不可约性"
                  value={result?.irreducibility || error || "—"}
                />
                <MetricWell
                  label="根区间估计"
                  value={
                    result
                      ? `[${result.left_bound.toFixed(6)}, ${result.right_bound.toFixed(6)}]`
                      : "—"
                  }
                />
              </div>
            </NeuCard>

            <NeuCard>
              <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                <SectionLabel>Real Roots</SectionLabel>
                <div className="flex flex-wrap gap-2">
                  <NeuButton variant="ghost" className="min-h-11 px-4" onClick={copyRoots} disabled={!result}>
                    复制
                  </NeuButton>
                  <NeuButton
                    variant="ghost"
                    className="min-h-11 px-4"
                    onClick={() => result && exportRootsCsv(result.roots)}
                    disabled={!result}
                  >
                    下载 CSV
                  </NeuButton>
                </div>
              </div>
              <div className="neu-well-shallow min-h-[160px] p-5">
                {result?.roots?.length ? (
                  <ul className="space-y-3">
                    {result.roots.map((root, index) => (
                      <li key={`${root}-${index}`} className="font-body text-sm text-foreground">
                        <span className="font-semibold text-accent">x{index + 1}</span> ={" "}
                        {root.toFixed(8)}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted">{result ? "无实根" : "运行分析后显示结果"}</p>
                )}
              </div>
            </NeuCard>
          </div>
        </div>
      </main>
    </div>
  );
}
