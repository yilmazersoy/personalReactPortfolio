type SparkleProps = {
    className?: string;
};

export function Sparkle({ className }: SparkleProps) {
    return (
        <svg aria-hidden="true" viewBox="0 0 24 24" className={className} fill="currentColor">
            <path d="M12 0c0 5.5 1 9 3 11.5S20.5 15 24 15c-5.5 0-9 1-11.5 3S9 24 9 24c0-5.5-1-9-3-11.5S1 9 1 9c5.5 0 9-1 11.5-3S12 0 12 0z" />
        </svg>
    );
}
