export function StatusBar({ status, message }) {
  const styles = {
    idle: "shadow-neu-inset text-muted",
    running: "shadow-neu-inset text-foreground",
    success: "text-accent-secondary shadow-neu-inset",
    error: "text-red-600 shadow-neu-inset",
  };

  const progress =
    status === "success" ? 100 : status === "running" ? 68 : status === "error" ? 100 : 0;

  return (
    <div className={`rounded-2xl bg-background px-4 py-3 ${styles[status] || styles.idle}`}>
      <div className="mb-2 flex items-center justify-between gap-3 text-sm font-medium">
        <span>{message}</span>
        {status === "running" && (
          <span className="h-2 w-2 animate-pulse-soft rounded-full bg-accent" />
        )}
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-background shadow-neu-inset-sm">
        <div
          className={`h-full rounded-full transition-all duration-500 ease-out ${
            status === "error"
              ? "bg-red-400"
              : status === "success"
                ? "bg-accent-secondary"
                : "bg-gradient-to-r from-accent to-accent-light"
          }`}
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  );
}
