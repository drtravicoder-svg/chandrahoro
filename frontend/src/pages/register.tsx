import React, { useState } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { BrandMark } from '@/components/BrandMark';
import { Mascot } from '@/components/Mascot';
import { SaffronButton } from '@/components/SaffronButton';
import { Field } from '@/components/Field';
import { apiClient } from '@/lib/api';

export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setIsLoading(true);

    try {
      // Validate inputs
      if (!email || !username || !password || !confirmPassword) {
        setError('Please fill in all required fields');
        setIsLoading(false);
        return;
      }

      if (password !== confirmPassword) {
        setError('Passwords do not match');
        setIsLoading(false);
        return;
      }

      if (password.length < 8) {
        setError('Password must be at least 8 characters long');
        setIsLoading(false);
        return;
      }

      // Call register API
      await apiClient.register({
        email,
        username,
        password,
        full_name: fullName || undefined,
      });

      setSuccess('Registration successful! Redirecting...');
      
      // Redirect to home page after 1 second
      setTimeout(() => {
        router.push('/');
      }, 1000);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to register. Please try again.';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      <Head>
        <title>Sign Up - ChandraHoro</title>
        <meta name="description" content="Create a new ChandraHoro account" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="min-h-screen bg-gradient-to-br from-sand to-offwhite dark:from-ink-80 dark:to-charcoal flex items-center justify-center p-4">
        {/* Background mandala watermark */}
        <div className="absolute inset-0 opacity-5 pointer-events-none">
          <svg
            viewBox="0 0 200 200"
            className="w-full h-full"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <circle cx="100" cy="100" r="95" stroke="currentColor" strokeWidth="1" />
            <circle cx="100" cy="100" r="80" stroke="currentColor" strokeWidth="1" opacity="0.7" />
            <circle cx="100" cy="100" r="65" stroke="currentColor" strokeWidth="1" opacity="0.5" />
          </svg>
        </div>

        <div className="w-full max-w-6xl grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-12 items-center relative z-10">
          {/* Left side - Register form */}
          <div className="flex flex-col gap-8">
            {/* Logo */}
            <Link href="/">
              <BrandMark size="md" showText={true} />
            </Link>

            {/* Form container */}
            <div className="glass-light dark:glass-dark rounded-2xl p-8 md:p-10">
              <h1 className="font-poppins text-2xl md:text-3xl font-bold text-charcoal dark:text-white mb-2">
                Create Account
              </h1>
              <p className="text-gray-600 dark:text-gray-400 mb-8">
                Join ChandraHoro to save your charts and access advanced features
              </p>

              {/* Error message */}
              {error && (
                <div className="mb-6 p-4 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800">
                  <p className="text-sm text-red-700 dark:text-red-400">{error}</p>
                </div>
              )}

              {/* Success message */}
              {success && (
                <div className="mb-6 p-4 rounded-lg bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800">
                  <p className="text-sm text-green-700 dark:text-green-400">{success}</p>
                </div>
              )}

              {/* Register form */}
              <form onSubmit={handleSubmit} className="space-y-4">
                <Field
                  label="Email"
                  type="email"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />

                <Field
                  label="Username"
                  type="text"
                  placeholder="your_username"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                />

                <Field
                  label="Full Name (Optional)"
                  type="text"
                  placeholder="Your Full Name"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />

                <Field
                  label="Password"
                  type="password"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />

                <Field
                  label="Confirm Password"
                  type="password"
                  placeholder="••••••••"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                />

                {/* Sign up button */}
                <SaffronButton
                  variant="primary"
                  size="lg"
                  className="w-full mt-6"
                  isLoading={isLoading}
                  type="submit"
                >
                  Create Account
                </SaffronButton>
              </form>

              {/* Sign in link */}
              <p className="text-center text-sm text-gray-600 dark:text-gray-400 mt-8">
                Already have an account?{' '}
                <Link href="/login" className="text-saffron-600 dark:text-saffron-400 font-600 hover:underline">
                  Sign in
                </Link>
              </p>
            </div>
          </div>

          {/* Right side - Mascot (hidden on mobile) */}
          <div className="hidden lg:flex justify-center items-center relative">
            <Mascot size="xl" animate={true} showConfetti={false} />
          </div>
        </div>
      </div>
    </>
  );
}

