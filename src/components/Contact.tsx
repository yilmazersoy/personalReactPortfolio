import Reveal from "./Reveal";

export default function Contact() {
    return (
        <Reveal>
            <section className="border-t border-white/10 px-6 py-20 md:px-12">
                <div className="relative overflow-hidden rounded-[2.5rem] border border-white/10 bg-surface px-6 py-16 text-center md:px-16 md:py-24">
                    <h2 className="mb-10 mt-4 font-display text-5xl font-extrabold leading-tight md:text-5xl">
                        İletişim
                    </h2>

                    <p className="mx-auto mb-12 max-w-lg text-base leading-relaxed text-ink-muted md:text-lg">
                        Yeni bir proje, iş birliği veya sadece teknoloji üzerine
                        konuşmak için bana her zaman ulaşabilirsiniz. Vizyoner
                        fikirlerinizi koda dökmek için sabırsızlanıyorum.
                    </p>

                    <div className="flex flex-col items-center justify-center gap-4 sm:flex-row">
                        <a
                            href="https://wa.me/905072306742"
                            className="rounded-full border-2 border-code px-8 py-3 font-mono text-sm text-code transition-colors hover:bg-code hover:text-bg"
                        >
                            WhatsApp
                        </a>
                        <a
                            href="mailto:yyilmazeersoy@gmail.com"
                            className="rounded-full border-2 border-design px-8 py-3 font-mono text-sm text-design transition-colors hover:bg-design hover:text-bg"
                        >
                            E-posta Gönder
                        </a>
                    </div>

                    <div className="mt-12 flex items-center justify-center gap-6 font-mono text-xs text-ink-muted">
                        <a
                            href="https://github.com/yilmazersoy"
                            target="_blank"
                            rel="noreferrer"
                            className="transition-colors hover:text-ink"
                        >
                            GitHub
                        </a>
                        <span aria-hidden>·</span>
                        <a
                            href="https://www.linkedin.com/in/yilmazersoy/"
                            target="_blank"
                            rel="noreferrer"
                            className="transition-colors hover:text-ink"
                        >
                            LinkedIn
                        </a>
                    </div>
                </div>
            </section>
        </Reveal>
    );
}
