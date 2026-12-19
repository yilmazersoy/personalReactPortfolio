import type { Chapter, ChapterId } from "../types/story";

// The single source of the scroll story: one night at the desk, 21:37 -> 03:00.
// Order here is the order on the page. Camera stops use three.js coordinates (metres, Y-up).
export const CHAPTERS: readonly Chapter[] = [
    {
        id: "intro",
        clock: "21:37",
        panel: "center",
        camera: { kind: "free", position: [2.18, 1.59, 3.0], target: [-0.65, 0.41, 0.56] },
    },
    {
        id: "about",
        clock: "22:40",
        panel: "left",
        camera: { kind: "screen", screen: "phone", distance: 0.5, shift: 0.13, lift: 0.04 },
    },
    {
        id: "services",
        clock: "23:55",
        panel: "right",
        camera: { kind: "screen", screen: "tablet", distance: 0.68, shift: 0.2, lift: 0.04 },
    },
    {
        id: "process",
        clock: "01:10",
        panel: "left",
        camera: { kind: "screen", screen: "monitor", distance: 1.45, shift: 0.38, lift: 0.08 },
    },
    {
        id: "projects",
        clock: "02:15",
        panel: "right",
        camera: { kind: "screen", screen: "laptop", distance: 0.8, shift: 0.24, lift: 0.1 },
    },
    {
        id: "contact",
        clock: "03:00",
        panel: "center",
        camera: { kind: "free", position: [0.95, 1.1, 1.25], target: [0.0, 0.28, 0.0] },
    },
];

export function getChapter(id: ChapterId): Chapter {
    const chapter = CHAPTERS.find((c) => c.id === id);
    if (!chapter) throw new Error(`Unknown chapter: ${id}`);
    return chapter;
}
