import { lazy, Suspense, useState } from "react";
import { Loader } from "./components/layout/Loader";
import { NoWebGLFallback } from "./components/layout/NoWebGLFallback";
import { StoryClock } from "./components/layout/StoryClock";
import { Story } from "./components/sections/Story";
import { useLenis } from "./hooks/useLenis";
import { useReducedMotion } from "./hooks/useReducedMotion";
import { hasWebGL } from "./lib/webgl";

// three.js is large: load it in its own chunk so the text content can render first
const Experience = lazy(() => import("./three/Experience").then((m) => ({ default: m.Experience })));

export default function App() {
    const reducedMotion = useReducedMotion();
    const [webgl] = useState(hasWebGL);
    useLenis(!reducedMotion);

    return (
        <>
            {webgl ? (
                <Suspense fallback={null}>
                    <Experience reducedMotion={reducedMotion} />
                </Suspense>
            ) : (
                <NoWebGLFallback />
            )}
            <StoryClock />
            <Story />
            {webgl && <Loader />}
        </>
    );
}
