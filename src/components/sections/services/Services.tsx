import { useState } from "react";
import { SERVICES } from "../../../content/services";
import { T } from "../../../content/tr";
import { Reveal } from "../../common/Reveal";
import { SectionHeading } from "../../common/SectionHeading";
import { ChapterSection } from "../ChapterSection";
import { ServiceItem } from "./ServiceItem";

export function Services() {
    const [openId, setOpenId] = useState<string | null>(SERVICES[0].n);
    return (
        <ChapterSection id="services" labelledBy="services-title">
            <Reveal>
                <SectionHeading id="services-title">{T.services.title}</SectionHeading>
                <div className="border-t border-white/10">
                    {SERVICES.map((service) => (
                        <ServiceItem
                            key={service.n}
                            service={service}
                            open={openId === service.n}
                            onToggle={() => setOpenId(openId === service.n ? null : service.n)}
                        />
                    ))}
                </div>
            </Reveal>
        </ChapterSection>
    );
}
