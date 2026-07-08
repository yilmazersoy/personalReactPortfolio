import ProfilePhoto from "./AboutProfilePhoto";
import Label from "./AboutLabel";
import { skills, software, education } from "./AboutData";

export default function ProfileCard() {
    return (
        <div className="flex flex-col items-center text-center md:items-start md:text-left">
            <ProfilePhoto />
            <h3 className="mt-6 font-display text-2xl font-bold text-ink">
                Yılmaz Ersoy
            </h3>
            <p className="mt-1 font-mono text-xs uppercase tracking-widest text-design">
                Frontend Developer &amp; UI/UX Designer
            </p>

            <div className="mt-10 w-full">
                <Label>Eğitim</Label>
                <p className="mt-3 font-display text-lg font-semibold text-ink">
                    {education.school}
                </p>
                <p className="font-mono text-xs text-ink-muted">
                    {education.years}
                </p>
            </div>

            <div className="mt-10 w-full">
                <Label>Yetenekler</Label>
                <div className="mt-3 grid grid-cols-2 gap-x-4 gap-y-2">
                    {skills.map((s) => (
                        <span
                            key={s}
                            className="font-mono text-[11px] text-ink-muted leading-none flex items-center"
                        >
                            <span className="mr-1.5 text-design text-[8px]">
                                ●
                            </span>
                            {s}
                        </span>
                    ))}
                </div>
            </div>

            <div className="mt-10 w-full">
                <Label>Yazılımlar</Label>
                <div className="mt-3 flex flex-wrap gap-2">
                    {software.map((s) => (
                        <span
                            key={s}
                            className="rounded border border-white/15 px-2 py-1 font-mono text-[10px] text-ink-muted"
                        >
                            {s}
                        </span>
                    ))}
                </div>
            </div>
        </div>
    );
}
