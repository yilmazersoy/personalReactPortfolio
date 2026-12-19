import { useEffect } from "react";
import { markSceneReady } from "../../lib/sceneStatus";

/** Rendered inside the scene's Suspense boundary: mounts only once every asset has loaded. */
export function SceneReady() {
    useEffect(() => markSceneReady(), []);
    return null;
}
