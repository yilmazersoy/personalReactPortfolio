import Label from "./AboutLabel";

export default function AboutText() {
    return (
        <div className="mt-2">
            <Label>Hakkımda</Label>
            <p className="mt-4 text-base leading-relaxed text-ink-muted md:text-md">
                Merhaba, ben Yılmaz Ersoy . Kullanıcı odaklı, modern ve yüksek
                performanslı web arayüzleri inşa eden bir Frontend Developer'ım.
                Kariyerim boyunca Türk Hava Yolları, SunExpress ve Yıldız
                Holding gibi sektör devi kurumların projelerinde yer alarak
                milyonlarca kullanıcıya dokunan ölçeklenebilir mimariler
                geliştirdim.
            </p>
            <p className="mt-4 text-base leading-relaxed text-ink-muted md:text-md">
                Tasarım estetiği ile teknik işlevselliği dengelemeye
                odaklanıyor; bir arayüzü önce Figma'da tasarlayıp ardından React
                ve TypeScript ile koda dönüştürerek tasarım ile geliştirme
                arasındaki kopukluğu ortadan kaldırıyorum. İş akışımda yapay
                zekâ araçlarını (AI-assisted development) profesyonelce
                kullanarak daha hızlı, hatasız ve geleceğe hazır dijital
                deneyimler üretiyorum.
            </p>
        </div>
    );
}
