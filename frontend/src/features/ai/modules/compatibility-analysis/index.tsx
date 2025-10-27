/**
 * Compatibility Analysis AI Module
 */

import React from 'react';
import { Heart } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import type { AiModuleMeta, AiModuleProps } from '@/lib/ai/types';

export const meta: AiModuleMeta = {
  id: 'compatibility-analysis',
  title: 'Relationship Compatibility',
  description: 'AI-powered compatibility analysis for relationships and partnerships.',
  category: 'Compatibility',
  requiresChart: true,
  requiresAuth: true,
  featureFlag: 'compatibility-analysis',
  icon: Heart,
  priority: 5,
};

export default function CompatibilityAnalysisModule({ chartData, onClose }: AiModuleProps) {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Compatibility Analysis</h2>
      <Card>
        <CardHeader>
          <CardTitle>Relationship Insights</CardTitle>
          <CardDescription>Coming soon - partner chart comparison</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-gray-700 dark:text-gray-300">
            This feature will allow you to compare your chart with a partner's chart for compatibility analysis.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
