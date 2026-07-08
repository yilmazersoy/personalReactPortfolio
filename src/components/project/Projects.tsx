import Reveal from "../Reveal";
import { projects } from "./_partials/ProjectData";

export default function Projects() {
    return (
        <Reveal>
            <section className="border-t border-white/10 px-6 py-20 md:px-12">
                <div className="mb-10 flex items-baseline justify-between">
                    <h2 className="font-display text-3xl font-bold md:text-4xl">
                        Projeler
                    </h2>
                </div>

                <div className="divide-y divide-white/10 border-y border-white/10">
                    {projects.map((p) => (
                        <a
                            key={p.name}
                            href={p.href}
                            target="_blank"
                            rel="noreferrer"
                            className="group -mx-2 flex flex-col gap-3 rounded-lg px-2 py-6 transition-colors hover:bg-surface/50 md:flex-row md:items-center md:justify-between"
                        >
                            <div>
                                <h3 className="font-display text-2xl font-semibold transition-colors group-hover:text-design md:text-3xl">
                                    {p.name}
                                </h3>
                                <p className="mt-1 text-sm text-ink-muted">
                                    {p.sub}
                                </p>
                            </div>
                            <div className="flex items-center gap-3">
                                <div className="flex flex-wrap gap-2">
                                    {p.tags.map((t) => (
                                        <span
                                            key={t}
                                            className="rounded-full border border-white/15 px-2 py-1 font-mono text-[10px] uppercase tracking-wide text-ink-muted"
                                        >
                                            {t}
                                        </span>
                                    ))}
                                </div>
                                <span className="font-mono text-sm text-code opacity-0 transition-opacity group-hover:opacity-100">
                                    İncele →
                                </span>
                            </div>
                        </a>
                    ))}
                </div>
            </section>
        </Reveal>
    );
}
