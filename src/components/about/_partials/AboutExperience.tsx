import Label from "./AboutLabel";
import { experience } from "./AboutData";

export default function ExperienceTimeline() {
    return (
        <div className="mt-12">
            <Label>Deneyim</Label>
            <div className="mt-6 space-y-8 border-l border-white/10 pl-5.5">
                {experience.map((item, i) => (
                    <div key={i} className="relative">
                        <span className="absolute -left-6.75 top-1.5 h-2.5 w-2.5 rounded-full bg-code" />
                        <span className="font-mono text-[10px] uppercase tracking-widest text-ink-muted">
                            {item.date}
                        </span>
                        <h4 className="mt-1 font-display text-base font-semibold text-ink">
                            {item.title}
                        </h4>
                        <p className="mt-1 text-sm text-ink-muted">
                            {item.desc}
                        </p>
                    </div>
                ))}
            </div>
        </div>
    );
}
