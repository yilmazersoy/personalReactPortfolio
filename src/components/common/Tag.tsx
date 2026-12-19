import type { ReactNode } from "react";

type TagProps = {
    children: ReactNode;
    rounded?: "full" | "sm";
};

export function Tag({ children, rounded = "full" }: TagProps) {
    return (
        <span
            lang="en"
            className={`border border-white/15 px-2 py-1 font-mono text-[10px] uppercase tracking-wide text-ink-muted ${
                rounded === "full" ? "rounded-full" : "rounded"
            }`}
        >
            {children}
        </span>
    );
}
