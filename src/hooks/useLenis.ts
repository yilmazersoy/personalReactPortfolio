import { useEffect } from "react";
import Lenis from "lenis";
import { gsap, ScrollTrigger } from "../lib/gsap";
import { LENIS_DURATION } from "../lib/constants";

/** The single smooth-scroll instance of the page, driven by the GSAP ticker. */
export function useLenis(enabled: boolean): void {
    useEffect(() => {
        if (!enabled) return;
        const lenis = new Lenis({ duration: LENIS_DURATION, autoRaf: false });
        const tick = (time: number) => lenis.raf(time * 1000);
        lenis.on("scroll", ScrollTrigger.update);
        gsap.ticker.add(tick);
        gsap.ticker.lagSmoothing(0);
        return () => {
            gsap.ticker.remove(tick);
            lenis.destroy();
        };
    }, [enabled]);
}
