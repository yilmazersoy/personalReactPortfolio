import { T } from "../../content/tr";
import { useCurrentChapter } from "../../hooks/useCurrentChapter";

/** The night's clock in the corner: 21:37 at the start, 03:00 at the end. */
export function StoryClock() {
    const chapter = useCurrentChapter();
    return (
        <div
            aria-hidden="true"
            className="pointer-events-none fixed right-6 top-6 z-40 flex items-baseline gap-2 font-mono text-ink-muted md:right-12"
        >
            <span className="text-[10px] uppercase tracking-[0.3em]">{T.story.clockLabel}</span>
            <span className="text-sm tabular-nums text-ink">{chapter.clock}</span>
        </div>
    );
}
