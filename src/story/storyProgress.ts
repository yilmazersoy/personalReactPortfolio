// Shared scroll position of the story, written by useStoryProgress (DOM side)
// and read every frame by the camera. Kept outside React so scrolling never re-renders.
import { CHAPTERS } from "./chapters";

const sectionProgress: number[] = CHAPTERS.map(() => 0);
const listeners = new Set<() => void>();
let currentChapter = 0;

/** 0 = intro, 1 = about ... fractional values are transitions between chapters. */
export function getStoryPosition(): number {
    const sum = sectionProgress.reduce((acc, p) => acc + p, 0);
    return Math.min(CHAPTERS.length - 1, Math.max(0, sum - 1));
}

export function setSectionProgress(index: number, progress: number): void {
    sectionProgress[index] = progress;
    const chapter = Math.round(getStoryPosition());
    if (chapter !== currentChapter) {
        currentChapter = chapter;
        listeners.forEach((notify) => notify());
    }
}

export function getCurrentChapter(): number {
    return currentChapter;
}

export function subscribeChapter(listener: () => void): () => void {
    listeners.add(listener);
    return () => listeners.delete(listener);
}
