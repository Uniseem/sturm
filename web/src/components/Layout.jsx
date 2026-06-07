import { NeuButton } from "./NeuButton.jsx";

export function HeroDecor() {
  return (
    <div className="relative mx-auto flex h-56 w-full max-w-md items-center justify-center lg:h-64">
      <div className="absolute h-40 w-40 rounded-full bg-background shadow-neu animate-float" />
      <div className="absolute h-28 w-28 rounded-full bg-background shadow-neu-inset-deep" />
      <div className="absolute h-16 w-16 rounded-2xl bg-gradient-to-br from-accent to-accent-light shadow-neu-sm" />
      <div className="absolute -right-2 top-6 grid grid-cols-3 gap-2">
        {Array.from({ length: 9 }).map((_, index) => (
          <span
            key={index}
            className="h-2 w-2 rounded-full bg-background shadow-neu-inset-sm"
          />
        ))}
      </div>
    </div>
  );
}

export function SiteHeader({ docsUrl, mobileOpen, onToggleMobile }) {
  return (
    <header className="sticky top-0 z-20 bg-background/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 md:px-8">
        <div>
          <p className="font-display text-2xl font-extrabold tracking-tight text-foreground md:text-3xl">
            Sturm <span className="text-accent">Lab</span>
          </p>
          <p className="mt-1 hidden text-sm text-muted md:block">
            多项式不可约性与实根分析
          </p>
        </div>

        <div className="hidden items-center gap-3 md:flex">
          <NeuButton
            variant="ghost"
            onClick={() => window.open(docsUrl, "_blank", "noopener,noreferrer")}
          >
            查看文档
          </NeuButton>
        </div>

        <NeuButton
          variant="secondary"
          className="min-h-11 px-4 md:hidden"
          onClick={onToggleMobile}
          aria-expanded={mobileOpen}
          aria-label={mobileOpen ? "关闭菜单" : "打开菜单"}
        >
          {mobileOpen ? "关闭" : "菜单"}
        </NeuButton>
      </div>

      {mobileOpen && (
        <div className="border-t border-transparent px-4 pb-4 md:hidden">
          <div className="rounded-[24px] bg-background p-4 shadow-neu">
            <NeuButton
              variant="ghost"
              className="w-full"
              onClick={() => window.open(docsUrl, "_blank", "noopener,noreferrer")}
            >
              查看文档
            </NeuButton>
          </div>
        </div>
      )}
    </header>
  );
}
