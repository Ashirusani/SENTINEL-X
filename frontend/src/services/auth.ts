export interface AuthUser {
  id: number
  full_name: string
  email: string
  role: string
  is_active: boolean
}

export interface TokenResponse {
  access_token: string
  token_type: string
}

const API_BASE_URL = '/api/v1'

export async function login(
  email: string,
  password: string,
): Promise<TokenResponse> {
  const formData = new URLSearchParams()
  formData.set('username', email)
  formData.set('password', password)

  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: formData,
  })

  if (!response.ok) {
    if (response.status === 429) {
      throw new Error('Too many login attempts. Please wait before trying again.')
    }

    throw new Error('Login failed. Check your email and password.')
  }

  return response.json() as Promise<TokenResponse>
}

export async function getCurrentUser(
  token: string,
): Promise<AuthUser> {
  const response = await fetch(`${API_BASE_URL}/auth/me`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })

  if (!response.ok) {
    throw new Error('Unable to verify your session. Please sign in again.')
  }

  return response.json() as Promise<AuthUser>
}

export async function authenticatedFetch(
  path: string,
  token: string,
  options: RequestInit = {},
): Promise<Response> {
  const headers = new Headers(options.headers)
  headers.set('Authorization', `Bearer ${token}`)

  return fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  })
}
