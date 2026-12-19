import type { ReactNode } from "react";
import { getChapter } from "../../story/chapters";
import type { ChapterId, PanelSide } from "../../types/story";

type ChapterSectionProps = {
    id: ChapterId;
    /** id of the heading that names this section */
    labelledBy: string;
    /** "bare" leaves the 3D scene fully visible (intro) */
    variant?: "panel" | "bare";
    children: ReactNode;
};

const SIDES: Record<PanelSide, string> = {
    left: "md:mr-auto md:max-w-xl",
    right: "md:ml-auto md:max-w-xl",
    center: "mx-auto max-w-3xl text-center",
};

/** One chapter of the scroll story. The camera reaches this chapter's stop as the section arrives. */
export function ChapterSection({ id, labelledBy, variant = "panel", children }: ChapterSectionProps) {
    const chapter = getChapter(id);
    const panel =
        variant === "panel"
            ? `w-full rounded-3xl border border-white/10 bg-panel p-6 backdrop-blur-md md:p-10 ${SIDES[chapter.panel]}`
            : "w-full";
    return (
        <section
            id={id}
            data-chapter={id}
            aria-labelledby={labelledBy}
            className="relative flex min-h-svh items-center px-6 py-24 md:px-12"
        >
            <div className={panel}>{children}</div>
        </section>
    );
}
