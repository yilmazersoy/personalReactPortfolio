import { T } from "../../../content/tr";
import { ASSETS } from "../../../lib/assets";
import { PillLink } from "../../common/PillLink";
import { SerifAccent } from "../../common/SerifAccent";
import { Sparkle } from "../../common/Sparkle";
import { ScrollHint } from "../../layout/ScrollHint";
import { ChapterSection } from "../ChapterSection";
import { IntroDisciplines } from "./IntroDisciplines";
import { DownloadIcon } from "./DownloadIcon";

export function Intro() {
    return (
        <ChapterSection id="intro" labelledBy="intro-title" variant="bare">
            <div className="flex min-h-[calc(100svh-12rem)] flex-col justify-between gap-16">
                <IntroDisciplines />

                <div className="relative mx-auto max-w-5xl text-center">
                    <Sparkle className="absolute -left-2 top-2 h-6 w-6 text-design/70 md:left-10 md:h-8 md:w-8" />
                    <Sparkle className="absolute -right-2 bottom-6 h-5 w-5 text-code/70 md:right-14 md:h-7 md:w-7" />
                    <h1 id="intro-title" className="font-display text-hero font-extrabold uppercase text-ink">
                        {T.intro.firstName}
                        <br />
                        <SerifAccent>{T.intro.lastNameAccent}</SerifAccent>
                        {T.intro.lastNameRest}
                    </h1>
                    <p lang="en" className="mx-auto mt-8 max-w-md font-mono text-xs uppercase tracking-[0.3em] text-code">
                        {T.intro.role}
                    </p>
                </div>

                <div className="flex flex-col items-center gap-10">
                    <PillLink href={ASSETS.cv} download>
                        {T.intro.cvDownload}
                        <DownloadIcon />
                    </PillLink>
                    <ScrollHint />
                </div>
            </div>
        </ChapterSection>
    );
}
