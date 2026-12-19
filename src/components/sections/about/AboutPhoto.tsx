import profileImg from "../../../assets/profile.jpg";
import { T } from "../../../content/tr";

export function AboutPhoto() {
    return (
        <div className="relative h-32 w-32 shrink-0">
            <svg
                aria-hidden="true"
                viewBox="0 0 200 200"
                className="absolute -inset-4 h-[calc(100%+2rem)] w-[calc(100%+2rem)] animate-orbit"
            >
                <defs>
                    <linearGradient id="orbit-gradient" x1="0" y1="0" x2="1" y2="0">
                        <stop offset="0%" style={{ stopColor: "var(--color-code)", stopOpacity: 0 }} />
                        <stop offset="50%" style={{ stopColor: "var(--color-code)", stopOpacity: 0.9 }} />
                        <stop offset="100%" style={{ stopColor: "var(--color-design)", stopOpacity: 0 }} />
                    </linearGradient>
                </defs>
                <ellipse cx="100" cy="100" rx="96" ry="34" fill="none" stroke="url(#orbit-gradient)" strokeWidth="2" />
            </svg>
            <img
                src={profileImg}
                alt={T.about.photoAlt}
                width={128}
                height={128}
                className="relative h-full w-full rounded-full border border-white/10 object-cover"
            />
        </div>
    );
}
