import type { ReactNode } from "react";
import { useInView } from "../hooks/useInView";

export default function Reveal({
    children,
    delay = 0,
    className = "",
}: {
    children: ReactNode;
    delay?: number;
    className?: string;
}) {
    const { ref, inView } = useInView<HTMLDivElement>();

    return (
        <div
            ref={ref}
            className={`transition-all duration-600 ease-out ${
                inView
                    ? "translate-y-0 opacity-100"
                    : "-translate-y-6 opacity-0"
            } ${className}`}
            style={{ transitionDelay: inView ? `${delay}ms` : "0ms" }}
        >
            {children}
        </div>
    );
}
