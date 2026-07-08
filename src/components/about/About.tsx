import Reveal from "../Reveal";
import ExperienceTimeline from "./_partials/AboutExperience";
import ProfileCard from "./_partials/AboutProfileCard";
import AboutText from "./_partials/AboutText";

export default function About() {
    return (
        <Reveal>
            <section className="relative overflow-hidden px-6 pb-24 pt-6 md:px-12 md:pt-10">
                <div
                    aria-hidden
                    className="pointer-events-none absolute inset-0 -z-10"
                    style={{
                        background:
                            "radial-gradient(circle at 50% 0%, rgba(255,107,74,0.10) 0%, transparent 55%)",
                    }}
                />
                <h2
                    className="mb-10 text-center font-display font-extrabold uppercase leading-none text-ink"
                    style={{ fontSize: "clamp(2.5rem, 8vw, 5.5rem)" }}
                >
                    Pr
                    <span
                        className="italic text-design"
                        style={{
                            fontFamily: "Georgia, serif",
                            fontWeight: 500,
                        }}
                    >
                        o
                    </span>
                    fil
                </h2>
                <div className="mx-auto grid max-w-5xl grid-cols-1 gap-16 md:grid-cols-[280px_1fr]">
                    <ProfileCard />
                    <div>
                        <AboutText />
                        <ExperienceTimeline />
                    </div>
                </div>
            </section>
        </Reveal>
    );
}
