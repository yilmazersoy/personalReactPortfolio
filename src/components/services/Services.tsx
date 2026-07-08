import { useState } from "react";
import Reveal from "../Reveal";
import { services } from "./_partials/ServicesData";

export default function Services() {
    const [open, setOpen] = useState<string | null>(services[0].n);

    return (
        <Reveal>
            <section className="border-t border-white/10 px-6 py-20 md:px-12">
                <div className="mb-10 flex items-baseline justify-between">
                    <h2 className="font-display text-3xl font-bold md:text-4xl">
                        Hizmetler
                    </h2>
                </div>

                <div className="border-t border-white/10">
                    {services.map((s) => {
                        const isOpen = open === s.n;
                        return (
                            <div key={s.n} className="border-b border-white/10">
                                <button
                                    type="button"
                                    onClick={() => setOpen(isOpen ? null : s.n)}
                                    aria-expanded={isOpen}
                                    className="group flex w-full items-center gap-4 py-6 text-left transition-colors hover:text-code md:gap-8 md:py-8"
                                >
                                    <span
                                        className={`font-display text-2xl font-extrabold transition-colors md:text-4xl ${isOpen ? "text-code" : "text-white/15"}`}
                                    >
                                        {s.n}
                                    </span>
                                    <span className="flex-1">
                                        <span className="block font-display text-xl font-bold text-ink transition-colors group-hover:text-code md:text-3xl">
                                            {s.title}
                                        </span>
                                    </span>
                                    <span className="hidden font-mono text-[10px] uppercase tracking-widest text-ink-muted md:block">
                                        {s.tag}
                                    </span>
                                    <span
                                        className={`font-mono text-xl text-ink-muted transition-transform duration-300 ${isOpen ? "rotate-45 text-code" : ""}`}
                                        aria-hidden
                                    >
                                        +
                                    </span>
                                </button>

                                <div
                                    className={`grid overflow-hidden transition-all duration-300 ease-out ${isOpen ? "grid-rows-[1fr] pb-8 opacity-100" : "grid-rows-[0fr] opacity-0"}`}
                                >
                                    <div className="min-h-0">
                                        <p className="max-w-2xl pl-0 text-sm leading-relaxed text-ink-muted md:pl-18 md:text-base">
                                            {s.desc}
                                        </p>
                                        <span className="mt-3 inline-block font-mono text-[10px] uppercase tracking-widest text-design md:hidden">
                                            {s.tag}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </section>
        </Reveal>
    );
}
