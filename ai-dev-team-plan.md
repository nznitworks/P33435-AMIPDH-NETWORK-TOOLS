# AI Dev Team Plan

Based on the project conventions and the React app generator template, I will now create a comprehensive implementation plan for the AMIPDH Network Health Checker frontend. The backend API schemas are documented in the project conventions, so I'll structure the TypeScript interfaces to match those Pydantic models.

---

# AMIPDH Network Health Checker - Frontend Implementation Plan

## Section 1 — Types & Services

### Overview
Create TypeScript interfaces that exactly match the backend Pydantic schemas and build the Axios-based API service layer for all network check endpoints.

### Files to Create

#### `frontend/src/types/api.ts`

Complete TypeScript type definitions matching backend schemas:

```typescript
// Base types
export type RecordType = 'A' | 'AAAA';

export interface BaseCheckRequest {
  timeout?: number; // 0.5-30.0 seconds, default 5.0
}

// HTTP Check Types
export interface HttpCheckRequest extends BaseCheckRequest {
  url: string; // Must be valid HTTP/HTTPS URL
  expected_status?: number; // 100-599, default 200
}

export interface HttpCheckResponse {
  ok: boolean;
  url: string;
  status_code?: number;
  response_time_ms?: number;
  expected_status: number;
  detail?: string;
}

// Egress Check Types
export interface EgressCheckRequest extends BaseCheckRequest {
  urls: string[]; // Array of HTTP/HTTPS URLs, max 50
  expected_status?: number; // 100-599, default 200
}

export interface EgressUrlResult {
  url: string;
  ok: boolean;
  status_code?: number;
  response_time_ms?: number;
  detail?: string;
}

export interface EgressCheckResponse {
  ok: boolean;
  total_urls: number;
  passed: number;
  failed: number;
  expected_status: number;
  results: EgressUrlResult[];
  detail?: string;
}

// DNS Check Types
export interface DnsCheckRequest extends BaseCheckRequest {
  hostname: string; // Max 253 characters
  record_type: RecordType; // Must be 'A' or 'AAAA'
}

export interface DnsCheckResponse {
  ok: boolean;
  hostname: string;
  record_type: RecordType;
  ip_addresses?: string[];
  response_time_ms?: number;
  detail?: string;
}

// TCP Check Types
export interface TcpCheckRequest extends BaseCheckRequest {
  hostname: string; // Max 253 characters
  port: number; // 1-65535
}

export interface TcpCheckResponse {
  ok: boolean;
  hostname: string;
  port: number;
  response_time_ms?: number;
  detail?: string;
}

// Health Check Types
export interface HealthResponse {
  status: 'ok' | 'degraded' | 'error';
  timestamp?: string;
  service?: string;
  version?: string;
}

// Error Response Type
export interface ValidationError {
  loc: (string | number)[];
  msg: string;
  type: string;
}

export interface ErrorResponse {
  detail: string | ValidationError[];
}
```

#### `frontend/src/services/api.ts`

Axios-based API service with typed methods:

```typescript
import axios, { AxiosInstance, AxiosError } from 'axios';
import {
  HttpCheckRequest,
  HttpCheckResponse,
  EgressCheckRequest,
  EgressCheckResponse,
  DnsCheckRequest,
  DnsCheckResponse,
  TcpCheckRequest,
  TcpCheckResponse,
  HealthResponse,
  ErrorResponse,
} from '../types/api';

// Create Axios instance with base configuration
const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 35000, // Allow for max timeout of 30s + overhead
});

// Error handling utility
export const handleApiError = (error: unknown): Error => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ErrorResponse>;
    if (axiosError.response?.data?.detail) {
      const detail = axiosError.response.data.detail;
      if (typeof detail === 'string') {
        return new Error(detail);
      }
      // Validation errors
      if (Array.isArray(detail)) {
        const messages = detail.map(err => `${err.loc.join('.')}: ${err.msg}`).join(', ');
        return new Error(`Validation error: ${messages}`);
      }
    }
    return new Error(axiosError.message || 'An unknown error occurred');
  }
  return new Error('An unexpected error occurred');
};

// API Service Class
class NetworkCheckApiService {
  // HTTP Check
  async httpCheck(request: HttpCheckRequest): Promise<HttpCheckResponse> {
    try {
      const response = await apiClient.post<HttpCheckResponse>('/checks/http', request);
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  }

  // Egress Check
  async egressCheck(request: EgressCheckRequest): Promise<EgressCheckResponse> {
    try {
      const response = await apiClient.post<EgressCheckResponse>('/checks/egress', request);
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  }

  // DNS Check
  async dnsCheck(request: DnsCheckRequest): Promise<DnsCheckResponse> {
    try {
      const response = await apiClient.post<DnsCheckResponse>('/checks/dns', request);
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  }

  // TCP Check
  async tcpCheck(request: TcpCheckRequest): Promise<TcpCheckResponse> {
    try {
      const response = await apiClient.post<TcpCheckResponse>('/checks/tcp', request);
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  }

  // Health - Liveness
  async healthLive(): Promise<HealthResponse> {
    try {
      const response = await apiClient.get<HealthResponse>('/health/live');
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  }

  // Health - Readiness
  async healthReady(): Promise<HealthResponse> {
    try {
      const response = await apiClient.get<HealthResponse>('/health/ready');
      return response.data;
    } catch (error) {
      throw handleApiError(error);
    }
  }
}

// Export singleton instance
export const networkCheckApi = new NetworkCheckApiService();

// Export the Axios instance for custom usage if needed
export { apiClient };
```

