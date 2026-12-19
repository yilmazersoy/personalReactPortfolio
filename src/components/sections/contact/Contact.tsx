import { CONTACT } from "../../../content/contact";
import { T } from "../../../content/tr";
import { ExternalLink } from "../../common/ExternalLink";
import { PillLink } from "../../common/PillLink";
import { Reveal } from "../../common/Reveal";
import { ChapterSection } from "../ChapterSection";

export function Contact() {
    return (
        <ChapterSection id="contact" labelledBy="contact-title">
            <Reveal>
                <h2 id="contact-title" className="mb-8 font-display text-5xl font-extrabold leading-tight">
                    {T.contact.title}
                </h2>
                <p className="mx-auto mb-12 max-w-lg leading-relaxed text-ink-muted md:text-lg">{T.contact.body}</p>
                <div className="flex flex-col items-center justify-center gap-4 sm:flex-row">
                    <PillLink href={CONTACT.whatsapp} uppercase={false}>
                        {T.contact.whatsapp}
                    </PillLink>
                    <PillLink href={CONTACT.email} tone="design" uppercase={false}>
                        {T.contact.email}
                    </PillLink>
                </div>
                <ul className="mt-12 flex items-center justify-center gap-6 font-mono text-xs text-ink-muted">
                    {CONTACT.socials.map((social) => (
                        <li key={social.label}>
                            <ExternalLink href={social.href} className="inline-flex min-h-11 items-center transition-colors hover:text-ink">
                                {social.label}
                            </ExternalLink>
                        </li>
                    ))}
                </ul>
            </Reveal>
        </ChapterSection>
    );
}
