import type { Service } from "../../../types/content";

type ServiceItemProps = {
    service: Service;
    open: boolean;
    onToggle: () => void;
};

export function ServiceItem({ service, open, onToggle }: ServiceItemProps) {
    const panelId = `service-${service.n}`;
    return (
        <div className="border-b border-white/10">
            <h3>
                <button
                    type="button"
                    onClick={onToggle}
                    aria-expanded={open}
                    aria-controls={panelId}
                    className="group flex min-h-11 w-full items-center gap-4 py-5 text-left transition-colors hover:text-code"
                >
                    <span className={`font-display text-2xl font-extrabold transition-colors ${open ? "text-code" : "text-white/15"}`}>
                        {service.n}
                    </span>
                    <span className="flex-1 font-display text-xl font-bold text-ink transition-colors group-hover:text-code">
                        {service.title}
                    </span>
                    <span
                        aria-hidden="true"
                        className={`font-mono text-xl text-ink-muted transition-transform duration-300 ${open ? "rotate-45 text-code" : ""}`}
                    >
                        +
                    </span>
                </button>
            </h3>
            <div
                id={panelId}
                className={`grid overflow-hidden transition-[grid-template-rows,opacity] duration-300 ease-out ${
                    open ? "grid-rows-[1fr] pb-6 opacity-100" : "grid-rows-[0fr] opacity-0"
                }`}
            >
                <div className="min-h-0">
                    <p className="text-sm leading-relaxed text-ink-muted">{service.desc}</p>
                    <span lang="en" className="mt-3 inline-block font-mono text-[10px] uppercase tracking-widest text-design">
                        {service.tag}
                    </span>
                </div>
            </div>
        </div>
    );
}
