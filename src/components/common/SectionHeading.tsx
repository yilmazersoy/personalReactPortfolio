import type { ReactNode } from "react";

type SectionHeadingProps = {
    id: string;
    children: ReactNode;
};

export function SectionHeading({ id, children }: SectionHeadingProps) {
    return (
        <h2 id={id} className="mb-8 font-display text-3xl font-bold text-ink md:text-4xl">
            {children}
        </h2>
    );
}
