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
    // Guarda la sección del panel que está seleccionada.
  // Al iniciar sesión, comenzaremos mostrando la página de inicio.
  const [activeSection, setActiveSection] = useState('inicio')
    // Almacena la lista de empresas recibidas desde el backend.
  const [companies, setCompanies] = useState([])


  // Guarda los datos que se introducirán al crear o editar una empresa.
  const [newCompany, setNewCompany] = useState({
    name: '',
    tax_id: '',
    address: '',
    postal_code: '',
    city: '',
    province: '',
    country: '',
    email: '',
    phone: '',
    bank_account_holder: '',
    iban: '',
  })

  // Indica si estamos guardando una empresa.
  const [savingCompany, setSavingCompany] = useState(false)

  // Guarda el ID de la empresa que estamos editando.
  // Si es null, estamos creando una empresa nueva.
  const [editingCompanyId, setEditingCompanyId] = useState(null)


  // Indica si estamos esperando la respuesta de la API.
  const [loadingCompanies, setLoadingCompanies] = useState(false)

  // Almacena posibles errores al consultar las empresas.
  const [companiesError, setCompaniesError] = useState('')

    // Guarda los archivos seleccionados para cada empresa.
  const [companyFiles, setCompanyFiles] = useState({})

  // Identifica qué empresa está enviando sus imágenes.
  const [uploadingCompanyId, setUploadingCompanyId] = useState(null)

  // Guarda las facturas recibidas desde el backend.
const [invoices, setInvoices] = useState([])

// Indica si estamos consultando las facturas.
const [loadingInvoices, setLoadingInvoices] = useState(false)

// Guarda los posibles errores al consultar las facturas.
const [invoicesError, setInvoicesError] = useState('')

// Guarda la lista de clientes recibidos desde Django.
const [clients, setClients] = useState([])


  // Guarda los mensajes de error de la sección Clientes.
const [clientsError, setClientsError] = useState('')



  // Guarda los datos que se introducirán al crear o editar un cliente.
const [newClient, setNewClient] = useState({
    name: '',
    tax_id: '',
    address: '',
    postal_code: '',
    city: '',
    province: '',
    country: '',
    email: '',
    phone: '',
  })

  // Indica si estamos guardando un cliente.
const [savingClient, setSavingClient] = useState(false)

  // Guarda el ID del cliente que estamos editando.
  // Si es null, estamos creando uno nuevo.
const [editingClientId, setEditingClientId] = useState(null)


// Guarda los datos que el usuario introducirá al crear una factura.
const [newInvoice, setNewInvoice] = useState({
  company: '',
  client: '',
  number: '',
  issue_date: '',
  due_date: '',
  status: 'draft',
  notes: '',
  payment_method: 'cash',
  tax_rate: '21.00',
  lines: [
    {
      description: '',
      quantity: '1',
      unit_price: '',
    },
  ],
})

// Indica si estamos guardando una factura.
const [savingInvoice, setSavingInvoice] = useState(false)

// Guarda el identificador de la factura que estamos editando.
// Si es null, estamos creando una factura nueva.
const [editingInvoiceId, setEditingInvoiceId] = useState(null)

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


  // Consulta las empresas del usuario autenticado en el backend.
  const obtenerEmpresas = async () => {

    // Activamos el indicador de carga y limpiamos errores anteriores.
    setLoadingCompanies(true)
    setCompaniesError('')

    try {
      // Solicitamos las empresas utilizando la sesión Django activa.
      const response = await fetch('/api/companies/')

      // Convertimos la respuesta del backend a formato JSON.
      const data = await response.json()

      // Comprobamos si la petición ha devuelto algún error.
      if (!response.ok) {
        throw new Error(
          data.detail || 'No se pudieron obtener las empresas.'
        )
      }

      // Guardamos las empresas recibidas en el estado de React.
      setCompanies(data)

    } catch (error) {
      // Guardamos el error para mostrarlo posteriormente en pantalla.
      setCompaniesError(error.message)

    } finally {
      // Desactivamos el indicador de carga tanto si hay éxito como error.
      setLoadingCompanies(false)
    }
  }

// Consulta los clientes del usuario autenticado en Django.
const obtenerClientes = async () => {
  try {
    // Solicitamos los clientes a la API REST.
    const response = await fetch('/api/clients/')

    // Convertimos la respuesta a JSON.
    const data = await response.json()

    // Comprobamos si la petición ha terminado correctamente.
    if (!response.ok) {
      throw new Error(
        data.detail || 'No se pudieron obtener los clientes.'
      )
    }

    // Guardamos los clientes en el estado de React.
    setClients(data)
  } catch (error) {
    // Mostramos el error en la sección de facturas.
    setInvoicesError(error.message)
  }
}

// Añade una nueva línea de concepto a la factura.
const agregarLinea = () => {
  setNewInvoice((previousInvoice) => ({
    ...previousInvoice,
    lines: [
      ...previousInvoice.lines,
      {
        description: '',
        quantity: '1',
        unit_price: '',
      },
    ],
  }))
}

// Elimina una línea de concepto según su posición.
const eliminarLinea = (index) => {
  setNewInvoice((previousInvoice) => ({
    ...previousInvoice,
    lines: previousInvoice.lines.filter(
      (_, lineIndex) => lineIndex !== index
    ),
  }))
}

// Actualiza un campo concreto de una línea de factura.
const actualizarLinea = (index, field, value) => {
  setNewInvoice((previousInvoice) => ({
    ...previousInvoice,
    lines: previousInvoice.lines.map((line, lineIndex) =>
      lineIndex === index
        ? {
            ...line,
            [field]: value,
          }
        : line
    ),
  }))
}

