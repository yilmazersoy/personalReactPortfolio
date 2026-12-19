import { PROCESS_STEPS } from "../../../content/process";
import { T } from "../../../content/tr";
import { Reveal } from "../../common/Reveal";
import { SectionHeading } from "../../common/SectionHeading";
import { ChapterSection } from "../ChapterSection";

export function Process() {
    return (
        <ChapterSection id="process" labelledBy="process-title">
            <Reveal>
                <SectionHeading id="process-title">{T.process.title}</SectionHeading>
                <ol className="relative space-y-10">
                    <span
                        aria-hidden="true"
                        className="absolute left-4 top-0 h-full w-px bg-linear-to-b from-code via-design to-code/20"
                    />
                    {PROCESS_STEPS.map((step) => (
                        <li key={step.n} className="relative pl-14">
                            <span className="absolute left-0 top-0 flex h-8 w-8 items-center justify-center rounded-full border-2 border-code bg-bg font-mono text-[11px] font-bold text-code">
                                {step.n}
                            </span>
                            <h3 className="font-display text-xl font-semibold text-ink">{step.title}</h3>
                            <p className="mt-2 text-sm leading-relaxed text-ink-muted">{step.desc}</p>
                        </li>
                    ))}
                </ol>
            </Reveal>
        </ChapterSection>
    );
}
