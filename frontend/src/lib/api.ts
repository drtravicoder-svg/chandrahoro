import { API_URL } from './constants';
import { apiCache, chartCache } from './cache';

export interface BirthDetails {
  name?: string;
  date: string; // YYYY-MM-DD format
  time?: string; // HH:MM format
  time_unknown: boolean; // Required field
  latitude: number;
  longitude: number;
  timezone: string; // IANA timezone format
  location_name: string;
}

export interface ChartPreferences {
  ayanamsha: string;
  house_system: string;
  chart_style: string;
  divisional_charts: string[];
  enable_ai: boolean;
}

export interface ChartRequest {
  birth_details: BirthDetails;
  preferences?: ChartPreferences;
}

export interface PlanetPosition {
  name: string;
  tropical_longitude: number;
  sidereal_longitude: number;
  sign: string;
  degree_in_sign: number;
  nakshatra: string;
  pada: number;
  house: number;
  retrograde: boolean;
  speed: number;
}

export interface DivisionalChartPlanet {
  longitude: number;
  sign_number: number;
  degree_in_sign: number;
  nakshatra_number: number;
  pada: number;
}

export interface DivisionalChart {
  name: string;
  description: string;
  planets: Record<string, DivisionalChartPlanet>;
}

export interface DashaPeriod {
  planet: string;
  start_date: string;
  end_date: string;
  duration_years: number;
  mahadasha_planet?: string;
  antardasha_planet?: string;
}

export interface MahadashaData {
  mahadasha: string;
  start_date: string;
  end_date: string;
  duration_years: number;
  status: 'past' | 'current' | 'future';
  is_birth_dasha?: boolean;
  current_antardasha?: string;
  antardashas: DashaPeriod[];
}

export interface DashaNavigatorData {
  birth_nakshatra_lord: string;
  balance_at_birth_years: number;
  current_date: string;
  navigator_data: MahadashaData[];
  calculation_timestamp: string;
}

export interface ChartData {
  birth_info: BirthDetails;
  preferences: ChartPreferences;
  ascendant: number;
  ascendant_sign: string;
  planets: PlanetPosition[];
  houses: any[];
  calculation_timestamp: string;
  ayanamsha_value: number;
  divisional_charts?: Record<string, DivisionalChart>;
  dasha_navigator?: DashaNavigatorData;
  current_dasha?: any;
  dasha_timeline?: any;
}

export interface ChartResponse {
  success: boolean;
  data?: ChartData;
  error?: string;
  message: string;
}

export interface LocationResult {
  name: string;
  latitude: number;
  longitude: number;
  timezone: string;
  country: string;
  admin1: string;
  population: number;
}

export interface LocationSearchResponse {
  success: boolean;
  query: string;
  results: LocationResult[];
  count: number;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_URL) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: response.statusText }));
      throw new Error(error.message || 'API request failed');
    }

    return response.json();
  }

  async calculateChart(request: ChartRequest): Promise<ChartResponse> {
    // Generate cache key based on request parameters
    const cacheKey = chartCache.generateChartKey('calculate', {
      birth_details: request.birth_details,
      preferences: request.preferences || {}
    });

    // Try to get from cache first
    const cached = chartCache.get<ChartResponse>(cacheKey);
    if (cached) {
      return cached;
    }

    // Make API request
    const response = await this.request<ChartResponse>('/api/v1/chart/calculate', {
      method: 'POST',
      body: JSON.stringify(request),
    });

    // Cache successful responses
    if (response.success && response.data) {
      chartCache.set(cacheKey, response, 30 * 60 * 1000); // Cache for 30 minutes
    }

    return response;
  }

  async downloadChartPDF(request: ChartRequest): Promise<Blob> {
    const response = await fetch(`${this.baseUrl}/api/v1/chart/export/pdf`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`PDF download failed: ${response.statusText}`);
    }

    return response.blob();
  }

  async downloadChartImage(request: ChartRequest, format: 'png' | 'svg' = 'png'): Promise<Blob> {
    const endpoint = format === 'png' ? '/api/v1/chart/export/png' : '/api/v1/chart/export/svg';
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`${format.toUpperCase()} download failed: ${response.statusText}`);
    }

    return response.blob();
  }

  async searchLocations(query: string): Promise<LocationSearchResponse> {
    // Generate cache key for location search
    const cacheKey = apiCache.generateApiKey('locations/search', { query });

    // Try to get from cache first
    const cached = apiCache.get<LocationSearchResponse>(cacheKey);
    if (cached) {
      return cached;
    }

    // Make API request
    const response = await this.request<LocationSearchResponse>(`/api/v1/locations/search?q=${encodeURIComponent(query)}`);

    // Cache successful responses for 1 hour
    if (response.success) {
      apiCache.set(cacheKey, response, 60 * 60 * 1000);
    }

    return response;
  }

  async getSampleChart(): Promise<ChartResponse> {
    // Cache key for sample chart
    const cacheKey = 'sample-chart';

    // Try to get from cache first
    const cached = chartCache.get<ChartResponse>(cacheKey);
    if (cached) {
      return cached;
    }

    // Make API request
    const response = await this.request<ChartResponse>('/api/v1/chart/sample');

    // Cache successful responses for 24 hours (sample data doesn't change often)
    if (response.success && response.data) {
      chartCache.set(cacheKey, response, 24 * 60 * 60 * 1000);
    }

    return response;
  }

  async testConnection(): Promise<{ status: string; message: string }> {
    return this.request('/api/v1/chart/test');
  }

  async healthCheck(): Promise<{ status: string }> {
    return this.request('/health');
  }
}

export const apiClient = new ApiClient();

// React Query hooks
export const chartKeys = {
  all: ['charts'] as const,
  calculate: (request: ChartRequest) => [...chartKeys.all, 'calculate', request] as const,
};