export function NeuButton({
  children,
  variant = "secondary",
  className = "",
  disabled = false,
  ...props
}) {
  const base =
    "inline-flex min-h-12 items-center justify-center gap-2 rounded-2xl px-6 font-body text-sm font-semibold transition-all duration-300 ease-out focus-ring disabled:cursor-not-allowed disabled:opacity-60";

  const variants = {
    primary:
      "bg-accent text-white shadow-neu hover:-translate-y-0.5 hover:shadow-neu-hover active:translate-y-0.5 active:shadow-neu-accent-inset",
    secondary:
      "bg-background text-foreground shadow-neu hover:-translate-y-0.5 hover:shadow-neu-hover active:translate-y-0.5 active:shadow-neu-inset-sm",
    ghost:
      "bg-background text-muted shadow-neu-sm hover:-translate-y-0.5 hover:text-foreground hover:shadow-neu active:translate-y-0.5 active:shadow-neu-inset-sm",
  };

  return (
    <button
      type="button"
      className={`${base} ${variants[variant]} ${className}`}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
}
