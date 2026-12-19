import type { RefObject } from "react";
import { ScrollTrigger, useGSAP } from "../lib/gsap";
import { setSectionProgress } from "../story/storyProgress";

/**
 * Tracks every `[data-chapter]` section inside the container. A section's progress runs
 * from 0 to 1 while its top edge travels from the bottom to the top of the viewport,
 * which is when the camera moves to that chapter.
 */
export function useStoryProgress(container: RefObject<HTMLElement | null>): void {
    useGSAP(
        () => {
            const sections = container.current?.querySelectorAll<HTMLElement>("[data-chapter]") ?? [];
            sections.forEach((section, index) => {
                ScrollTrigger.create({
                    trigger: section,
                    start: "top bottom",
                    end: "top top",
                    onUpdate: (self) => setSectionProgress(index, self.progress),
                    onRefresh: (self) => setSectionProgress(index, self.progress),
                });
            });
        },
        { scope: container },
    );
}
