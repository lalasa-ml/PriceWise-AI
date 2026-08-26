import Navbar from "@/components/landing/Navbar";
import Hero from "@/components/landing/Hero";
import Features from "@/components/landing/Features";
import HowItWorks from "@/components/landing/HowItWorks";
import DashboardPreview from "@/components/landing/DashboardPreview";
import WhyChoose from "@/components/landing/WhyChoose";
import Roadmap from "@/components/landing/Roadmap";
import FAQ from "@/components/landing/FAQ";
import CTA from "@/components/landing/CTA";
import Footer from "@/components/landing/Footer";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-white overflow-x-hidden">
      <Navbar />

      <Hero />

      <Features />

      <HowItWorks />

      <DashboardPreview />

      <WhyChoose />

      <Roadmap />

      <FAQ />

      <CTA />

      <Footer />
    </main>
  );
}