// Actualiza cualquier campo general de la nueva factura.
const actualizarFactura = (field, value) => {
  setNewInvoice((previousInvoice) => ({
    ...previousInvoice,
    [field]: value,
  }))
}


  // Actualiza un campo concreto del formulario de clientes.
  const actualizarCliente = (field, value) => {
    setNewClient((previousClient) => ({
      ...previousClient,
      [field]: value,
    }))
  }


  // Actualiza un campo concreto del formulario de empresas.
  const actualizarEmpresa = (field, value) => {
    setNewCompany((previousCompany) => ({
      ...previousCompany,
      [field]: value,
    }))
  }


  // Crea una empresa nueva o actualiza una existente.
  const guardarEmpresa = async (event) => {
    // Evitamos que el formulario recargue la página.
    event.preventDefault()

    // Indicamos que estamos guardando.
    setSavingCompany(true)

    // Limpiamos los errores anteriores.
    setCompaniesError('')

    try {
      // Comprobamos si estamos creando o editando.
      const isEditing = editingCompanyId !== null

      // Elegimos el método HTTP correspondiente.
      const method = isEditing ? 'PATCH' : 'POST'

      // Construimos la dirección de la API.
      const url = isEditing
        ? `/api/companies/${editingCompanyId}/`
        : '/api/companies/'

      // Enviamos los datos de la empresa a Django.
      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': obtenerCookie('csrftoken'),
        },
        body: JSON.stringify(newCompany),
      })

      // Leemos la respuesta del servidor.
      const data = await response.json()

      // Comprobamos si Django ha aceptado la operación.
      if (!response.ok) {
        throw new Error(JSON.stringify(data))
      }

      // Actualizamos el listado de empresas.
      await obtenerEmpresas()

      // Salimos del modo edición.
      setEditingCompanyId(null)

      // Limpiamos el formulario.
      setNewCompany({
        name: '',
        tax_id: '',
        address: '',
        postal_code: '',
        city: '',
        province: '',
        country: '',
        email: '',
        phone: '',
        bank_account_holder: '',
        iban: '',
      })

    } catch (error) {
      // Mostramos los errores recibidos del backend.
      setCompaniesError(error.message)
    } finally {
      // Finalizamos el proceso de guardado.
      setSavingCompany(false)
    }
  }


  // Carga los datos de una empresa existente en el formulario.
  const editarEmpresa = (company) => {
    // Guardamos el identificador de la empresa que vamos a editar.
    setEditingCompanyId(company.id)

    // Copiamos sus datos al formulario.
    setNewCompany({
      name: company.name || '',
      tax_id: company.tax_id || '',
      address: company.address || '',
      postal_code: company.postal_code || '',
      city: company.city || '',
      province: company.province || '',
      country: company.country || '',
      email: company.email || '',
      phone: company.phone || '',
      bank_account_holder: company.bank_account_holder || '',
      iban: company.iban || '',
    })

    // Subimos hasta el formulario para facilitar su edición.
    window.scrollTo({
      top: 0,
      behavior: 'smooth',
    })
  }


  // Cancela la edición y restablece el formulario de empresas.
  const cancelarEdicionEmpresa = () => {
    // Salimos del modo edición.
    setEditingCompanyId(null)

    // Limpiamos todos los campos del formulario.
    setNewCompany({
      name: '',
      tax_id: '',
      address: '',
      postal_code: '',
      city: '',
      province: '',
      country: '',
      email: '',
      phone: '',
      bank_account_holder: '',
      iban: '',
    })
  }


  // Elimina una empresa mediante la API REST de Django.
  const eliminarEmpresa = async (companyId) => {
    // Pedimos confirmación antes de eliminar definitivamente.
    const confirmar = window.confirm(
      '¿Estás seguro de que quieres eliminar esta empresa?'
    )

    // Si el usuario cancela, detenemos la operación.
    if (!confirmar) {
      return
    }

    // Limpiamos los errores anteriores.
    setCompaniesError('')

    try {
      // Enviamos la petición DELETE a Django.
      const response = await fetch(`/api/companies/${companyId}/`, {
        method: 'DELETE',
        headers: {
          'X-CSRFToken': obtenerCookie('csrftoken'),
        },
      })

      // Si Django rechaza la eliminación, mostramos el motivo.
      if (!response.ok) {
        const data = await response.json()

        throw new Error(
          data.error || 'No se pudo eliminar la empresa.'
        )
      }

      // Actualizamos el listado después de eliminarla.
      await obtenerEmpresas()

      // Si estábamos editando esa empresa, limpiamos el formulario.
      if (editingCompanyId === companyId) {
        cancelarEdicionEmpresa()
      }

    } catch (error) {
      // Guardamos el error para mostrarlo en Empresas.
      setCompaniesError(error.message)
    }
  }


  // Crea un cliente nuevo o actualiza uno existente.
  const guardarCliente = async (event) => {
    // Evitamos que el formulario recargue la página.
    event.preventDefault()

    // Indicamos que estamos guardando.
    setSavingClient(true)

    try {
      // Comprobamos si estamos creando o editando.
      const isEditing = editingClientId !== null

      // Elegimos el método HTTP correspondiente.
      const method = isEditing ? 'PATCH' : 'POST'

      // Construimos la dirección de la API.
      const url = isEditing
        ? `/api/clients/${editingClientId}/`
        : '/api/clients/'

      // Enviamos los datos del cliente a Django.
      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': obtenerCookie('csrftoken'),
        },
        body: JSON.stringify(newClient),
      })

      // Leemos la respuesta del servidor.
      const data = await response.json()

      // Comprobamos si Django ha aceptado la operación.
      if (!response.ok) {
        throw new Error(JSON.stringify(data))
      }

      // Actualizamos el listado de clientes.
      await obtenerClientes()

      // Salimos del modo edición.
      setEditingClientId(null)

      // Limpiamos los campos del formulario.
      setNewClient({
        name: '',
        tax_id: '',
        address: '',
        postal_code: '',
        city: '',
        province: '',
        country: '',
        email: '',
        phone: '',
      })

    } catch (error) {
      // Mostramos los errores que devuelve el servidor.
      setInvoicesError(error.message)
    } finally {
      // Finalizamos el proceso de guardado.
      setSavingClient(false)
    }
  }


  // Carga los datos de un cliente existente en el formulario.
  const editarCliente = (client) => {
    // Guardamos el identificador del cliente que vamos a editar.
    setEditingClientId(client.id)

    // Copiamos todos sus datos al formulario.
    setNewClient({
      name: client.name || '',
      tax_id: client.tax_id || '',
      address: client.address || '',
      postal_code: client.postal_code || '',
      city: client.city || '',
      province: client.province || '',
      country: client.country || '',
      email: client.email || '',
      phone: client.phone || '',
    })

    // Subimos hasta el formulario para facilitar su edición.
    window.scrollTo({
      top: 0,
      behavior: 'smooth',
    })
  }


  // Cancela la edición y restablece el formulario de clientes.
  const cancelarEdicionCliente = () => {
    // Salimos del modo edición.
    setEditingClientId(null)

    // Limpiamos todos los campos del formulario.
    setNewClient({
      name: '',
      tax_id: '',
      address: '',
      postal_code: '',
      city: '',
      province: '',
      country: '',
      email: '',
      phone: '',
    })
  }


  // Elimina un cliente mediante la API REST de Django.
  const eliminarCliente = async (clientId) => {
    // Pedimos confirmación antes de eliminar definitivamente.
    const confirmar = window.confirm(
      '¿Estás seguro de que quieres eliminar este cliente?'
    )

    // Si el usuario cancela, detenemos la operación.
    if (!confirmar) {
      return
    }

    // Limpiamos los errores anteriores.
    setClientsError('')

    try {
      // Enviamos la petición DELETE a Django.
      const response = await fetch(`/api/clients/${clientId}/`, {
        method: 'DELETE',
        headers: {
          'X-CSRFToken': obtenerCookie('csrftoken'),
        },
      })

      
  // Si Django rechaza la eliminación, mostramos el motivo.
  if (!response.ok) {
    // Leemos el mensaje de error enviado por Django.
    const data = await response.json()

    // Lanzamos el mensaje para mostrarlo al usuario.
    throw new Error(
      data.error || 'No se pudo eliminar el cliente.'
    )
  }


      // Actualizamos el listado después de eliminarlo.
      await obtenerClientes()

      // Si estábamos editando ese cliente, limpiamos el formulario.
      if (editingClientId === clientId) {
        cancelarEdicionCliente()
      }

    } catch (error) {
      // Guardamos el error para mostrarlo en Clientes.
       setClientsError(error.message)
    }
  }


