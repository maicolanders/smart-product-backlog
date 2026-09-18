import { Navbar } from "@/components/landing/navbar";
import { Hero } from "@/components/landing/hero";
import { PipelineSection } from "@/components/landing/pipeline-section";
import { DashboardSection } from "@/components/landing/dashboard-section";
import { HitlSection } from "@/components/landing/hitl-section";
import { CtaSection } from "@/components/landing/cta-section";
import { Footer } from "@/components/landing/footer";

export default function Home() {
  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <PipelineSection />
        <DashboardSection />
        <HitlSection />
        <CtaSection />
      </main>
      <Footer />
    </>
  );
}
