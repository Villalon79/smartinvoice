import { useEffect, useState } from 'react'
import './App.css'

function obtenerCookie(nombre) {
  const cookies = document.cookie.split(';')

  for (const cookie of cookies) {
    const [clave, ...valor] = cookie.trim().split('=')

    if (clave === nombre) {
      return decodeURIComponent(valor.join('='))
    }
  }

  return null
}

function App() {
  const [csrfToken, setCsrfToken] = useState('')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [user, setUser] = useState(null)

  useEffect(() => {
    const obtenerTokenCSRF = async () => {
      try {
        const response = await fetch('/api/csrf/')
        const data = await response.json()

        if (!response.ok) {
          throw new Error('No se pudo obtener el token CSRF')
        }

        setCsrfToken(data.csrfToken)
        console.log('Token CSRF obtenido correctamente')
      } catch (error) {
        console.error('Error al obtener el token CSRF:', error)
      }
    }

    obtenerTokenCSRF()
  }, [])

  const handleLogin = async (event) => {
    event.preventDefault()

    setError('')
    setMessage('')

    try {
      const response = await fetch('/api/login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': obtenerCookie('csrftoken'),
        },
        body: JSON.stringify({
          username,
          password,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'No se pudo iniciar sesión')
      }

      setMessage(data.message)
      console.log('Sesión iniciada correctamente')

      // Consultar los datos del usuario autenticado
      const userResponse = await fetch('/api/me/')

      const userData = await userResponse.json()

      if (!userResponse.ok) {
      throw new Error('No se pudieron obtener los datos del usuario')
      }

      setUser(userData)
    } catch (error) {
      setError(error.message)
    }
  }

  const handleLogout = async () => {
  setError('')
  setMessage('')

  try {
    const response = await fetch('/api/logout/', {
      method: 'POST',
      headers: {
         'X-CSRFToken': obtenerCookie('csrftoken'),
      },
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || data.error || 'No se pudo cerrar la sesión')
    }

    setUser(null)
    setUsername('')
    setPassword('')
    setMessage(data.message)

    console.log('Sesión cerrada correctamente')

  } catch (error) {
    setError(error.message)
  }
}

  return (
    <main className="login-container">
      <section className="login-card">
        <h1>SmartInvoice</h1>

        <p className="login-subtitle">
          Gestión y emisión de facturas
        </p>
         
        {user && (
          <div>
            <p>Bienvenido, {user.username}</p>

               <button type="button" onClick={handleLogout}>
                 Cerrar sesión
               </button>
          </div>
        )}

        <h2>Iniciar sesión</h2>

        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label htmlFor="username">Usuario</label>
            <input
              type="text"
              id="username"
              name="username"
              placeholder="Introduce tu usuario"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Contraseña</label>
            <input
              type="password"
              id="password"
              name="password"
              placeholder="Introduce tu contraseña"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </div>

          <button type="submit" disabled={!csrfToken}>
            Entrar
          </button>

          {error && <p className="error-message">{error}</p>}
          {message && <p className="success-message">{message}</p>}
        </form>
      </section>
    </main>
  )
}

export default App