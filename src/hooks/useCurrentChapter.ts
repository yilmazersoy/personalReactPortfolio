import { useSyncExternalStore } from "react";
import { CHAPTERS } from "../story/chapters";
import { getCurrentChapter, subscribeChapter } from "../story/storyProgress";
import type { Chapter } from "../types/story";

/** The chapter the visitor is currently in. Re-renders only when the chapter changes. */
export function useCurrentChapter(): Chapter {
    const index = useSyncExternalStore(subscribeChapter, getCurrentChapter, () => 0);
    return CHAPTERS[index];
}
