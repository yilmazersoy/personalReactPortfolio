import { EDUCATION, SKILLS, SOFTWARE } from "../../../content/about";
import { T } from "../../../content/tr";
import { Label } from "../../common/Label";
import { Tag } from "../../common/Tag";

export function AboutDetails() {
    return (
        <div className="mt-12 grid gap-10 sm:grid-cols-2">
            <div className="sm:col-span-2">
                <Label>{T.about.labels.education}</Label>
                <p className="mt-3 font-display text-lg font-semibold text-ink">{EDUCATION.school}</p>
                <p className="font-mono text-xs text-ink-muted">{EDUCATION.years}</p>
            </div>
            <div>
                <Label>{T.about.labels.skills}</Label>
                <ul className="mt-3 grid grid-cols-1 gap-y-2">
                    {SKILLS.map((skill) => (
                        <li key={skill} className="flex items-center font-mono text-[11px] leading-none text-ink-muted">
                            <span aria-hidden="true" className="mr-1.5 text-[8px] text-design">
                                ●
                            </span>
                            {skill}
                        </li>
                    ))}
                </ul>
            </div>
            <div>
                <Label>{T.about.labels.software}</Label>
                <ul className="mt-3 flex flex-wrap gap-2">
                    {SOFTWARE.map((tool) => (
                        <li key={tool}>
                            <Tag rounded="sm">{tool}</Tag>
                        </li>
                    ))}
                </ul>
            </div>
        </div>
    );
}
