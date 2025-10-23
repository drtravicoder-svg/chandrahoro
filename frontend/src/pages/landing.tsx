import React from 'react';
import Head from 'next/head';
import { MainNav } from '@/components/MainNav';
import { Hero } from '@/components/sections/Hero';
import { Features } from '@/components/sections/Features';
import { CTA } from '@/components/sections/CTA';
import { Footer } from '@/components/Footer';

export default function LandingPage() {
  return (
    <>
      <Head>
        <title>ChandraHoro - Vedic Astrology Chart Calculator</title>
        <meta
          name="description"
          content="Discover your cosmic destiny with ChandraHoro. Accurate Vedic astrology charts, AI-powered interpretations, and divisional chart analysis."
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta property="og:title" content="ChandraHoro - Vedic Astrology Chart Calculator" />
        <meta
          property="og:description"
          content="Discover your cosmic destiny with ChandraHoro. Accurate Vedic astrology charts, AI-powered interpretations, and divisional chart analysis."
        />
        <meta property="og:type" content="website" />
        <meta name="twitter:card" content="summary_large_image" />
        <meta name="twitter:title" content="ChandraHoro - Vedic Astrology Chart Calculator" />
        <meta
          name="twitter:description"
          content="Discover your cosmic destiny with ChandraHoro. Accurate Vedic astrology charts, AI-powered interpretations, and divisional chart analysis."
        />
      </Head>

      <div className="min-h-screen bg-white dark:bg-charcoal">
        <MainNav />
        <Hero />
        <Features />
        <CTA />
        <Footer />
      </div>
    </>
  );
}