// Carga los datos de una factura existente en el formulario.
const editarFactura = (invoice) => {
  // Guardamos el identificador de la factura que vamos a modificar.
  setEditingInvoiceId(invoice.id)

  // Copiamos los datos generales de la factura.
  setNewInvoice({
    company: String(invoice.company),
    client: String(invoice.client),
    number: invoice.number,
    issue_date: invoice.issue_date,
    due_date: invoice.due_date || '',
    status: invoice.status,
    notes: invoice.notes || '',
    payment_method: invoice.payment_method,
    tax_rate: String(invoice.tax_rate),

    // Recuperamos los conceptos conservando sus identificadores.
  lines: invoice.lines.map((line) => ({
  // Django necesita este ID para reconocer que la línea ya existe.
  id: line.id,
  description: line.description,
  quantity: line.quantity ?? '1',
  unit_price: String(line.unit_price),
})),
  })

  // Subimos hasta el formulario para facilitar su edición.
  window.scrollTo({
    top: 0,
    behavior: 'smooth',
  })
}

// Cancela la edición y restablece el formulario de factura.
const cancelarEdicion = () => {
  // Salimos del modo edición.
  setEditingInvoiceId(null)

  // Restablecemos todos los campos del formulario.
  setNewInvoice({
    company: '',
    client: '',
    number: '',
    issue_date: '',
    due_date: '',
    status: 'draft',
    notes: '',
    payment_method: 'cash',
    tax_rate: '21.00',
    lines: [
      {
        description: '',
        quantity: '1',
        unit_price: '',
      },
    ],
  })
}

// Crea una factura nueva o actualiza una factura existente.
const crearFactura = async (event) => {
  // Evitamos que el formulario recargue la página.
  event.preventDefault()

  // Activamos el indicador de guardado.
  setSavingInvoice(true)

  // Limpiamos los errores anteriores.
  setInvoicesError('')

  try {
    // Preparamos los datos que recibirá Django.
    const facturaData = {
      ...newInvoice,
      due_date: newInvoice.due_date || null,
    }

    // Comprobamos si estamos creando o editando.
    const isEditing = editingInvoiceId !== null

    // Elegimos el método HTTP según la operación.
    const method = isEditing ? 'PATCH' : 'POST'

    // Construimos la URL correspondiente.
    const url = isEditing
      ? `/api/invoices/${editingInvoiceId}/`
      : '/api/invoices/'

    // Enviamos los datos a Django.
    const response = await fetch(url, {
      method,
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': obtenerCookie('csrftoken'),
      },
      body: JSON.stringify(facturaData),
    })

    // Leemos la respuesta del servidor.
    const data = await response.json()

    // Comprobamos si Django ha aceptado la operación.
    if (!response.ok) {
      throw new Error(
        JSON.stringify(data) || 'No se pudo guardar la factura.'
      )
    }

    // Actualizamos el listado de facturas.
    await obtenerFacturas()

    // Salimos del modo edición.
    setEditingInvoiceId(null)

    // Limpiamos el formulario.
    setNewInvoice({
      company: '',
      client: '',
      number: '',
      issue_date: '',
      due_date: '',
      status: 'draft',
      notes: '',
      payment_method: 'cash',
      tax_rate: '21.00',
      lines: [
        {
          description: '',
          quantity: '1',
          unit_price: '',
        },
      ],
    })

  } catch (error) {
    // Mostramos los errores recibidos del backend.
    setInvoicesError(error.message)

  } finally {
    // Desactivamos el indicador de guardado.
    setSavingInvoice(false)
  }
}

