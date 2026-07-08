import Reveal from "../Reveal";
import { steps } from "./_partials/ProcessData";

export default function Process() {
    return (
        <Reveal>
            <section className="border-t border-white/10 px-6 py-20 md:px-12">
                <div className="mb-16 flex items-baseline justify-between">
                    <h2 className="font-display text-3xl font-bold md:text-4xl">
                        Süreç
                    </h2>
                </div>

                <div className="relative">
                    <div
                        aria-hidden
                        className="absolute left-4 top-0 h-full w-px bg-linear-to-b from-code via-design to-code/20 md:left-0 md:top-4 md:h-px md:w-full md:bg-linear-to-r"
                    />

                    <div className="grid grid-cols-1 gap-10 md:grid-cols-4 md:gap-6">
                        {steps.map((s) => (
                            <div
                                key={s.n}
                                className="relative pl-12 md:pl-0 md:pt-12"
                            >
                                <span className="absolute left-0 top-0 flex h-8 w-8 items-center justify-center rounded-full border-2 border-code bg-bg font-mono text-[11px] font-bold text-code md:left-1/2 md:-translate-x-1/2">
                                    {s.n}
                                </span>
                                <div className="md:text-center">
                                    <h3 className="font-display text-xl font-semibold text-ink">
                                        {s.title}
                                    </h3>
                                    <p className="mt-2 text-sm leading-relaxed text-ink-muted md:mx-auto md:max-w-[22ch]">
                                        {s.desc}
                                    </p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </section>
        </Reveal>
    );
}
