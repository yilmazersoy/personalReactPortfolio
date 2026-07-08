import profileImg from "../../../assets/profile.jpg";

export default function ProfilePhoto() {
    return (
        <div className="relative h-48 w-48">
            <svg
                viewBox="0 0 200 200"
                className="absolute -inset-4 h-[calc(100%+2rem)] w-[calc(100%+2rem)] animate-[spin_18s_linear_infinite]"
            >
                <ellipse
                    cx="100"
                    cy="100"
                    rx="96"
                    ry="34"
                    fill="none"
                    stroke="url(#orbitGradient)"
                    strokeWidth="2"
                />
                <defs>
                    <linearGradient
                        id="orbitGradient"
                        x1="0"
                        y1="0"
                        x2="1"
                        y2="0"
                    >
                        <stop offset="0%" stopColor="#FF6B4A" stopOpacity="0" />
                        <stop
                            offset="50%"
                            stopColor="#FF6B4A"
                            stopOpacity="0.9"
                        />
                        <stop
                            offset="100%"
                            stopColor="#FFD166"
                            stopOpacity="0"
                        />
                    </linearGradient>
                </defs>
            </svg>
            <div
                aria-hidden
                className="absolute inset-0 rounded-full opacity-50"
                style={{
                    background:
                        "radial-gradient(circle, rgba(255,209,102,0.35) 0%, transparent 70%)",
                    filter: "blur(14px)",
                }}
            />
            <img
                src={profileImg}
                alt="Yılmaz Ersoy"
                className="relative h-full w-full rounded-full border border-white/10 object-cover"
            />
        </div>
    );
}
