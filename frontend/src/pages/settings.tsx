import React, { useState } from 'react';
import Head from 'next/head';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Settings, Moon, Sun } from 'lucide-react';
import { MainNav } from '@/components/MainNav';
import { Footer } from '@/components/Footer';
import { SaffronButton } from '@/components/SaffronButton';

export default function SettingsPage() {
  const [theme, setTheme] = useState<'light' | 'dark'>('light');
  const [notifications, setNotifications] = useState(true);

  return (
    <>
      <Head>
        <title>Settings - ChandraHoro</title>
        <meta name="description" content="Manage your ChandraHoro preferences and settings" />
      </Head>

      <div className="min-h-screen bg-gradient-to-b from-sand to-offwhite dark:from-ink-80 dark:to-charcoal">
        <MainNav />

        <div className="container mx-auto px-4 py-12 md:py-16">
          <div className="mb-8">
            <div className="flex items-center gap-3 mb-2">
              <Settings className="w-8 h-8 text-saffron-500 dark:text-saffron-400" />
              <h1 className="font-poppins text-4xl font-bold text-charcoal dark:text-white">Settings</h1>
            </div>
            <p className="text-gray-600 dark:text-gray-400">Manage your application preferences</p>
          </div>

          <div className="space-y-6">
            {/* Theme Settings */}
            <Card>
              <CardHeader>
                <CardTitle>Appearance</CardTitle>
                <CardDescription>Customize how the application looks</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    {theme === 'light' ? (
                      <Sun className="w-5 h-5 text-yellow-500" />
                    ) : (
                      <Moon className="w-5 h-5 text-blue-400" />
                    )}
                    <div>
                      <p className="font-medium">Theme</p>
                      <p className="text-sm text-gray-600 dark:text-gray-400">
                        {theme === 'light' ? 'Light mode' : 'Dark mode'}
                      </p>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <SaffronButton
                      variant={theme === 'light' ? 'primary' : 'ghost'}
                      size="sm"
                      onClick={() => setTheme('light')}
                    >
                      Light
                    </SaffronButton>
                    <SaffronButton
                      variant={theme === 'dark' ? 'primary' : 'ghost'}
                      size="sm"
                      onClick={() => setTheme('dark')}
                    >
                      Dark
                    </SaffronButton>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Notification Settings */}
            <Card>
              <CardHeader>
                <CardTitle>Notifications</CardTitle>
                <CardDescription>Manage notification preferences</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium">Enable Notifications</p>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      Receive updates about your charts
                    </p>
                  </div>
                  <SaffronButton
                    variant={notifications ? 'primary' : 'ghost'}
                    size="sm"
                    onClick={() => setNotifications(!notifications)}
                  >
                    {notifications ? 'Enabled' : 'Disabled'}
                  </SaffronButton>
                </div>
              </CardContent>
            </Card>

            {/* About Section */}
            <Card>
              <CardHeader>
                <CardTitle>About</CardTitle>
                <CardDescription>Application information</CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Version</p>
                  <p className="font-medium">1.0.0</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Built with</p>
                  <p className="font-medium">Next.js, React, and FastAPI</p>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        <Footer />
      </div>
    </>
  );
}
