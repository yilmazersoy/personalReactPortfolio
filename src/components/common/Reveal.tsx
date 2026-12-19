import type { ReactNode } from "react";
import { useInView } from "../../hooks/useInView";

type RevealProps = {
    children: ReactNode;
    className?: string;
};

/** Fades its content in the first time it scrolls into view. */
export function Reveal({ children, className = "" }: RevealProps) {
    const { ref, inView } = useInView<HTMLDivElement>();
    return (
        <div
            ref={ref}
            className={`transition-[opacity,translate] duration-700 ease-out ${
                inView ? "translate-y-0 opacity-100" : "translate-y-6 opacity-0"
            } ${className}`}
        >
            {children}
        </div>
    );
}
