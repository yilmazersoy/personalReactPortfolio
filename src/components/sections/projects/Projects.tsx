import { PROJECTS } from "../../../content/projects";
import { T } from "../../../content/tr";
import { Reveal } from "../../common/Reveal";
import { SectionHeading } from "../../common/SectionHeading";
import { ChapterSection } from "../ChapterSection";
import { ProjectRow } from "./ProjectRow";

export function Projects() {
    return (
        <ChapterSection id="projects" labelledBy="projects-title">
            <Reveal>
                <SectionHeading id="projects-title">{T.projects.title}</SectionHeading>
                <ul className="divide-y divide-white/10 border-y border-white/10">
                    {PROJECTS.map((project) => (
                        <li key={project.name}>
                            <ProjectRow project={project} />
                        </li>
                    ))}
                </ul>
            </Reveal>
        </ChapterSection>
    );
}
