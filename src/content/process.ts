import type { ProcessStep } from "../types/content";

export const PROCESS_STEPS: ProcessStep[] = [
    {
        n: "01",
        title: "Analiz & Mimari",
        desc: "İş gereksinimlerini analiz ediyor, projenin teknik mimarisini ve en uygun teknoloji stack'ini belirliyorum.",
    },
    {
        n: "02",
        title: "UI/UX & Prototipleme",
        desc: "Figma üzerinde kullanıcı odaklı arayüzler tasarlıyor, koda dönüşmeye hazır prototipler oluşturuyorum.",
    },
    {
        n: "03",
        title: "Geliştirme & Kodlama",
        desc: "React & TypeScript ile AI araçlarını kullanarak hızlı, ölçeklenebilir ve temiz kod prensiplerine uygun geliştirme yapıyorum.",
    },
    {
        n: "04",
        title: "Test & Deployment",
        desc: "CI/CD süreçleri ve kapsamlı testlerle projenin kalitesini doğruluyor, sorunsuz bir şekilde canlıya alıyorum.",
    },
];
