import { T } from "../../../content/tr";
import type { Project } from "../../../types/content";
import { ExternalLink } from "../../common/ExternalLink";
import { Tag } from "../../common/Tag";

type ProjectRowProps = {
    project: Project;
};

export function ProjectRow({ project }: ProjectRowProps) {
    return (
        <ExternalLink
            href={project.href}
            className="group -mx-2 flex flex-col gap-3 rounded-lg px-2 py-6 transition-colors hover:bg-surface/50"
        >
            <div>
                <h3 className="font-display text-2xl font-semibold transition-colors group-hover:text-design">
                    {project.name}
                </h3>
                <p className="mt-1 text-sm text-ink-muted">{project.sub}</p>
            </div>
            <div className="flex items-center justify-between gap-3">
                <div className="flex flex-wrap gap-2">
                    {project.tags.map((tag) => (
                        <Tag key={tag}>{tag}</Tag>
                    ))}
                </div>
                <span className="font-mono text-sm text-code opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100">
                    {T.projects.cta}
                </span>
            </div>
        </ExternalLink>
    );
}
