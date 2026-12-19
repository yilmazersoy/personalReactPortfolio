import { Fragment } from "react";
import { T } from "../../../content/tr";

export function IntroDisciplines() {
    return (
        <p className="flex flex-wrap items-center justify-center gap-x-3 gap-y-2 font-mono text-[10px] uppercase tracking-[0.2em] text-ink-muted md:justify-between md:text-xs">
            {T.intro.disciplines.map((discipline, i) => (
                <Fragment key={discipline}>
                    {i > 0 && (
                        <span aria-hidden="true" className="text-design">
                            +
                        </span>
                    )}
                    <span>{discipline}</span>
                </Fragment>
            ))}
        </p>
    );
}
