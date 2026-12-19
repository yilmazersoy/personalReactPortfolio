// Tells the DOM when the 3D scene has finished loading, without importing three.js
// into the main bundle.
const listeners = new Set<() => void>();
let ready = false;

export function markSceneReady(): void {
    if (ready) return;
    ready = true;
    listeners.forEach((notify) => notify());
}

export function isSceneReady(): boolean {
    return ready;
}

export function subscribeSceneReady(listener: () => void): () => void {
    listeners.add(listener);
    return () => listeners.delete(listener);
}
