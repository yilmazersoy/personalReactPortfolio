export default function Label({ children }: { children: React.ReactNode }) {
    return (
        <span className="inline-block rounded bg-design px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-widest text-bg">
            {children}
        </span>
    );
}
