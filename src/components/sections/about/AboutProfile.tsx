import { T } from "../../../content/tr";
import { AboutPhoto } from "./AboutPhoto";

export function AboutProfile() {
    return (
        <div className="flex flex-col items-center gap-6 text-center sm:flex-row sm:text-left">
            <AboutPhoto />
            <div>
                <h3 className="font-display text-2xl font-bold text-ink">{T.meta.name}</h3>
                <p lang="en" className="mt-1 font-mono text-xs uppercase tracking-widest text-design">{T.meta.role}</p>
            </div>
        </div>
    );
}
