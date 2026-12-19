type SerifAccentProps = {
    children: string;
};

/** The italic serif letter that breaks up display headings ("E" in Ersoy, "o" in Profil). */
export function SerifAccent({ children }: SerifAccentProps) {
    return <span className="font-accent font-medium italic text-design">{children}</span>;
}
