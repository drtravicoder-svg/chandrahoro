export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const APP_NAME = 'Vempati - JoytishDrishti';
export const APP_VERSION = '0.1.0';

export const AYANAMSHA_OPTIONS = [
  { value: 'Lahiri', label: 'Lahiri (Chitrapaksha)' },
  { value: 'Raman', label: 'Raman' },
  { value: 'KP', label: 'Krishnamurti Paddhati (KP)' },
  { value: 'Fagan', label: 'Fagan/Bradley' },
  { value: 'Yukteshwar', label: 'Yukteshwar' },
];

export const HOUSE_SYSTEMS = [
  { value: 'Whole Sign', label: 'Whole Sign (Vedic)' },
  { value: 'Equal', label: 'Equal House' },
  { value: 'Placidus', label: 'Placidus' },
];

export const CHART_STYLES = [
  { value: 'North Indian', label: 'North Indian (Diamond)' },
  { value: 'South Indian', label: 'South Indian (Square)' },
];

export const DIVISIONAL_CHARTS = [
  { value: 'D1', label: 'D1 (Rāśi)', description: 'Birth Chart' },
  { value: 'D9', label: 'D9 (Navāṃśa)', description: 'Ninth Harmonic' },
  { value: 'D10', label: 'D10 (Daśāṃśa)', description: 'Career' },
  { value: 'D2', label: 'D2 (Horā)', description: 'Wealth' },
  { value: 'D3', label: 'D3 (Drekkāṇa)', description: 'Siblings' },
  { value: 'D4', label: 'D4 (Chaturthāṃśa)', description: 'Property' },
  { value: 'D7', label: 'D7 (Saptāṃśa)', description: 'Children' },
  { value: 'D12', label: 'D12 (Dvādaśāṃśa)', description: 'Parents' },
];