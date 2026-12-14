import { useState, type FormEvent } from 'react'
import { login } from '../services/auth'

interface LoginProps {
  onLogin: (token: string) => Promise<void>
}

function Login({ onLogin }: LoginProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const result = await login(email.trim(), password)
      await onLogin(result.access_token)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to sign in. Please try again.',
      )
    } finally {
      setLoading(false)
      setPassword('')
    }
  }

  return (
    <main className="auth-screen">
      <div className="auth-container">
        <header className="auth-brand">
          <div className="auth-brand-mark">S</div>
          <h1>SENTINEL-X</h1>
          <p>SECURITY OPERATIONS PLATFORM</p>
        </header>

        <section className="auth-panel">
          <h2>Secure sign in</h2>
          <p className="auth-description">
            Sign in with your authorized SENTINEL-X administrator account.
          </p>

          <form className="auth-form" onSubmit={handleSubmit}>
            <div className="auth-field">
              <label htmlFor="auth-email">Email address</label>
              <input
                id="auth-email"
                type="email"
                autoComplete="username"
                placeholder="Enter your email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
                disabled={loading}
              />
            </div>

            <div className="auth-field">
              <label htmlFor="auth-password">Password</label>
              <input
                id="auth-password"
                type="password"
                autoComplete="current-password"
                placeholder="Enter your password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                disabled={loading}
              />
            </div>

            {error && (
              <div className="auth-error" role="alert">
                {error}
              </div>
            )}

            <button
              className="auth-submit"
              type="submit"
              disabled={loading || !email.trim() || !password}
            >
              {loading ? 'AUTHENTICATING...' : 'SIGN IN SECURELY'}
            </button>
          </form>

          <div className="auth-security-label">
            <span aria-hidden="true">●</span>
            Protected authentication
          </div>
        </section>

        <footer className="auth-footer">
          Authorized personnel only.
          <br />
          All authentication activity is subject to security monitoring.
        </footer>
      </div>
    </main>
  )
}

export default Login