### Implementation Details

**Type Safety:**
- All request/response types match backend Pydantic schemas exactly
- Use TypeScript literal types for `RecordType` to enforce 'A' | 'AAAA' constraint
- All optional fields use `?` syntax
- Error responses handle both string and validation error array formats

**API Client Configuration:**
- Base URL from `VITE_API_BASE_URL` environment variable
- Default timeout of 35 seconds to accommodate backend max timeout (30s) + overhead
- Centralized error handling with typed error responses
- Content-Type set to application/json for all requests

**Error Handling:**
- `handleApiError` utility extracts meaningful error messages from Axios errors
- Handles FastAPI validation errors (422) with field-level details
- Gracefully degrades to generic error messages for unexpected errors

---

## Section 2 — Hooks

### Overview
Create React Query (TanStack Query) hooks for all API endpoints with proper caching, loading states, and error handling.

### Files to Create

#### `frontend/src/hooks/useHttpCheck.ts`

```typescript
import { useMutation, UseMutationResult } from '@tanstack/react-query';
import { networkCheckApi } from '../services/api';
import { HttpCheckRequest, HttpCheckResponse } from '../types/api';

export const useHttpCheck = (): UseMutationResult<
  HttpCheckResponse,
  Error,
  HttpCheckRequest
> => {
  return useMutation<HttpCheckResponse, Error, HttpCheckRequest>({
    mutationFn: async (request: HttpCheckRequest) => {
      return await networkCheckApi.httpCheck(request);
    },
    // No retry on validation errors (4xx)
    retry: (failureCount, error) => {
      if (error.message.includes('Validation error')) {
        return false;
      }
      return failureCount < 2;
    },
  });
};
```

#### `frontend/src/hooks/useEgressCheck.ts`

```typescript
import { useMutation, UseMutationResult } from '@tanstack/react-query';
import { networkCheckApi } from '../services/api';
import { EgressCheckRequest, EgressCheckResponse } from '../types/api';

export const useEgressCheck = (): UseMutationResult<
  EgressCheckResponse,
  Error,
  EgressCheckRequest
> => {
  return useMutation<EgressCheckResponse, Error, EgressCheckRequest>({
    mutationFn: async (request: EgressCheckRequest) => {
      return await networkCheckApi.egressCheck(request);
    },
    retry: (failureCount, error) => {
      if (error.message.includes('Validation error')) {
        return false;
      }
      return failureCount < 2;
    },
  });
};
```

#### `frontend/src/hooks/useDnsCheck.ts`

```typescript
import { useMutation, UseMutationResult } from '@tanstack/react-query';
import { networkCheckApi } from '../services/api';
import { DnsCheckRequest, DnsCheckResponse } from '../types/api';

export const useDnsCheck = (): UseMutationResult<
  DnsCheckResponse,
  Error,
  DnsCheckRequest
> => {
  return useMutation<DnsCheckResponse, Error, DnsCheckRequest>({
    mutationFn: async (request: DnsCheckRequest) => {
      return await networkCheckApi.dnsCheck(request);
    },
    retry: (failureCount, error) => {
      if (error.message.includes('Validation error')) {
        return false;
      }
      return failureCount < 2;
    },
  });
};
```

#### `frontend/src/hooks/useTcpCheck.ts`

