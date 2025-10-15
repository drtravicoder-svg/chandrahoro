import React, { useState, useCallback } from 'react';
import Head from 'next/head';
import { useRouter } from 'next/router';
import { Star, Sun, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import BirthDetailsForm from '@/components/forms/BirthDetailsForm';
import { LoadingSpinner } from '@/components/ui/loading';
import { ErrorAlert } from '@/components/ui/error-alert';
import { BirthDetails, ChartPreferences, ChartData, apiClient } from '@/lib/api';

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
        <title>Vedic Horoscope Chart Pack - Professional Astrology Charts</title>
        <meta name="description" content="Generate professional Vedic astrology charts with Swiss Ephemeris calculations." />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
        {/* Header */}
        <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg">
                <Star className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Vedic Horoscope Chart Pack</h1>
                <p className="text-sm text-gray-600">Professional Astrology Software</p>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Feature Highlights */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <Card className="border-0 shadow-md bg-white/70 backdrop-blur-sm">
              <CardContent className="p-6">
                <div className="flex items-center space-x-3 mb-3">
                  <div className="p-2 bg-blue-100 rounded-lg">
                    <Star className="h-6 w-6 text-blue-600" />
                  </div>
                  <h3 className="font-semibold text-gray-900">Swiss Ephemeris</h3>
                </div>
                <p className="text-sm text-gray-600">
                  Precise astronomical calculations using the industry-standard Swiss Ephemeris library
                </p>
              </CardContent>
            </Card>

            <Card className="border-0 shadow-md bg-white/70 backdrop-blur-sm">
              <CardContent className="p-6">
                <div className="flex items-center space-x-3 mb-3">
                  <div className="p-2 bg-yellow-100 rounded-lg">
                    <Sun className="h-6 w-6 text-yellow-600" />
                  </div>
                  <h3 className="font-semibold text-gray-900">Multiple Formats</h3>
                </div>
                <p className="text-sm text-gray-600">
                  Export your charts in PDF, PNG, and SVG formats for printing and sharing
                </p>
              </CardContent>
            </Card>

            <Card className="border-0 shadow-md bg-white/70 backdrop-blur-sm">
              <CardContent className="p-6">
                <div className="flex items-center space-x-3 mb-3">
                  <div className="p-2 bg-purple-100 rounded-lg">
                    <Sparkles className="h-6 w-6 text-purple-600" />
                  </div>
                  <h3 className="font-semibold text-gray-900">Advanced Analysis</h3>
                </div>
                <p className="text-sm text-gray-600">
                  Comprehensive yogas, dashas, planetary strengths, and astrological insights
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Birth Details Form */}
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
            error={error}
          />
        </main>

        {/* Footer */}
        <footer className="bg-white/80 backdrop-blur-sm border-t border-gray-200 mt-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="text-center text-gray-600">
              <p className="text-sm">
                Powered by Swiss Ephemeris • Built with precision and care for Vedic astrology
              </p>
              <p className="text-xs mt-2">
                Backend API: <a href="http://localhost:8001" className="text-blue-600 hover:underline">http://localhost:8001</a>
              </p>
            </div>
          </div>
        </footer>
      </div>
    </>
  );
}
