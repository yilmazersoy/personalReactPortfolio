function Sparkle({ className }: { className?: string }) {
    return (
        <svg viewBox="0 0 24 24" className={className} fill="currentColor">
            <path d="M12 0c0 5.5 1 9 3 11.5S20.5 15 24 15c-5.5 0-9 1-11.5 3S9 24 9 24c0-5.5-1-9-3-11.5S1 9 1 9c5.5 0 9-1 11.5-3S12 0 12 0z" />
        </svg>
    );
}

export default function Hero() {
    return (
        <header className="relative flex min-h-screen flex-col justify-between overflow-hidden px-6 py-10 md:px-12">
            <div
                aria-hidden
                className="pointer-events-none absolute inset-0 -z-10"
                style={{
                    background:
                        "radial-gradient(circle at 50% 30%,rgba(255,107,74,0.20) 0%,rgba(255,209,102,0.10) 35%,transparent 80%)",
                }}
            />

            <div className="flex flex-col gap-30">
                <div className="mb-14 flex flex-wrap items-center justify-center gap-x-3 gap-y-2 font-mono text-[10px] uppercase tracking-[0.2em] text-ink-muted md:justify-between md:text-xs">
                    <span>Web Tasarım</span>
                    <span aria-hidden className="text-design">
                        +
                    </span>
                    <span>Frontend Geliştirme</span>
                    <span aria-hidden className="text-design">
                        +
                    </span>
                    <span>UI / UX</span>
                    <span aria-hidden className="text-design">
                        +
                    </span>
                    <span>Marka Kimliği</span>
                </div>

                <div className="relative mx-auto max-w-5xl text-center">
                    <Sparkle className="absolute -left-2 top-2 h-6 w-6 text-design/70 md:left-10 md:h-8 md:w-8" />
                    <Sparkle className="absolute -right-2 bottom-6 h-5 w-5 text-code/70 md:right-14 md:h-7 md:w-7" />
                    <Sparkle className="absolute left-1/4 -top-6 h-3 w-3 text-ink/40" />

                    <h1
                        className="font-display font-extrabold uppercase leading-[0.85] text-ink md:text-6xl"
                        style={{ fontSize: "clamp(3.2rem, 11vw, 8.5rem)" }}
                    >
                        Yılmaz
                        <br />
                        <span
                            className="italic text-design"
                            style={{
                                fontFamily: "Georgia, serif",
                                fontWeight: 500,
                            }}
                        >
                            E
                        </span>
                        rsoy
                    </h1>

                    <p className="mx-auto mt-8 max-w-md font-mono text-xs uppercase tracking-[0.3em] text-code">
                        Frontend Developer &amp; UI/UX DESIGNER
                    </p>
                </div>
            </div>

            <div className="mx-auto max-w-3xl border-t border-white/10 pt-8 text-center">
                <a
                    href="././public/YilmazErsoy_FrontendDeveloper_CV.pdf"
                    download
                    className="group inline-flex items-center gap-3 rounded-full border-2 border-code px-8 py-3 font-mono text-sm uppercase tracking-widest text-code transition-colors hover:bg-code hover:text-bg"
                >
                    CV İndir
                    <svg
                        viewBox="0 0 24 24"
                        className="h-4 w-4 transition-transform group-hover:translate-y-0.5"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <path d="M12 4v12" />
                        <path d="M6 12l6 6 6-6" />
                        <path d="M4 20h16" />
                    </svg>
                </a>
            </div>

            <div className="mt-10 flex flex-col items-center gap-3">
                <span className="relative flex h-10 w-6 items-start justify-center rounded-full border-2 border-ink-muted/60 p-1.5">
                    <span className="h-1.5 w-1.5 animate-[scroll-dot_1.6s_ease-in-out_infinite] rounded-full bg-code" />
                </span>
                <span className="font-mono text-[10px] uppercase tracking-[0.3em] text-ink-muted">
                    Scroll
                </span>
            </div>
        </header>
    );
}
