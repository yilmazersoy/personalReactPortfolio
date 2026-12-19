import { useRef } from "react";
import { useStoryProgress } from "../../hooks/useStoryProgress";
import { About } from "./about/About";
import { Contact } from "./contact/Contact";
import { Intro } from "./intro/Intro";
import { Process } from "./process/Process";
import { Projects } from "./projects/Projects";
import { Services } from "./services/Services";

/** The HTML side of the story. Section order must match story/chapters.ts. */
export function Story() {
    const container = useRef<HTMLElement>(null);
    useStoryProgress(container);
    return (
        <main ref={container} className="relative">
            <Intro />
            <About />
            <Services />
            <Process />
            <Projects />
            <Contact />
        </main>
    );
}
