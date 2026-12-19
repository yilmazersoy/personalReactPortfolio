import { T } from "../../content/tr";

export function ScrollHint() {
    return (
        <div aria-hidden="true" className="flex flex-col items-center gap-3">
            <span className="relative flex h-10 w-6 items-start justify-center rounded-full border-2 border-ink-muted/60 p-1.5">
                <span className="h-1.5 w-1.5 animate-scroll-dot rounded-full bg-code" />
            </span>
            <span className="font-mono text-[10px] uppercase tracking-[0.3em] text-ink-muted">{T.intro.scroll}</span>
        </div>
    );
}
