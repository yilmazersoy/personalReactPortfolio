import { EXPERIENCE } from "../../../content/about";
import { T } from "../../../content/tr";
import { Label } from "../../common/Label";

export function AboutExperience() {
    return (
        <div className="mt-12">
            <Label>{T.about.labels.experience}</Label>
            <ol className="mt-6 space-y-8 border-l border-white/10 pl-5.5">
                {EXPERIENCE.map((item) => (
                    <li key={item.title} className="relative">
                        <span aria-hidden="true" className="absolute -left-6.75 top-1.5 h-2.5 w-2.5 rounded-full bg-code" />
                        <span className="font-mono text-[10px] uppercase tracking-widest text-ink-muted">{item.date}</span>
                        <h4 className="mt-1 font-display text-base font-semibold text-ink">{item.title}</h4>
                        <p className="mt-1 text-sm text-ink-muted">{item.desc}</p>
                    </li>
                ))}
            </ol>
        </div>
    );
}
