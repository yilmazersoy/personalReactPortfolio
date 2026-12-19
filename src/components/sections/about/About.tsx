import { BIO } from "../../../content/about";
import { T } from "../../../content/tr";
import { Label } from "../../common/Label";
import { Reveal } from "../../common/Reveal";
import { SerifAccent } from "../../common/SerifAccent";
import { ChapterSection } from "../ChapterSection";
import { AboutDetails } from "./AboutDetails";
import { AboutExperience } from "./AboutExperience";
import { AboutProfile } from "./AboutProfile";

export function About() {
    return (
        <ChapterSection id="about" labelledBy="about-title">
            <Reveal>
                <h2 id="about-title" className="mb-10 font-display text-title font-extrabold uppercase text-ink">
                    {T.about.titleStart}
                    <SerifAccent>{T.about.titleAccent}</SerifAccent>
                    {T.about.titleEnd}
                </h2>
                <AboutProfile />
                <div className="mt-10">
                    <Label>{T.about.labels.about}</Label>
                    {BIO.map((paragraph) => (
                        <p key={paragraph.slice(0, 24)} className="mt-4 leading-relaxed text-ink-muted">
                            {paragraph}
                        </p>
                    ))}
                </div>
                <AboutExperience />
                <AboutDetails />
            </Reveal>
        </ChapterSection>
    );
}
