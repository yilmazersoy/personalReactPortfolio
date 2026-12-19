import type { Education, Experience } from "../types/content";

export const BIO: string[] = [
    "Merhaba, ben Yılmaz Ersoy. Kullanıcı odaklı, modern ve yüksek performanslı web arayüzleri inşa eden bir Frontend Developer'ım. Kariyerim boyunca Türk Hava Yolları, SunExpress ve Yıldız Holding gibi sektör devi kurumların projelerinde yer alarak milyonlarca kullanıcıya dokunan ölçeklenebilir mimariler geliştirdim.",
    "Tasarım estetiği ile teknik işlevselliği dengelemeye odaklanıyor; bir arayüzü önce Figma'da tasarlayıp ardından React ve TypeScript ile koda dönüştürerek tasarım ile geliştirme arasındaki kopukluğu ortadan kaldırıyorum. İş akışımda yapay zekâ araçlarını (AI-assisted development) profesyonelce kullanarak daha hızlı, hatasız ve geleceğe hazır dijital deneyimler üretiyorum.",
];

export const SKILLS: string[] = [
    "React",
    "Next.js",
    "TypeScript",
    "JavaScript (ES6+)",
    "Redux / Zustand",
    "React Query",
    "Tailwind CSS",
    "Ant Design / Bootstrap",
    "SCSS / CSS3",
    "HTML5",
    "Git / GitHub",
    "AI-Assisted Development",
];

export const SOFTWARE: string[] = ["VS Code", "Figma", "GitHub Copilot / Cursor", "Photoshop", "Postman", "Jira"];

export const EXPERIENCE: Experience[] = [
    {
        date: "Ağustos 2024 - Haziran 2026",
        title: "ID3 Yazılım A.Ş. — Frontend Developer",
        desc: "Türk Hava Yolları, SunExpress ve Yıldız Holding gibi büyük ölçekli kurumsal firmalar için ölçeklenebilir web arayüzleri geliştirdim. React ve TypeScript ekosisteminde Ant Design, Redux ve React Query kullanarak yüksek performanslı yönetim panelleri inşa ettim. SunExpress bünyesinde Mobilexpress ödeme sistemi entegrasyonunu başarıyla tamamladım ve Core Web Vitals optimizasyonlarıyla kullanıcı deneyimini artırdım.",
    },
    {
        date: "Haziran 2024 - Ağustos 2024",
        title: "VBT Yazılım A.Ş. — Software Engineer Intern",
        desc: "Yazılım geliştirme yaşam döngüsü (SDLC), veritabanı yönetimi ve kurumsal sistem mimarileri üzerine yoğun eğitimler aldım. Çevik (Agile) metodolojiler çerçevesinde ekip arkadaşlarımla birlikte küçük ölçekli projeler geliştirerek problem çözme ve takım çalışması yetkinliklerimi pekiştirdim.",
    },
];

export const EDUCATION: Education = {
    school: "Kütahya Dumlupınar Üniversitesi / Bilgisayar Mühendisliği",
    years: "2021 - 2025",
    details: "Algoritmalar, Veri Yapıları ve Yazılım Mühendisliği odaklı eğitim. GPA: 2.96/4.0",
};
