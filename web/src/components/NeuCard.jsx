export function NeuCard({ children, className = "", hover = true }) {
  return (
    <section className={`neu-card ${hover ? "neu-card-hover" : ""} ${className}`}>
      {children}
    </section>
  );
}

export function SectionLabel({ children }) {
  return (
    <div className="mb-4 inline-flex items-center gap-3 rounded-full bg-background px-4 py-2 shadow-neu-inset-sm">
      <span className="h-2.5 w-2.5 animate-pulse-soft rounded-full bg-accent" />
      <span className="font-body text-xs font-semibold uppercase tracking-[0.18em] text-accent">
        {children}
      </span>
    </div>
  );
}

export function MetricWell({ label, value }) {
  return (
    <div className="rounded-[24px] bg-background p-5 shadow-neu-inset-deep">
      <p className="mb-2 font-body text-xs font-semibold uppercase tracking-[0.14em] text-muted">
        {label}
      </p>
      <p className="font-body text-sm font-medium leading-relaxed text-foreground">{value}</p>
    </div>
  );
}
