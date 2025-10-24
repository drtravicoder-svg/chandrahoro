import React, { useState, useCallback, useEffect } from 'react';
import Head from 'next/head';
import { useRouter } from 'next/router';
import { AlertCircle } from 'lucide-react';
import BirthDetailsForm from '@/components/forms/BirthDetailsForm';
import { LoadingSpinner } from '@/components/ui/loading';
import { ErrorAlert } from '@/components/ui/error-alert';
import { BirthDetails, ChartPreferences, ChartData, apiClient, UserInfo } from '@/lib/api';
import { MainNav } from '@/components/MainNav';
import { Footer } from '@/components/Footer';
import { SaffronButton } from '@/components/SaffronButton';
import Image from 'next/image';

export default function Home() {
  const router = useRouter();
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [user, setUser] = useState<UserInfo | null>(null);
  const [isGuest, setIsGuest] = useState(false);

  // Initialize user info on mount
  useEffect(() => {
    const userInfo = apiClient.getUserInfo();
    if (userInfo) {
      setUser(userInfo);
      setIsGuest(userInfo.id === 'guest-demo-user');
    }
  }, []);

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

        {/* Guest Mode Banner */}
        {isGuest && (
          <div className="bg-amber-50 dark:bg-amber-900/20 border-b border-amber-200 dark:border-amber-800">
            <div className="container mx-auto px-4 py-4 flex items-center gap-3">
              <AlertCircle className="w-5 h-5 text-amber-600 dark:text-amber-400 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-sm text-amber-800 dark:text-amber-200">
                  <strong>Demo Mode:</strong> You're using guest mode. Charts will be stored locally only.{' '}
                  <a
                    href="/login"
                    className="underline font-semibold hover:no-underline cursor-pointer"
                    onClick={(e) => {
                      e.preventDefault();
                      router.push('/login');
                    }}
                  >
                    Sign in or create an account
                  </a>
                  {' '}to save charts permanently.
                </p>
              </div>
            </div>
          </div>
        )}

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

          {/* Two Column Layout: Image Left, Form Right */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 lg:gap-0 lg:items-start">
            {/* Left Column: Parrot Robot Image */}
            <div className="lg:col-span-1 relative w-full h-[532px] flex items-center justify-center bg-gradient-to-br from-saffron-50 to-orange-50 dark:from-saffron-900/20 dark:to-orange-900/20 rounded-2xl p-4 lg:sticky lg:top-8">
              <Image
                src="/images/parrot-robot.jpg"
                alt="ChandraHoro AI Astrology Assistant - Parrot Robot"
                width={500}
                height={500}
                className="w-full h-full object-contain rounded-xl shadow-lg hover:shadow-xl transition-shadow duration-300"
                priority
              />
              {/* Decorative border */}
              <div className="absolute inset-0 rounded-2xl border-2 border-saffron-200/50 dark:border-saffron-800/50 pointer-events-none"></div>
            </div>

            {/* Right Column: Birth Details Form */}
            <div className="lg:col-span-2 flex flex-col justify-center">
              {error && (
                <ErrorAlert
                  message={error}
                  type="error"
                  className="mb-6"
                />
              )}

              <div className="w-full">
                <BirthDetailsForm
                  onSubmit={handleChartGeneration}
                  isLoading={isGenerating}
                  error={error || undefined}
                />
              </div>
            </div>
          </div>
        </main>

        <Footer />
      </div>
    </>
  );
}
