import { T } from "../../content/tr";
import { ASSETS } from "../../lib/assets";

/** Shown instead of the 3D scene when WebGL is unavailable: a still render of the same room. */
export function NoWebGLFallback() {
    return (
        <div className="fixed inset-0">
            <img src={ASSETS.poster} alt={T.fallback.posterAlt} className="h-full w-full object-cover" />
            <div aria-hidden="true" className="absolute inset-0 bg-bg/40" />
        </div>
    );
}