// Elimina una factura mediante la API REST de Django.
const eliminarFactura = async (invoiceId) => {
  // Pedimos confirmación antes de eliminar definitivamente.
  const confirmar = window.confirm(
    '¿Estás seguro de que quieres eliminar esta factura?'
  )

  // Si el usuario cancela, detenemos la operación.
  if (!confirmar) {
    return
  }

  try {
    // Enviamos la petición DELETE a Django.
    const response = await fetch(`/api/invoices/${invoiceId}/`, {
      method: 'DELETE',
      headers: {
        'X-CSRFToken': obtenerCookie('csrftoken'),
      },
    })

    // Comprobamos si Django ha eliminado la factura.
    if (!response.ok) {
      throw new Error('No se pudo eliminar la factura.')
    }

    // Actualizamos el listado después de eliminarla.
    await obtenerFacturas()

  } catch (error) {
    // Mostramos cualquier error producido durante la eliminación.
    setInvoicesError(error.message)
  }
}

  // Consulta las facturas del usuario autenticado en el backend.
  const obtenerFacturas = async () => {
  // Activamos el indicador de carga y limpiamos errores anteriores.
     setLoadingInvoices(true)
     setInvoicesError('')

     try {
       // Solicitamos las facturas utilizando la sesión Django activa.
       const response = await fetch('/api/invoices/')

       // Convertimos la respuesta del backend a formato JSON.
       const data = await response.json()

       // Comprobamos si la petición ha devuelto algún error.
       if (!response.ok) {
         throw new Error(
           data.detail || 'No se pudieron obtener las facturas.'
        )
      }

       // Guardamos las facturas recibidas en el estado de React.
       setInvoices(data)

     } catch (error) {
       // Guardamos el error para mostrarlo posteriormente en pantalla.
      setInvoicesError(error.message)

     } finally {
       // Desactivamos el indicador de carga tanto si hay éxito como error.
       setLoadingInvoices(false)
   }
  }

    // Busca la última factura de una empresa concreta.
  const obtenerUltimaFactura = (companyId) => {

    // Filtramos las facturas para quedarnos solo con las de esa empresa.
    const facturasEmpresa = invoices.filter(
      (invoice) => invoice.company === companyId
    )

    // Ordenamos las facturas por fecha de emisión, de más reciente a más antigua.
    facturasEmpresa.sort((a, b) => {
      return new Date(b.issue_date) - new Date(a.issue_date)
    })

    // Devolvemos la primera factura o null si la empresa no tiene ninguna.
    return facturasEmpresa[0] || null
  }

    // Guarda el archivo seleccionado para una empresa y un campo concreto.
  const handleCompanyFileChange = (companyId, field, file) => {

    // Actualizamos únicamente el archivo seleccionado.
    setCompanyFiles((previousFiles) => ({
      ...previousFiles,
      [companyId]: {
        ...previousFiles[companyId],
        [field]: file,
      },
    }))
  }

  // Envía el logotipo y el sello de una empresa al backend.
  const subirImagenesEmpresa = async (companyId) => {

    // Recuperamos los archivos seleccionados para esta empresa.
    const files = companyFiles[companyId]

    // Creamos el formulario que transportará los archivos.
    const formData = new FormData()

    // Añadimos el logotipo solamente si se ha seleccionado.
    if (files?.logo) {
      formData.append('logo', files.logo)
    }

    // Añadimos el sello solamente si se ha seleccionado.
    if (files?.stamp) {
      formData.append('stamp', files.stamp)
    }

    // Evitamos enviar una petición sin archivos.
    if (!files?.logo && !files?.stamp) {
      setCompaniesError('Selecciona al menos una imagen.')
      return
    }

    // Indicamos qué empresa está realizando la subida.
    setUploadingCompanyId(companyId)
    setCompaniesError('')

    try {
      // Actualizamos únicamente los campos de imagen de la empresa.
      const response = await fetch(`/api/companies/${companyId}/`, {
        method: 'PATCH',
        headers: {
          'X-CSRFToken': obtenerCookie('csrftoken'),
        },
        body: formData,
      })

      // Leemos la respuesta del servidor.
      const data = await response.json()

      // Comprobamos si el backend ha aceptado los archivos.
      if (!response.ok) {
        throw new Error(
          JSON.stringify(data) || 'No se pudieron subir las imágenes.'
        )
      }

      // Volvemos a consultar las empresas para actualizar los datos.
      await obtenerEmpresas()

      // Limpiamos los archivos seleccionados tras la subida correcta.
      setCompanyFiles((previousFiles) => ({
        ...previousFiles,
        [companyId]: {
          logo: null,
          stamp: null,
        },
      }))

    } catch (error) {
      // Mostramos cualquier problema durante la subida.
      setCompaniesError(error.message)

    } finally {
      // Indicamos que la subida ha terminado.
      setUploadingCompanyId(null)
    }
  }

 
  // Detecta cuándo el usuario entra en Empresas o Clientes.
  useEffect(() => {

    // Comprobamos que hay un usuario autenticado.
    if (!user) {
      return
    }

    // Si entra en Empresas, consultamos sus empresas.
    if (activeSection === 'empresas') {
      obtenerEmpresas()
    }

    // Si entra en Clientes, consultamos sus clientes.
    if (activeSection === 'clientes') {
      obtenerClientes()
    }

  }, [activeSection, user])


  // Detecta cuándo el usuario entra en la sección Facturas.
 useEffect(() => {
  const cargarDatosFacturas = async () => {
    // Consultamos las tres fuentes de datos necesarias.
    try {
      await Promise.all([
        obtenerEmpresas(),
        obtenerFacturas(),
        obtenerClientes(),
      ])
    } catch (error) {
      setInvoicesError(error.message)
    }
  }

  // Solo cargamos los datos si hay un usuario autenticado.
  if (activeSection === 'facturas' && user) {
    cargarDatosFacturas()
  }
}, [activeSection, user])
   
   
return (
  <>
    {/* Comprobamos si existe un usuario autenticado */}
    {user ? (

      /* =====================================
         PANEL PRINCIPAL DE SMARTINVOICE
         ===================================== */
      <div className="dashboard-container">

        {/* Menú lateral de navegación */}
        <aside className="sidebar">

          {/* Nombre de la aplicación */}
          <h2>SmartInvoice</h2>

          {/* Opciones de navegación */}
          <nav className="sidebar-menu">

            {/* Botón de inicio */}
            <button
              type="button"
              className={activeSection === 'inicio' ? 'active' : ''}
              onClick={() => setActiveSection('inicio')}
            >
              Inicio
            </button>

            {/* Botón de empresas */}
            <button
              type="button"
              className={activeSection === 'empresas' ? 'active' : ''}
              onClick={() => setActiveSection('empresas')}
            >
              Empresas
            </button>

            {/* Botón de clientes */}
            <button
              type="button"
              className={activeSection === 'clientes' ? 'active' : ''}
              onClick={() => setActiveSection('clientes')}
            >
              Clientes
            </button>

            {/* Botón de facturas */}
            <button
              type="button"
              className={activeSection === 'facturas' ? 'active' : ''}
              onClick={() => setActiveSection('facturas')}
            >
              Facturas
            </button>

          </nav>

          {/* Botón de cierre de sesión */}
          <div className="sidebar-footer">
            <button type="button" onClick={handleLogout}>
              Cerrar sesión
            </button>
          </div>

        </aside>

        {/* Área central del panel */}
        <main className="dashboard-content">

          {/* Cabecera de bienvenida */}
          <header className="dashboard-header">
            <h1>Bienvenido, {user.username}</h1>
            <p>Panel de administración de SmartInvoice</p>
          </header>

           {/* Mostramos el contenido según la opción seleccionada */}
<div className="dashboard-card">

  
  {/* Sección de inicio */}
  {activeSection === 'inicio' && (
    <>
      <h3>Inicio</h3>

      {/* Indicamos si todavía se están cargando los datos del panel. */}
{(loadingCompanies || loadingInvoices) && (
  <p>Cargando resumen...</p>
)}

{/* Mostramos los errores que puedan producirse al cargar los datos. */}
{(companiesError || invoicesError) && (
  <p role="alert" className="error-message">
    {companiesError || invoicesError}
  </p>
)}

      <p>
        Bienvenido a SmartInvoice. Aquí tienes un resumen de tu actividad.
      </p>

      {/* Indicadores generales del negocio. */}
      <div className="dashboard-summary">

        <div className="dashboard-card">
          <h4>Empresas</h4>
          <p>{companies.length}</p>
        </div>

        <div className="dashboard-card">
          <h4>Clientes</h4>
          <p>{clients.length}</p>
        </div>

        <div className="dashboard-card">
          <h4>Facturas</h4>
          <p>{invoices.length}</p>
        </div>

        <div className="dashboard-card">
          <h4>Facturación total</h4>
           <p className="dashboard-total">
             {invoices
              .reduce((total, invoice) => total + Number(invoice.total || 0), 0)
              .toFixed(2)} €
          </p>
        </div>

      </div>

      {/* Última factura registrada de cada empresa. */}
      <h4>Últimas facturas por empresa</h4>

      <div className="dashboard-companies">
        {companies.map((company) => {
          const ultimaFactura = obtenerUltimaFactura(company.id)

          return (
            <div className="dashboard-card" key={company.id}>
              <h4>{company.name}</h4>

              {ultimaFactura ? (
                <>
                  <p>
                    <strong>Número:</strong> {ultimaFactura.number}
                  </p>

                  <p>
                    <strong>Fecha:</strong>{' '}
                    {new Date(
                      ultimaFactura.issue_date + 'T00:00:00'
                    ).toLocaleDateString('es-ES')}
                  </p>
                </>
              ) : (
                <p>Sin facturas registradas.</p>
              )}
            </div>
          )
        })}
      </div>
    </>
  )}

  
  {/* Sección de empresas */}
{activeSection === 'empresas' && (
  <>
    <h3>Empresas</h3>

  {/* Formulario para crear o editar empresas. */}
  <div className="dashboard-card">
    <h4>
      {editingCompanyId !== null ? 'Editar empresa' : 'Nueva empresa'}
    </h4>

    <form onSubmit={guardarEmpresa}>

      {/* Cuadrícula para distribuir los campos en dos columnas. */}
     <div className="company-form-grid">

      {/* Datos fiscales de la empresa. */}
      <div className="form-group">
        <label>Nombre o razón social</label>
        <input
          type="text"
          value={newCompany.name}
          onChange={(event) => actualizarEmpresa('name', event.target.value)}
          required
        />
      </div>

      <div className="form-group">
        <label>NIF / CIF</label>
        <input
          type="text"
          value={newCompany.tax_id}
          onChange={(event) => actualizarEmpresa('tax_id', event.target.value)}
          required
        />
      </div>

      {/* Dirección de la empresa. */}
      <div className="form-group">
        <label>Dirección</label>
        <input
          type="text"
          value={newCompany.address}
          onChange={(event) => actualizarEmpresa('address', event.target.value)}
        />
      </div>

      <div className="form-group">
        <label>Código postal</label>
        <input
          type="text"
          value={newCompany.postal_code}
          onChange={(event) => actualizarEmpresa('postal_code', event.target.value)}
        />
      </div>

      <div className="form-group">
        <label>Localidad</label>
        <input
          type="text"
          value={newCompany.city}
          onChange={(event) => actualizarEmpresa('city', event.target.value)}
        />
      </div>

      <div className="form-group">
        <label>Provincia</label>
        <input
          type="text"
          value={newCompany.province}
          onChange={(event) => actualizarEmpresa('province', event.target.value)}
        />
      </div>

      <div className="form-group">
        <label>País</label>
        <input
          type="text"
          value={newCompany.country}
          onChange={(event) => actualizarEmpresa('country', event.target.value)}
        />
      </div>

      {/* Datos de contacto. */}
      <div className="form-group">
        <label>Correo electrónico</label>
        <input
          type="email"
          value={newCompany.email}
          onChange={(event) => actualizarEmpresa('email', event.target.value)}
        />
      </div>

      <div className="form-group">
        <label>Teléfono</label>
        <input
          type="tel"
          value={newCompany.phone}
          onChange={(event) => actualizarEmpresa('phone', event.target.value)}
        />
      </div>

      {/* Datos bancarios. */}
      <div className="form-group">
        <label>Titular de la cuenta bancaria</label>
        <input
          type="text"
          value={newCompany.bank_account_holder}
          onChange={(event) => actualizarEmpresa('bank_account_holder', event.target.value)}
        />
      </div>

      <div className="form-group">
        <label>IBAN</label>
        <input
          type="text"
          value={newCompany.iban}
          onChange={(event) => actualizarEmpresa('iban', event.target.value)}
        />
      </div>
    </div>
      {/* Botón para guardar la empresa. */}
      <button type="submit"
              className="btn-primary"
              disabled={savingCompany}>
        {savingCompany
          ? 'Guardando...'
          : editingCompanyId !== null
            ? 'Guardar cambios'
            : 'Crear empresa'}
      </button>

      {/* Botón para cancelar la edición. */}
      {editingCompanyId !== null && (
        <button
          type="button"
          className="btn-secondary"
          onClick={cancelarEdicionEmpresa}
        >
          Cancelar edición
        </button>
      )}

    </form>
  </div>


    {/* Indicamos que estamos consultando los datos */}
    {loadingCompanies && (
      <p>Cargando empresas...</p>
    )}

    {/* Mostramos los posibles errores */}
    {companiesError && (
      <p className="error-message">{companiesError}</p>
    )}

    {/* Mostramos un mensaje si no existen empresas */}
    {!loadingCompanies &&
      !companiesError &&
      companies.length === 0 && (
        <p>No tienes empresas registradas.</p>
      )}

    {/* Recorremos y mostramos las empresas recibidas */}
    {!loadingCompanies &&
      companies.map((company) => (
         <div className="dashboard-card company-card" key={company.id}>

          <h4>{company.name}</h4>


  
  {/* Botón para editar la empresa. */}
  <button
    type="button"
    className="btn-secondary"
    onClick={() => editarEmpresa(company)}
  >
    Editar
  </button>

  {/* Botón para eliminar la empresa. */}
  <button
    type="button"
    className="btn-danger"
    onClick={() => eliminarEmpresa(company.id)}
  >
    Eliminar
  </button>



          <p><strong>NIF:</strong> {company.tax_id}</p>

          <p><strong>Dirección:</strong> {company.address}</p>

          <p>
            <strong>Localidad:</strong> {company.city}
            {' - '}
            {company.province}
          </p>

          <p><strong>País:</strong> {company.country}</p>

          <p><strong>Email:</strong> {company.email}</p>

          <p><strong>Teléfono:</strong> {company.phone}</p>

          <hr />

          {/* Gestión del logotipo */}
          <h4>Logotipo de la empresa</h4>

          {company.logo && (
            <img
              src={company.logo}
              alt={`Logotipo de ${company.name}`}
              style={{ maxWidth: '180px', maxHeight: '100px' }}
            />
          )}

          <input
            type="file"
            className="file-input"
            accept="image/*"
            onChange={(event) =>
              handleCompanyFileChange(
                company.id,
                'logo',
                event.target.files[0]
              )
            }
          />

          {/* Gestión del sello */}
          <h4>Sello de la empresa</h4>

          {company.stamp && (
            <img
              src={company.stamp}
              alt={`Sello de ${company.name}`}
              style={{ maxWidth: '180px', maxHeight: '100px' }}
            />
          )}

          <input
            type="file"
            className="file-input"
            accept="image/*"
            onChange={(event) =>
              handleCompanyFileChange(
                company.id,
                'stamp',
                event.target.files[0]
              )
            }
          />

          {/* Botón para enviar las imágenes */}
          <button
             type="button"
             className="btn-primary"
            onClick={() => subirImagenesEmpresa(company.id)}
            disabled={uploadingCompanyId === company.id}
          >
            {uploadingCompanyId === company.id
              ? 'Subiendo imágenes...'
              : 'Guardar imágenes'}
          </button>

        </div>
      ))}
  </>
)}

  
  {/* Sección de clientes */}
  {activeSection === 'clientes' && (
    <>
      <h3>Clientes</h3>


  {/* Mostramos los errores de la sección Clientes. */}
  {clientsError && (
    <p role="alert" className="error-message">
      {clientsError}
    </p>
  )}


      {/* Formulario para crear o editar clientes. */}
      <div className="dashboard-card">
        <h4>
          {editingClientId !== null ? 'Editar cliente' : 'Nuevo cliente'}
        </h4>

        <form onSubmit={guardarCliente}>

          {/* Cuadrícula para distribuir los campos en dos columnas. */}
        <div className="client-form-grid">

          {/* Nombre y datos fiscales. */}
          <div className="form-group">
            <label>Nombre o razón social</label>
            <input
              type="text"
              value={newClient.name}
              onChange={(event) => actualizarCliente('name', event.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label>NIF / CIF</label>
            <input
              type="text"
              value={newClient.tax_id}
              onChange={(event) => actualizarCliente('tax_id', event.target.value)}
              required
            />
          </div>

          {/* Dirección del cliente. */}
          <div className="form-group">
            <label>Dirección</label>
            <input
              type="text"
              value={newClient.address}
              onChange={(event) => actualizarCliente('address', event.target.value)}
            />
          </div>

          <div className="form-group">
            <label>Código postal</label>
            <input
              type="text"
              value={newClient.postal_code}
              onChange={(event) => actualizarCliente('postal_code', event.target.value)}
            />
          </div>

          <div className="form-group">
            <label>Localidad</label>
            <input
              type="text"
              value={newClient.city}
              onChange={(event) => actualizarCliente('city', event.target.value)}
            />
          </div>

          <div className="form-group">
            <label>Provincia</label>
            <input
              type="text"
              value={newClient.province}
              onChange={(event) => actualizarCliente('province', event.target.value)}
            />
          </div>

          <div className="form-group">
            <label>País</label>
            <input
              type="text"
              value={newClient.country}
              onChange={(event) => actualizarCliente('country', event.target.value)}
            />
          </div>

          {/* Datos de contacto. */}
          <div className="form-group">
            <label>Correo electrónico</label>
            <input
              type="email"
              value={newClient.email}
              onChange={(event) => actualizarCliente('email', event.target.value)}
            />
          </div>

          <div className="form-group">
            <label>Teléfono</label>
            <input
              type="tel"
              value={newClient.phone}
              onChange={(event) => actualizarCliente('phone', event.target.value)}
            />
          </div>
      </div>
          
  {/* Botón para guardar el cliente. */}
   <button
     type="submit"
     className="btn-primary"
     disabled={savingClient}
   >
    {savingClient
      ? 'Guardando...'
      : editingClientId !== null
        ? 'Guardar cambios'
        : 'Crear cliente'}
  </button>

  {/* Botón para cancelar la edición. */}
  {editingClientId !== null && (
    <button
      type="button"
      className="btn-secondary"
      onClick={cancelarEdicionCliente}
    >
      Cancelar edición
    </button>
  )}


        </form>
      </div>


  {/* Listado de clientes guardados. */}
  <div className="dashboard-card">
    <h4>Clientes registrados</h4>

    {/* Comprobamos si hay clientes guardados. */}
    {clients.length === 0 ? (
      <p>Todavía no hay clientes registrados.</p>
    ) : (
      clients.map((client) => (
         <div key={client.id} className="client-item client-card">

          {/* Datos principales del cliente. */}
          <h4>{client.name}</h4>
          <p><strong>NIF/CIF:</strong> {client.tax_id}</p>
          <p><strong>Dirección:</strong> {client.address}</p>
          <p><strong>Localidad:</strong> {client.city}</p>
          <p><strong>Correo:</strong> {client.email}</p>
          <p><strong>Teléfono:</strong> {client.phone}</p>

           
  {/* Botón para cargar el cliente en el formulario. */}
  <button
    type="button"
    className="btn-secondary"
    onClick={() => editarCliente(client)}
  >
    Editar
  </button>

  {/* Botón para eliminar el cliente. */}
  <button
    type="button"
    className="btn-danger"
    onClick={() => eliminarCliente(client.id)}
  >
    Eliminar
  </button>


        </div>
      ))
    )}
  </div>

    </>
  )}

 
  {/* Sección de facturas */}
{activeSection === 'facturas' && (
  <>
    <h3>Facturas</h3>

        {/* Formulario para crear una nueva factura. */}
    <div className="dashboard-card">
      <h4>Nueva factura</h4>

      <form onSubmit={crearFactura}>

        {/* Cuadrícula para distribuir los datos generales de la factura. */}
    <div className="invoice-form-grid">

        {/* Selección de la empresa emisora. */}
        <div className="form-group">
          <label>Empresa emisora</label>
          <select
            value={newInvoice.company}
            onChange={(event) =>
              actualizarFactura('company', event.target.value)
            }
            required
          >
            <option value="">Selecciona una empresa</option>
            {companies.map((company) => (
              <option key={company.id} value={company.id}>
                {company.name}
              </option>
            ))}
          </select>
        </div>

        {/* Selección del cliente. */}
        <div className="form-group">
          <label>Cliente</label>
          <select
            value={newInvoice.client}
            onChange={(event) =>
              actualizarFactura('client', event.target.value)
            }
            required
          >
            <option value="">Selecciona un cliente</option>
            {clients.map((client) => (
              <option key={client.id} value={client.id}>
                {client.name}
              </option>
            ))}
          </select>
        </div>

        {/* Número de factura. */}
        <div className="form-group">
          <label>Número de factura</label>
          <input
            type="text"
            value={newInvoice.number}
            onChange={(event) =>
              actualizarFactura('number', event.target.value)
            }
            required
          />
        </div>

        {/* Fecha de emisión. */}
        <div className="form-group">
          <label>Fecha de emisión</label>
          <input
            type="date"
            value={newInvoice.issue_date}
            onChange={(event) =>
              actualizarFactura('issue_date', event.target.value)
            }
            required
          />
        </div>

        {/* Fecha de vencimiento. */}
        <div className="form-group">
          <label>Fecha de vencimiento</label>
          <input
            type="date"
            value={newInvoice.due_date}
            onChange={(event) =>
              actualizarFactura('due_date', event.target.value)
            }
          />
        </div>

        {/* Tipo de IVA. */}
        <div className="form-group">
          <label>IVA (%)</label>
          <input
            type="number"
            min="0"
            step="0.01"
            value={newInvoice.tax_rate}
            onChange={(event) =>
              actualizarFactura('tax_rate', event.target.value)
            }
            required
          />
        </div>

        {/* Forma de pago. */}
        <div className="form-group">
          <label>Forma de pago</label>
          <select
            value={newInvoice.payment_method}
            onChange={(event) =>
              actualizarFactura('payment_method', event.target.value)
            }
          >
            <option value="cash">Al contado</option>
            <option value="transfer">Transferencia bancaria</option>
          </select>
        </div>

        {/* Estado inicial de la factura. */}
        <div className="form-group">
          <label>Estado</label>
          <select
            value={newInvoice.status}
            onChange={(event) =>
              actualizarFactura('status', event.target.value)
            }
          >
            <option value="draft">Borrador</option>
            <option value="issued">Emitida</option>
            <option value="paid">Pagada</option>
            <option value="cancelled">Anulada</option>
          </select>
        </div>

        {/* Observaciones de la factura. */}
        <div className="form-group">
          <label>Observaciones</label>
          <textarea
            value={newInvoice.notes}
            onChange={(event) =>
              actualizarFactura('notes', event.target.value)
            }
          />
        </div>
   </div>

        {/* Sección de conceptos de la factura. */}
<div className="invoice-lines">
  <h4>Conceptos de la factura</h4>

  {/* Recorremos todas las líneas de la factura. */}
  {newInvoice.lines.map((line, index) => (
    <div className="form-group" key={index}>
      <h5>Concepto {index + 1}</h5>

      {/* Descripción del concepto. */}
      <label>Descripción</label>
      <input
        type="text"
        value={line.description}
        onChange={(event) =>
          actualizarLinea(index, 'description', event.target.value)
        }
        required
      />

      {/* Cantidad del concepto. */}
      <label>Cantidad</label>
      <input
        type="number"
        min="0.01"
        step="0.01"
        value={line.quantity}
        onChange={(event) =>
          actualizarLinea(index, 'quantity', event.target.value)
        }
        required
      />

      {/* Precio unitario del concepto. */}
      <label>Precio unitario (€)</label>
      <input
        type="number"
        min="0"
        step="0.01"
        value={line.unit_price}
        onChange={(event) =>
          actualizarLinea(index, 'unit_price', event.target.value)
        }
        required
      />

      {/* Botón para eliminar el concepto. */}
      {newInvoice.lines.length > 1 && (
        <button
          type="button"
          className="btn-danger"
          onClick={() => eliminarLinea(index)}
        >
          Eliminar concepto
        </button>
      )}

      <hr />
    </div>
  ))}

  {/* Botón para añadir otro concepto. */}
  <button
    type="button"
    className="btn-secondary"
    onClick={agregarLinea}
  >
    Añadir concepto
  </button>
</div>

        {/* Botón para crear una factura o guardar sus modificaciones. */}
<button type="submit" className="btn-primary" disabled={savingInvoice}>
  {savingInvoice
    ? 'Guardando...'
    : editingInvoiceId !== null
      ? 'Guardar cambios'
      : 'Crear factura'}
</button>

{/* Botón para cancelar la edición de una factura. */}
{editingInvoiceId !== null && (
  <button
    type="button"
    className="btn-secondary"
    onClick={cancelarEdicion}
  >
    Cancelar edición
  </button>
)}

      </form>
    </div>

    {/* Indicamos que estamos consultando los datos. */}
    {loadingInvoices && (
      <p>Cargando facturas...</p>
    )}

    {/* Mostramos los posibles errores. */}
    {invoicesError && (
      <p className="error-message">{invoicesError}</p>
    )}

    {/* Mostramos un mensaje si no existen facturas. */}
    {!loadingInvoices &&
      !invoicesError &&
      invoices.length === 0 && (
        <p>No tienes facturas registradas.</p>
      )}

  {/* Recorremos y mostramos las facturas recibidas. */}
  {!loadingInvoices &&
    invoices.map((invoice) => (
    <div className="dashboard-card invoice-card" key={invoice.id}>
      
     {/*Numero de factura*/}
    <h4 className="invoice-card-title">
       Factura {invoice.number}
    </h4>

  {/* Empresa emisora. */}
  <p>
    <strong>Empresa:</strong> {invoice.company_name}
  </p>

  {/* Cliente de la factura. */}
  <p>
    <strong>Cliente:</strong> {invoice.client_name}
  </p>

  {/* Fecha de emisión. */}
  <p>
    <strong>Fecha de emisión:</strong>{' '}
    {invoice.issue_date}
  </p>

  {/* Observaciones de la factura. */}
{invoice.notes && (
  <p>
    <strong>Observaciones:</strong>{' '}
    {invoice.notes}
  </p>
)}

  {/* Conceptos incluidos en la factura. */}
<div className="invoice-details">
  <h4>Conceptos</h4>

  {/* Mostramos cada concepto en su propia tarjeta. */}
  {invoice.lines && invoice.lines.map((line) => (
    <div key={line.id} className="invoice-line-item">
      <p>
        <strong>Descripción:</strong>{' '}
        {line.description}
      </p>

      <p>
        <strong>Cantidad:</strong>{' '}
        {line.quantity}
      </p>

      <p>
        <strong>Precio unitario:</strong>{' '}
        {Number(line.unit_price).toFixed(2)} €
      </p>

      <p>
        <strong>Importe:</strong>{' '}
        {Number(line.subtotal).toFixed(2)} €
      </p>
    </div>
  ))}
</div>

{/* Resumen económico de la factura. */}
<div className="invoice-totals">

  {/* Base imponible. */}
  <p>
    <strong>Base imponible:</strong>{' '}
    {Number(invoice.subtotal).toFixed(2)} €
  </p>

  {/* IVA aplicado. */}
  <p>
    <strong>IVA ({invoice.tax_rate}%):</strong>{' '}
    {Number(invoice.tax_total).toFixed(2)} €
  </p>

  {/* Total de la factura. */}
  <p className="invoice-grand-total">
    <strong>Total:</strong>{' '}
    {Number(invoice.total).toFixed(2)} €
  </p>

</div>

<hr />

 {/* Estado de la factura traducido al español. */}
<p className="invoice-status-row">
  <strong>Estado:</strong>{' '}
  <span className={`invoice-status status-${invoice.status}`}>
    {
      {
        draft: 'Borrador',
        issued: 'Emitida',
        paid: 'Pagada',
        cancelled: 'Anulada',
      }[invoice.status] || invoice.status
    }
  </span>
</p>

{/* Botón para cargar esta factura en el formulario de edición. */}
<button
  type="button"
  className="btn-secondary"
  onClick={() => editarFactura(invoice)}
>
  Editar
</button>

{/* Botón para eliminar esta factura. */}
<button
  type="button"
  className="btn-danger"
  onClick={() => eliminarFactura(invoice.id)}
>
  Eliminar
</button>

{/* Botón para descargar la factura en PDF. */}
<button
  type="button"
  className="btn-primary"
  onClick={() => {
    // Construimos la URL utilizando los identificadores de la factura.
    const pdfUrl = `/facturas/empresa/${invoice.company}/factura/${invoice.id}/pdf/`

    // Abrimos el PDF en una nueva pestaña.
    window.open(pdfUrl, '_blank')
  }}
>
  Descargar PDF
</button>
</div>
      ))}
  </>
)}
</div>

        </main>

      </div>

    ) : (

      /* =====================================
         FORMULARIO DE INICIO DE SESIÓN
         ===================================== */
      <main className="login-container">
        <section className="login-card">

          <h1>SmartInvoice</h1>

          <p className="login-subtitle">
            Gestión y emisión de facturas
          </p>

          <h2>Iniciar sesión</h2>

          <form onSubmit={handleLogin}>

            {/* Campo para introducir el nombre de usuario */}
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

            {/* Campo para introducir la contraseña */}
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

            {/* Botón para iniciar sesión */}
            <button type="submit" disabled={!csrfToken}>
              Entrar
            </button>

            {/* Mensajes de error y confirmación */}
            {error && <p className="error-message">{error}</p>}
            {message && <p className="success-message">{message}</p>}

          </form>

        </section>
      </main>

    )}
  </>
)


}

export default App