import {
  CartesianGrid,
  ComposedChart,
  Line,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

function yAtX(plot, x) {
  let bestY = plot.y[0];
  let bestDistance = Infinity;
  plot.x.forEach((pointX, index) => {
    const distance = Math.abs(pointX - x);
    if (distance < bestDistance) {
      bestDistance = distance;
      bestY = plot.y[index];
    }
  });
  return bestY;
}

export function PlotChart({ plot, roots, leftBound, rightBound }) {
  if (!plot?.x?.length) {
    return (
      <div className="neu-well flex min-h-[280px] items-center justify-center text-sm text-muted">
        运行分析后显示函数图像
      </div>
    );
  }

  const data = plot.x.map((x, index) => ({
    x,
    y: plot.y[index],
  }));

  const rootPoints = roots
    .filter((root) => root >= leftBound && root <= rightBound)
    .map((root, index) => ({
      x: root,
      y: yAtX(plot, root),
      name: `x${index + 1}`,
    }));

  return (
    <div className="neu-well p-4 md:p-6">
      <div className="h-[280px] w-full md:h-[340px]">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={data} margin={{ top: 12, right: 12, left: 0, bottom: 8 }}>
            <CartesianGrid stroke="#A3B1C6" strokeDasharray="4 4" opacity={0.35} />
            <XAxis
              dataKey="x"
              type="number"
              domain={[leftBound, rightBound]}
              tick={{ fill: "#6B7280", fontSize: 12 }}
              stroke="#A3B1C6"
            />
            <YAxis tick={{ fill: "#6B7280", fontSize: 12 }} stroke="#A3B1C6" />
            <Tooltip
              contentStyle={{
                background: "#E0E5EC",
                border: "none",
                borderRadius: "16px",
                boxShadow:
                  "9px 9px 16px rgb(163,177,198,0.6), -9px -9px 16px rgba(255,255,255,0.5)",
              }}
            />
            <ReferenceLine y={0} stroke="#6B7280" strokeDasharray="4 4" />
            <ReferenceLine x={0} stroke="#6B7280" strokeDasharray="4 4" />
            <Line
              type="monotone"
              dataKey="y"
              stroke="#6C63FF"
              strokeWidth={2.5}
              dot={false}
              isAnimationActive={false}
            />
            <Scatter data={rootPoints} dataKey="y" fill="#38B2AC" />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
