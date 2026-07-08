import Hero from "./components/Hero";
import About from "./components/about/About";
import Services from "./components/services/Services";
import Process from "./components/process/Process";
import Projects from "./components/project/Projects";
import Contact from "./components/Contact";
import PageReveal from "./components/PageReveal";

export default function App() {
    return (
        <PageReveal>
            <Hero />
            <About />
            <Services />
            <Process />
            <Projects />
            <Contact />
        </PageReveal>
    );
}
