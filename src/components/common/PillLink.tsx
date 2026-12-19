import type { AnchorHTMLAttributes, ReactNode } from "react";

type PillLinkProps = AnchorHTMLAttributes<HTMLAnchorElement> & {
    href: string;
    tone?: "code" | "design";
    uppercase?: boolean;
    children: ReactNode;
};

const TONES = {
    code: "border-code text-code hover:bg-code",
    design: "border-design text-design hover:bg-design",
} as const;

/** Outlined, pill-shaped call-to-action link. */
export function PillLink({ tone = "code", uppercase = true, className = "", children, ...rest }: PillLinkProps) {
    return (
        <a
            className={`group inline-flex min-h-11 items-center justify-center gap-3 rounded-full border-2 px-8 py-3 font-mono text-sm transition-colors hover:text-bg ${uppercase ? "uppercase tracking-widest" : ""} ${TONES[tone]} ${className}`}
            {...rest}
        >
            {children}
        </a>
    );
}
