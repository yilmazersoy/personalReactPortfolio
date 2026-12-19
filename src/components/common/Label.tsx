import type { ReactNode } from "react";

type LabelProps = {
    children: ReactNode;
};

export function Label({ children }: LabelProps) {
    return (
        <span className="inline-block rounded bg-design px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-widest text-bg">
            {children}
        </span>
    );
}
