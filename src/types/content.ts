export type Experience = {
    date: string;
    title: string;
    desc: string;
};

export type Education = {
    school: string;
    years: string;
    details: string;
};

export type Service = {
    n: string;
    title: string;
    tag: string;
    desc: string;
};

export type ProcessStep = {
    n: string;
    title: string;
    desc: string;
};

export type Project = {
    name: string;
    sub: string;
    tags: string[];
    href: string;
};

export type SocialLink = {
    label: string;
    href: string;
};

export type ContactInfo = {
    whatsapp: string;
    email: string;
    socials: SocialLink[];
};