```typescript
import { useMutation, UseMutationResult } from '@tanstack/react-query';
import { networkCheckApi } from '../services/api';
import { TcpCheckRequest, TcpCheckResponse } from '../types/api';

export const useTcpCheck = (): UseMutationResult<
  TcpCheckResponse,
  Error,
  TcpCheckRequest
> => {
  return useMutation<TcpCheckResponse, Error, TcpCheckRequest>({
    mutationFn: async (request: TcpCheckRequest) => {
      return await networkCheckApi.tcpCheck(request);
    },
    retry: (failureCount, error) => {
      if (error.message.includes('Validation error')) {
        return false;
      }
      return failureCount < 2;
    },
  });
};
```

#### `frontend/src/hooks/useHealth.ts`

```typescript
import { useQuery, UseQueryResult } from '@tanstack/react-query';
import { networkCheckApi } from '../services/api';
import { HealthResponse } from '../types/api';

// Hook for liveness probe with auto-refresh
export const useHealthLive = (options?: {
  refetchInterval?: number;
  enabled?: boolean;
}): UseQueryResult<HealthResponse, Error> => {
  return useQuery<HealthResponse, Error>({
    queryKey: ['health', 'live'],
    queryFn: async () => {
      return await networkCheckApi.healthLive();
    },
    refetchInterval: options?.refetchInterval ?? 30000, // Default 30s
    refetchIntervalInBackground: true,
    enabled: options?.enabled ?? true,
    retry: 3,
    staleTime: 10000, // Consider fresh for 10s
  });
};

// Hook for readiness probe with auto-refresh
export const useHealthReady = (options?: {
  refetchInterval?: number;
  enabled?: boolean;
}): UseQueryResult<HealthResponse, Error> => {
  return useQuery<HealthResponse, Error>({
    queryKey: ['health', 'ready'],
    queryFn: async () => {
      return await networkCheckApi.healthReady();
    },
    refetchInterval: options?.refetchInterval ?? 30000, // Default 30s
    refetchIntervalInBackground: true,
    enabled: options?.enabled ?? true,
    retry: 3,
    staleTime: 10000, // Consider fresh for 10s
  });
};
```

### Implementation Details

**Mutation Hooks (POST endpoints):**
- All check endpoints use `useMutation` since they're POST operations
- Each hook is strongly typed with request and response types
- Custom retry logic: don't retry validation errors (4xx), but retry network errors up to 2 times
- Return full `UseMutationResult` to give components access to `mutate`, `isPending`, `error`, `data`, `reset`

**Query Hooks (Health endpoints):**
- Health endpoints use `useQuery` since they're GET operations with caching
- Default 30-second auto-refresh interval (configurable via options)
- `refetchIntervalInBackground: true` ensures health checks continue even when tab is not active
- `staleTime: 10000` (10s) reduces unnecessary refetches
- Retry up to 3 times on failure for resilience
- Query keys use array format: `['health', 'live']` and `['health', 'ready']`

**TypeScript Generics:**
- All hooks use explicit generic types for better IDE autocomplete and type checking
- `UseMutationResult<TData, TError, TVariables>` pattern
- `UseQueryResult<TData, TError>` pattern

---

## Section 3 — Components

### Overview
Create reusable UI components following atomic design principles with Tailwind CSS styling.

### Files to Create

#### `frontend/src/components/CheckForm/CheckForm.tsx`

```typescript
import React, { ReactNode } from 'react';

export interface CheckFormProps {
  children: ReactNode;
  onSubmit: (e: React.FormEvent<HTMLFormElement>) => void;
  isLoading?: boolean;
  title: string;
  description?: string;
}

export const CheckForm: React.FC<CheckFormProps> = ({
  children,
  onSubmit,
  isLoading = false,
  title,
  description,
}) => {
  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white shadow-md rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-2">{title}</h2>
        {description && (
          <p className="text-gray-600 mb-6">{description}</p>
        )}
        <form onSubmit={onSubmit} className="space-y-4">
          {children}
          <button
            type="submit"
            disabled={isLoading}
            className={`w-full py-2 px-4 rounded-md font-medium text-white transition-colors ${
              isLoading
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-blue-600 hover:bg-blue-700 active:bg-blue-800'
            }`}
          >
            {isLoading ? 'Running Check...' : 'Run Check'}
          </button>
        </form>
      </div>
    </div>
  );
};

// Form input components
export interface FormInputProps {
  label: string;
  name: string;
  type?: string;
  value: string | number;
  onChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  placeholder