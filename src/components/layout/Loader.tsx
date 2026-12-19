import { useEffect, useState, useSyncExternalStore } from "react";
import { T } from "../../content/tr";
import { LOADER_FADE_MS } from "../../lib/constants";
import { isSceneReady, subscribeSceneReady } from "../../lib/sceneStatus";

/** Covers the page until the 3D scene has loaded, then fades away. */
export function Loader() {
    const done = useSyncExternalStore(subscribeSceneReady, isSceneReady, () => false);
    const [removed, setRemoved] = useState(false);

    useEffect(() => {
        if (!done) return;
        const timer = setTimeout(() => setRemoved(true), LOADER_FADE_MS);
        return () => clearTimeout(timer);
    }, [done]);

    if (removed) return null;
    return (
        <div
            role="status"
            aria-live="polite"
            className={`fixed inset-0 z-50 flex flex-col items-center justify-center gap-4 bg-bg transition-opacity duration-900 ${
                done ? "pointer-events-none opacity-0" : "opacity-100"
            }`}
        >
            <span className="font-mono text-xs uppercase tracking-[0.3em] text-ink-muted">{T.loader.label}</span>
            <span aria-hidden="true" className="relative h-px w-40 overflow-hidden bg-white/10">
                <span className="absolute inset-y-0 left-0 w-1/3 animate-loader-sweep bg-ink" />
            </span>
        </div>
    );
}
