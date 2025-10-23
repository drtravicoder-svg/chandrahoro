import React, { useState, useCallback } from 'react';
import Head from 'next/head';
import { useRouter } from 'next/router';
import { Zap, BarChart3, Sparkles } from 'lucide-react';
import BirthDetailsForm from '@/components/forms/BirthDetailsForm';
import { LoadingSpinner } from '@/components/ui/loading';
import { ErrorAlert } from '@/components/ui/error-alert';
import { BirthDetails, ChartPreferences, ChartData, apiClient } from '@/lib/api';
import { MainNav } from '@/components/MainNav';
import { Footer } from '@/components/Footer';
import { FeatureCard } from '@/components/FeatureCard';
import { SaffronButton } from '@/components/SaffronButton';
import Link from 'next/link';

export default function Home() {
  const router = useRouter();
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleChartGeneration = useCallback(async (
    birthDetails: BirthDetails,
    preferences: ChartPreferences
  ) => {
    try {
      setIsGenerating(true);
      setError(null);

      // Format the time to include seconds if not present
      const formattedBirthDetails = {
        ...birthDetails,
        time: birthDetails.time && !birthDetails.time_unknown
          ? (birthDetails.time.includes(':') && birthDetails.time.split(':').length === 2
             ? `${birthDetails.time}:00`
             : birthDetails.time)
          : birthDetails.time
      };

      // Generate the chart
      const response = await apiClient.calculateChart({
        birth_details: formattedBirthDetails,
        preferences
      });

      if (response.success && response.data) {
        // Store chart data in localStorage for the result page
        localStorage.setItem('currentChart', JSON.stringify(response.data));
        localStorage.setItem('chartRequest', JSON.stringify({
          birth_details: formattedBirthDetails,
          preferences
        }));

        // Redirect to the chart result page
        router.push('/chart/result');
      } else {
        setError(response.error || 'Failed to generate chart');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate chart');
    } finally {
      setIsGenerating(false);
    }
  }, [router]);

  return (
    <>
      <Head>
        <title>Generate Your Chart - ChandraHoro Vedic Astrology</title>
        <meta name="description" content="Generate your personalized Vedic astrology birth chart with accurate calculations and AI-powered insights." />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="min-h-screen bg-gradient-to-b from-sand to-offwhite dark:from-ink-80 dark:to-charcoal">
        <MainNav />

        {/* Main Content */}
        <main className="container mx-auto px-4 py-8 md:py-10">
          {/* Page Header */}
          <div className="mb-8 text-center">
            <h1 className="font-poppins text-4xl md:text-5xl font-bold text-charcoal dark:text-white mb-4">
              Generate Your <span className="text-saffron-500 dark:text-saffron-400">Birth Chart</span>
            </h1>
            <p className="text-lg text-gray-600 dark:text-gray-300 max-w-2xl mx-auto">
              Enter your birth details to generate an accurate Vedic astrology chart with planetary positions, dashas, and AI-powered insights.
            </p>
          </div>

          {/* Two Column Layout: Features Left, Form Right */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 lg:gap-2">
            {/* Left Column: Feature Cards (Vertical Stack) */}
            <div className="lg:col-span-1 flex flex-col gap-2">
              <FeatureCard
                icon={
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                }
                title="Accurate Calculations"
                description="Swiss Ephemeris-powered calculations aligned with Astrogyan.com for precise planetary positions."
              />
              <FeatureCard
                icon={
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                }
                title="Divisional Charts"
                description="Explore D1, D9 (Navamsa), D10 (Dasamsa), and 60+ divisional charts for deeper analysis."
              />
              <FeatureCard
                icon={
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                }
                title="AI Interpretations"
                description="Get comprehensive chart interpretations powered by advanced AI with multi-provider LLM support."
              />
            </div>

            {/* Right Column: Birth Details Form */}
            <div className="lg:col-span-2">
              {error && (
                <ErrorAlert
                  message={error}
                  type="error"
                  className="mb-6"
                />
              )}

              <BirthDetailsForm
                onSubmit={handleChartGeneration}
                isLoading={isGenerating}
                error={error || undefined}
              />
            </div>
          </div>
        </main>

        <Footer />
      </div>
    </>
  );
}
