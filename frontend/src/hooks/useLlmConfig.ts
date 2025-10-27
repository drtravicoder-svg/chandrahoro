import { useState, useCallback } from 'react';
import { LlmConfigInput, LlmConfigSummary, TestConnectionResult, ApiResponse } from '@/types/llm';
import { API_URL } from '@/lib/constants';

interface UseLlmConfigState {
  config: LlmConfigSummary | null;
  loading: boolean;
  error: string | null;
  testResult: TestConnectionResult | null;
  testing: boolean;
  saving: boolean;
  rotating: boolean;
  deleting: boolean;
}

export function useLlmConfig() {
  const [state, setState] = useState<UseLlmConfigState>({
    config: null,
    loading: false,
    error: null,
    testResult: null,
    testing: false,
    saving: false,
    rotating: false,
    deleting: false
  });

  const getAuthHeaders = () => {
    const token = localStorage.getItem('access_token');
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    };
  };

  const loadConfig = useCallback(async () => {
    setState(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      const response = await fetch(`${API_URL}/api/llm/me`, {
        headers: getAuthHeaders()
      });
      
      if (!response.ok) {
        throw new Error(`Failed to load config: ${response.status}`);
      }
      
      const data: ApiResponse<{ config?: LlmConfigSummary }> = await response.json();
      
      setState(prev => ({
        ...prev,
        loading: false,
        config: data.data?.config || null
      }));
    } catch (err) {
      setState(prev => ({
        ...prev,
        loading: false,
        error: err instanceof Error ? err.message : 'Failed to load configuration'
      }));
    }
  }, []);

  const testConnection = useCallback(async (input: LlmConfigInput): Promise<TestConnectionResult> => {
    setState(prev => ({ ...prev, testing: true, testResult: null }));
    
    try {
      const response = await fetch(`${API_URL}/api/llm/test`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(input)
      });
      
      const result: TestConnectionResult = await response.json();
      
      setState(prev => ({
        ...prev,
        testing: false,
        testResult: result
      }));
      
      return result;
    } catch (err) {
      const errorResult: TestConnectionResult = {
        ok: false,
        error: err instanceof Error ? err.message : 'Connection test failed'
      };
      
      setState(prev => ({
        ...prev,
        testing: false,
        testResult: errorResult
      }));
      
      return errorResult;
    }
  }, []);

  const saveConfig = useCallback(async (input: LlmConfigInput): Promise<boolean> => {
    setState(prev => ({ ...prev, saving: true, error: null }));
    
    try {
      const response = await fetch(`${API_URL}/api/llm/save`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(input)
      });
      
      if (!response.ok) {
        throw new Error(`Failed to save config: ${response.status}`);
      }
      
      const data: ApiResponse = await response.json();
      
      if (!data.ok) {
        throw new Error(data.error || 'Failed to save configuration');
      }
      
      setState(prev => ({ ...prev, saving: false }));
      
      // Reload config after successful save
      await loadConfig();
      
      return true;
    } catch (err) {
      setState(prev => ({
        ...prev,
        saving: false,
        error: err instanceof Error ? err.message : 'Failed to save configuration'
      }));
      return false;
    }
  }, [loadConfig]);

  const rotateKey = useCallback(async (): Promise<boolean> => {
    setState(prev => ({ ...prev, rotating: true, error: null }));
    
    try {
      const response = await fetch(`${API_URL}/api/llm/rotate`, {
        method: 'POST',
        headers: getAuthHeaders()
      });
      
      if (!response.ok) {
        throw new Error(`Failed to rotate key: ${response.status}`);
      }
      
      const data: ApiResponse = await response.json();
      
      if (!data.ok) {
        throw new Error(data.error || 'Failed to rotate key');
      }
      
      setState(prev => ({ ...prev, rotating: false }));
      
      // Reload config after successful rotation
      await loadConfig();
      
      return true;
    } catch (err) {
      setState(prev => ({
        ...prev,
        rotating: false,
        error: err instanceof Error ? err.message : 'Failed to rotate key'
      }));
      return false;
    }
  }, [loadConfig]);

  const deleteConfig = useCallback(async (): Promise<boolean> => {
    setState(prev => ({ ...prev, deleting: true, error: null }));
    
    try {
      const response = await fetch(`${API_URL}/api/llm/me`, {
        method: 'DELETE',
        headers: getAuthHeaders()
      });
      
      if (!response.ok) {
        throw new Error(`Failed to delete config: ${response.status}`);
      }
      
      const data: ApiResponse = await response.json();
      
      if (!data.ok) {
        throw new Error(data.error || 'Failed to delete configuration');
      }
      
      setState(prev => ({
        ...prev,
        deleting: false,
        config: null,
        testResult: null
      }));
      
      return true;
    } catch (err) {
      setState(prev => ({
        ...prev,
        deleting: false,
        error: err instanceof Error ? err.message : 'Failed to delete configuration'
      }));
      return false;
    }
  }, []);

  const clearError = useCallback(() => {
    setState(prev => ({ ...prev, error: null }));
  }, []);

  const clearTestResult = useCallback(() => {
    setState(prev => ({ ...prev, testResult: null }));
  }, []);

  return {
    ...state,
    loadConfig,
    testConnection,
    saveConfig,
    rotateKey,
    deleteConfig,
    clearError,
    clearTestResult
  };
}
