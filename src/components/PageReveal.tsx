import { useEffect, useState, type ReactNode } from "react";

export default function PageReveal({ children }: { children: ReactNode }) {
    const [revealed, setRevealed] = useState(() => {
        if (typeof window === "undefined") return false;
        return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    });

    useEffect(() => {
        if (revealed) return;
        const t = setTimeout(() => setRevealed(true), 500);
        return () => clearTimeout(t);
    }, [revealed]);

    return (
        <>
            <div
                aria-hidden
                className={`pointer-events-none fixed inset-0 z-50 bg-bg transition-opacity duration-1100 ease-[cubic-bezier(0.65,0,0.35,1)] ${
                    revealed ? "opacity-0" : "opacity-100"
                }`}
            />

            <div
                className={`origin-center transition-all duration-1400 ease-[cubic-bezier(0.16,1,0.3,1)] ${
                    revealed
                        ? "scale-100 opacity-100"
                        : "scale-[1.05] opacity-0"
                }`}
            >
                {children}
            </div>
        </>
    );
}
