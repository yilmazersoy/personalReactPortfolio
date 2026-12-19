import type { AnchorHTMLAttributes, ReactNode } from "react";

type ExternalLinkProps = Omit<AnchorHTMLAttributes<HTMLAnchorElement>, "target" | "rel"> & {
    href: string;
    children: ReactNode;
};

/** Opens in a new tab without giving the new page access to this one. */
export function ExternalLink({ children, ...rest }: ExternalLinkProps) {
    return (
        <a target="_blank" rel="noopener noreferrer" {...rest}>
            {children}
        </a>
    );
}
