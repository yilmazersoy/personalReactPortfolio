import { useEffect, useRef, useState } from "react";
import { REVEAL_ROOT_MARGIN, REVEAL_THRESHOLD } from "../lib/constants";
import { useReducedMotion } from "./useReducedMotion";

/** True once the element has scrolled into view (immediately when motion is reduced). */
export function useInView<T extends HTMLElement>(threshold = REVEAL_THRESHOLD) {
    const ref = useRef<T>(null);
    const reducedMotion = useReducedMotion();
    const [seen, setSeen] = useState(false);
    const inView = seen || reducedMotion;

    useEffect(() => {
        if (inView) return;
        const node = ref.current;
        if (!node) return;
        const observer = new IntersectionObserver(
            ([entry]) => {
                if (entry.isIntersecting) {
                    setSeen(true);
                    observer.disconnect();
                }
            },
            { threshold, rootMargin: REVEAL_ROOT_MARGIN },
        );
        observer.observe(node);
        return () => observer.disconnect();
    }, [threshold, inView]);

    return { ref, inView };
}
