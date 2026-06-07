import { useEffect, useRef } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";

export function LatexPreview({ latex, fallback = "等待输入…" }) {
  const ref = useRef(null);

  useEffect(() => {
    if (!ref.current) return;

    if (!latex) {
      ref.current.textContent = fallback;
      return;
    }

    try {
      katex.render(`f(x) = ${latex}`, ref.current, {
        throwOnError: false,
        displayMode: true,
      });
    } catch {
      ref.current.textContent = fallback;
    }
  }, [latex, fallback]);

  return (
    <div className="neu-well flex min-h-[88px] items-center justify-center px-4 py-5 text-center">
      <div ref={ref} className="max-w-full overflow-x-auto text-foreground" />
    </div>
  );
}
