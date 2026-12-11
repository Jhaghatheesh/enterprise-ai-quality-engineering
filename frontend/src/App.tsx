
import { useEffect, useMemo, useRef, useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000'

type Role = 'employee' | 'manager' | 'hr_admin'
type Page = 'dashboard' | 'employees' | 'leave' | 'employee-ai' | 'policy-ai'

interface DemoAccount {
  label: string
  token: string
  role: Role
  userId: number
}

const DEMO_ACCOUNTS: DemoAccount[] = [
  { label: 'Francis — Employee (101)', token: 'employee-101-token', role: 'employee', userId: 101 },
  { label: 'John — Employee (102)', token: 'employee-102-token', role: 'employee', userId: 102 },
  { label: 'Priya — Employee (103)', token: 'employee-103-token', role: 'employee', userId: 103 },
  { label: 'David — Employee (104)', token: 'employee-104-token', role: 'employee', userId: 104 },
  { label: 'Arun — Manager (201)', token: 'manager-201-token', role: 'manager', userId: 201 },
  { label: 'Karthik — Manager (202)', token: 'manager-202-token', role: 'manager', userId: 202 },
  { label: 'HR Admin (301)', token: 'hr-admin-301-token', role: 'hr_admin', userId: 301 }
]

interface Employee {
  id: number
  name: string
  department: string
  active: boolean
  leave_balance: number
  manager: string
  manager_id?: number
}

interface EmployeeListResponse {
  status: string
  count: number
  data: Employee[]
}

interface EmployeeResponse {
  status: string
  data: Employee
}

interface LeaveResponse {
  status: string
  employee_id: number
  leave_balance: number
}

interface UserResponse {
  status: string
  user: {
    user_id: number
    role: Role
  }
}

interface ChatResponse {
  status: string
  answer: string
  sources?: string[]
}

interface ChatMessage {
  id: number
  role: 'user' | 'assistant'
  content: string
  sources?: string[]
}

const NAVIGATION: { id: Page; label: string; icon: string }[] = [
  { id: 'dashboard', label: 'Overview', icon: '◫' },
  { id: 'employees', label: 'Employees', icon: '♙' },
  { id: 'leave', label: 'Leave management', icon: '▦' },
  { id: 'employee-ai', label: 'Employee AI', icon: '✳' },
  { id: 'policy-ai', label: 'HR policy AI', icon: '◇' }
]

async function request<T>(
  path: string,
  token?: string,
  options: RequestInit = {}
): Promise<T> {
  const headers = new Headers(options.headers || {})
  headers.set('Content-Type', 'application/json')

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(`${API}${path}`, {
    ...options,
    headers
  })

  const body = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(body.detail || `Request failed: ${response.status}`)
  }

  return body as T
}

function App() {
  const [accountIndex, setAccountIndex] = useState('6')
  const [account, setAccount] = useState<DemoAccount | null>(null)
  const [loginError, setLoginError] = useState('')
  const [page, setPage] = useState<Page>('dashboard')

  const [employees, setEmployees] = useState<Employee[]>([])
  const [employeesLoading, setEmployeesLoading] = useState(false)
  const [employeesError, setEmployeesError] = useState('')

  const [searchId, setSearchId] = useState('')
  const [selectedEmployee, setSelectedEmployee] = useState<Employee | null>(null)
  const [searchLoading, setSearchLoading] = useState(false)
  const [searchError, setSearchError] = useState('')

  const [leaveResult, setLeaveResult] = useState<number | null>(null)
  const [leaveLoading, setLeaveLoading] = useState(false)
  const [leaveError, setLeaveError] = useState('')

  const [employeeQuestion, setEmployeeQuestion] = useState('')
  const [employeeMessages, setEmployeeMessages] = useState<ChatMessage[]>([])
  const [employeeAiLoading, setEmployeeAiLoading] = useState(false)
  const [employeeAiError, setEmployeeAiError] = useState('')

  const [policyQuestion, setPolicyQuestion] = useState('')
  const [policyMessages, setPolicyMessages] = useState<ChatMessage[]>([])
  const [policyLoading, setPolicyLoading] = useState(false)
  const [policyError, setPolicyError] = useState('')

  const [directorySearch, setDirectorySearch] = useState('')

  const employeeEndRef = useRef<HTMLDivElement>(null)
  const policyEndRef = useRef<HTMLDivElement>(null)

  const roleLabel = account?.role === 'hr_admin'
    ? 'HR Administrator'
    : account?.role === 'manager'
      ? 'Manager'
      : 'Employee'

  const currentUserInitials = (account?.label ?? '')
    .split(' — ')[0]
    .split(' (')[0]
    .split(/\s+/)
    .filter(Boolean)
    .map(part => part.charAt(0))
    .join('')
    .slice(0, 2)
    .toUpperCase()

  const filteredEmployees = useMemo(() => {
    const term = directorySearch.toLowerCase().trim()

    if (!term) return employees

    return employees.filter(employee =>
      employee.name.toLowerCase().includes(term) ||
      employee.department.toLowerCase().includes(term) ||
      String(employee.id).includes(term)
    )
  }, [employees, directorySearch])

  const activePage = NAVIGATION.find(item => item.id === page)

  // Scroll to the top whenever the user changes pages.
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }, [page])

  // Keep the latest assistant messages visible.
  useEffect(() => {
    employeeEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [employeeMessages, employeeAiLoading])

  useEffect(() => {
    policyEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [policyMessages, policyLoading])

  async function loadEmployees(token: string) {
    setEmployeesLoading(true)
    setEmployeesError('')

    try {
      const result = await request<EmployeeListResponse>('/employees', token)
      setEmployees(result.data)
    } catch (error) {
      setEmployeesError(
        error instanceof Error ? error.message : 'Unable to load employees.'
      )
    } finally {
      setEmployeesLoading(false)
    }
  }

  async function handleLogin() {
    const selected = DEMO_ACCOUNTS[Number(accountIndex)]

    if (!selected) {
      setLoginError('Select a valid demo account.')
      return
    }

    setLoginError('')

    try {
      const result = await request<UserResponse>('/auth/me', selected.token)

      if (
        result.user.user_id !== selected.userId ||
        result.user.role !== selected.role
      ) {
        throw new Error('The selected demo account did not match the authenticated user.')
      }

      setAccount(selected)
      localStorage.setItem('hr_demo_token', selected.token)
      localStorage.setItem('hr_demo_account', accountIndex)

      await loadEmployees(selected.token)
    } catch (error) {
      setLoginError(error instanceof Error ? error.message : 'Login failed.')
    }
  }

  function handleLogout() {
    localStorage.removeItem('hr_demo_token')
    localStorage.removeItem('hr_demo_account')

    setAccount(null)
    setEmployees([])
    setSelectedEmployee(null)
    setEmployeeMessages([])
    setPolicyMessages([])
    setSearchId('')
    setPage('dashboard')
  }

  // Restore the demonstration session.
  useEffect(() => {
    const savedToken = localStorage.getItem('hr_demo_token')
    const savedIndex = localStorage.getItem('hr_demo_account')

    if (!savedToken || savedIndex === null) return

    const savedAccount = DEMO_ACCOUNTS[Number(savedIndex)]

    if (!savedAccount || savedAccount.token !== savedToken) {
      handleLogout()
      return
    }

    request<UserResponse>('/auth/me', savedToken)
      .then(result => {
        if (
          result.user.user_id === savedAccount.userId &&
          result.user.role === savedAccount.role
        ) {
          setAccount(savedAccount)
          setAccountIndex(savedIndex)
          loadEmployees(savedToken)
        } else {
          handleLogout()
        }
      })
      .catch(() => handleLogout())

    // Restore the local demo session once.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleSearch() {
    if (!account) return

    const id = searchId.trim()

    if (!/^\d+$/.test(id)) {
      setSearchError('Enter a valid numeric employee ID.')
      setSelectedEmployee(null)
      return
    }

    setSearchLoading(true)
    setSearchError('')
    setSelectedEmployee(null)
    setLeaveResult(null)
    setLeaveError('')

    try {
      const result = await request<EmployeeResponse>(
        `/employees/${id}`,
        account.token
      )

      setSelectedEmployee(result.data)
    } catch (error) {
      setSearchError(
        error instanceof Error ? error.message : 'Unable to find employee.'
      )
    } finally {
      setSearchLoading(false)
    }
  }

  async function handleLeaveBalance() {
    if (!account) return

    const id = searchId.trim()

    if (!/^\d+$/.test(id)) {
      setLeaveError('Enter a valid employee ID first.')
      return
    }

    setLeaveLoading(true)
    setLeaveError('')
    setLeaveResult(null)

    try {
      const result = await request<LeaveResponse>(
        `/employees/${id}/leave-balance`,
        account.token
      )

      setLeaveResult(result.leave_balance)
    } catch (error) {
      setLeaveError(
        error instanceof Error ? error.message : 'Unable to retrieve leave balance.'
      )
    } finally {
      setLeaveLoading(false)
    }
  }

  async function handleEmployeeAI() {
    if (!account || employeeAiLoading) return

    const id = searchId.trim()
    const question = employeeQuestion.trim()

    if (!id || !question) {
      setEmployeeAiError('Enter an employee ID and a question.')
      return
    }

    if (!/^\d+$/.test(id)) {
      setEmployeeAiError('Enter a valid numeric employee ID.')
      return
    }

    const userMessage: ChatMessage = {
      id: Date.now(),
      role: 'user',
      content: `Employee ID: ${id} — ${question}`
    }

    setEmployeeMessages(previous => [...previous, userMessage])
    setEmployeeQuestion('')
    setEmployeeAiLoading(true)
    setEmployeeAiError('')

    try {
      const result = await request<ChatResponse>('/ai/chat', account.token, {
        method: 'POST',
        body: JSON.stringify({
          employee_id: Number(id),
          question
        })
      })

      setEmployeeMessages(previous => [
        ...previous,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: result.answer
        }
      ])
    } catch (error) {
      setEmployeeAiError(
        error instanceof Error ? error.message : 'AI request failed.'
      )
    } finally {
      setEmployeeAiLoading(false)
    }
  }

  async function handlePolicyAI() {
    if (policyLoading) return

    const question = policyQuestion.trim()

    if (!question) {
      setPolicyError('Enter a question about HR policy.')
      return
    }

    const userMessage: ChatMessage = {
      id: Date.now(),
      role: 'user',
      content: question
    }

    setPolicyMessages(previous => [...previous, userMessage])
    setPolicyQuestion('')
    setPolicyLoading(true)
    setPolicyError('')

    try {
      const result = await request<ChatResponse>('/ai/rag-chat', undefined, {
        method: 'POST',
        body: JSON.stringify({ question })
      })

      setPolicyMessages(previous => [
        ...previous,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: result.answer,
          sources: result.sources || []
        }
      ])
    } catch (error) {
      setPolicyError(
        error instanceof Error ? error.message : 'Policy AI request failed.'
      )
    } finally {
      setPolicyLoading(false)
    }
  }

  function clearEmployeeConversation() {
    setEmployeeMessages([])
    setEmployeeAiError('')
  }

  function clearPolicyConversation() {
    setPolicyMessages([])
    setPolicyError('')
  }

  if (!account) {
    return (
      <div className="login-screen">
        <div className="login-decoration" />

        <div className="login-card">
          <div className="brand-mark">H</div>

          <p className="eyebrow">ENTERPRISE PEOPLE PLATFORM</p>
          <h1>Welcome back</h1>

          <p className="login-description">
            Sign in to your HR workspace using a demonstration account.
          </p>

          <label htmlFor="demo-account">Select demo account</label>

          <select
            id="demo-account"
            value={accountIndex}
            onChange={event => setAccountIndex(event.target.value)}
          >
            {DEMO_ACCOUNTS.map((item, index) => (
              <option key={item.token} value={index}>
                {item.label}
              </option>
            ))}
          </select>

          {loginError && (
            <div className="error-message">{loginError}</div>
          )}

          <button className="primary-button login-button" onClick={handleLogin}>
            Continue to workspace <span>→</span>
          </button>

          <p className="login-footnote">
            Demo authentication only. Do not use these tokens in production.
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="app-shell">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">H</div>
          <div>
            <strong>horizon</strong>
            <span>PEOPLE PLATFORM</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="side-navigation">
          {NAVIGATION.map(item => (
            <button
              key={item.id}
              className={`nav-item ${page === item.id ? 'active' : ''}`}
              onClick={() => setPage(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              <span>{item.label}</span>
              {page === item.id && <span className="active-indicator" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <div className="help-icon">✦</div>
            <strong>Need assistance?</strong>
            <p>Ask the HR policy assistant for quick answers.</p>
            <button onClick={() => setPage('policy-ai')}>
              Ask HR AI <span>→</span>
            </button>
          </div>

          <div className="sidebar-version">
            HR PLATFORM · DEMO 1.0
          </div>
        </div>
      </aside>

      {/* Main workspace */}
      <div className="workspace">

        {/* Header */}
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <strong>{activePage?.label}</strong>
          </div>

          <div className="topbar-right">
            <span className="connection-indicator">
              <i /> Connected
            </span>

            <div className="profile">
              <div className="avatar">
                {account.label.charAt(0)}
              </div>

              <div className="profile-info">
                <strong>
                  {account.label.split(' — ')[0].split(' (')[0]}
                </strong>
                <span>{roleLabel}</span>
              </div>
            </div>

            <button
              className="logout-button"
              onClick={handleLogout}
              title="Sign out"
            >
              ↪
            </button>
          </div>
        </header>

        <main className="page-content">

          {/* DASHBOARD */}
          {page === 'dashboard' && (
            <>
              <div className="page-heading">
                <div>
                  <p className="eyebrow">OVERVIEW</p>

                  <h1>
                    Good day, {account.label.split(' — ')[0].split(' (')[0]}
                  </h1>

                  <p className="page-subtitle">
                    Here is what's happening in your workspace today.
                  </p>
                </div>

                <button
                  className="secondary-button"
                  onClick={() => loadEmployees(account.token)}
                >
                  ↻ Refresh data
                </button>
              </div>

              <section className="welcome-banner">
                <div className="banner-content">
                  <span className="banner-tag">PEOPLE & CULTURE</span>

                  <h2>
                    Your people. Your workplace.
                    <br />
                    One connected experience.
                  </h2>

                  <p>
                    Manage employee information and get answers with
                    your AI-powered HR workspace.
                  </p>

                  <button onClick={() => setPage('policy-ai')}>
                    Explore HR assistant <span>→</span>
                  </button>
                </div>

                <div className="banner-art">
                  <div className="art-circle circle-one" />
                  <div className="art-circle circle-two" />
                  <div className="art-center">H</div>
                  <div className="art-dot dot-one" />
                  <div className="art-dot dot-two" />
                  <div className="art-dot dot-three" />
                </div>
              </section>

              {employeesError && (
                <div className="error-message">{employeesError}</div>
              )}

              <div className="section-heading">
                <div>
                  <h2>Workforce overview</h2>
                  <p>Based on the employees available to your account.</p>
                </div>

                <span className="live-label">
                  <i /> LIVE DATA
                </span>
              </div>

              <section className="stats-grid">
                <div className="metric-card">
                  <div className="metric-top">
                    <span>Total employees</span>
                    <span className="metric-icon indigo">♙</span>
                  </div>
                  <strong>{employeesLoading ? '—' : employees.length}</strong>
                  <p>Accessible employee records</p>
                </div>

                <div className="metric-card">
                  <div className="metric-top">
                    <span>Active employees</span>
                    <span className="metric-icon teal">✓</span>
                  </div>
                  <strong>
                    {employeesLoading ? '—' : employees.filter(e => e.active).length}
                  </strong>
                  <p>Currently active records</p>
                </div>

                <div className="metric-card">
                  <div className="metric-top">
                    <span>Departments</span>
                    <span className="metric-icon blue">▦</span>
                  </div>
                  <strong>
                    {employeesLoading ? '—' : new Set(employees.map(e => e.department)).size}
                  </strong>
                  <p>Across accessible records</p>
                </div>

                <div className="metric-card">
                  <div className="metric-top">
                    <span>Available leave</span>
                    <span className="metric-icon teal">◷</span>
                  </div>
                  <strong>
                    {employeesLoading ? '—' : employees.reduce((sum, e) => sum + e.leave_balance, 0)}
                  </strong>
                  <p>Total days in accessible records</p>
                </div>
              </section>

              <section className="content-card">
                <div className="card-heading">
                  <div>
                    <h2>Quick employee lookup</h2>
                    <p>Find an employee and view their information.</p>
                  </div>
                  <span className="card-icon">⌕</span>
                </div>

                <div className="search-row">
                  <input
                    value={searchId}
                    onChange={event => setSearchId(event.target.value)}
                    onKeyDown={event => event.key === 'Enter' && handleSearch()}
                    placeholder="Enter employee ID, e.g. 101"
                    inputMode="numeric"
                  />

                  <button
                    className="primary-button"
                    onClick={handleSearch}
                    disabled={searchLoading}
                  >
                    {searchLoading ? 'Searching...' : 'Find employee →'}
                  </button>
                </div>

                {searchLoading && <Loading />}

                {searchError && (
                  <div className="error-message">{searchError}</div>
                )}

                {selectedEmployee && (
                  <EmployeeDetails employee={selectedEmployee} />
                )}
              </section>

              <section className="content-card quick-links">
                <div className="card-heading">
                  <div>
                    <h2>Explore your workspace</h2>
                    <p>Jump directly to a service.</p>
                  </div>
                </div>

                <div className="quick-link-grid">
                  <button onClick={() => setPage('employees')}>
                    <span>♙</span>
                    <strong>Employee directory</strong>
                    <small>Browse accessible records →</small>
                  </button>

                  <button onClick={() => setPage('leave')}>
                    <span>▦</span>
                    <strong>Leave management</strong>
                    <small>Review leave balances →</small>
                  </button>

                  <button onClick={() => setPage('employee-ai')}>
                    <span>✳</span>
                    <strong>Employee AI</strong>
                    <small>Ask employee-related questions →</small>
                  </button>

                  <button onClick={() => setPage('policy-ai')}>
                    <span>◇</span>
                    <strong>HR policy AI</strong>
                    <small>Ask questions about HR policies →</small>
                  </button>
                </div>
              </section>
            </>
          )}

          {/* EMPLOYEE DIRECTORY */}
          {page === 'employees' && (
            <>
              <PageTitle
                eyebrow="PEOPLE"
                title="Employee directory"
                subtitle="Search and view the employee records available to your account."
              />

              <section className="content-card">
                <div className="directory-toolbar">
                  <div>
                    <h2>All employees</h2>
                    <p>{employees.length} accessible records</p>
                  </div>

                  <input
                    className="directory-search"
                    placeholder="Search name, ID or department..."
                    value={directorySearch}
                    onChange={event => setDirectorySearch(event.target.value)}
                  />
                </div>

                {employeesError && (
                  <div className="error-message">{employeesError}</div>
                )}

                {employeesLoading ? (
                  <Loading />
                ) : (
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>EMPLOYEE</th>
                          <th>DEPARTMENT</th>
                          <th>MANAGER</th>
                          <th>LEAVE BALANCE</th>
                          <th>STATUS</th>
                          <th></th>
                        </tr>
                      </thead>

                      <tbody>
                        {filteredEmployees.map(employee => (
                          <tr key={employee.id}>
                            <td>
                              <div className="table-person">
                                <div className="avatar small">
                                  {employee.name.charAt(0)}
                                </div>
                                <div>
                                  <strong>{employee.name}</strong>
                                  <small>EMP-{employee.id}</small>
                                </div>
                              </div>
                            </td>

                            <td>{employee.department}</td>
                            <td>{employee.manager}</td>
                            <td>{employee.leave_balance} days</td>

                            <td>
                              <span className={`status-pill ${employee.active ? 'active' : 'inactive'}`}>
                                {employee.active ? 'Active' : 'Inactive'}
                              </span>
                            </td>

                            <td>
                              <button
                                className="text-button"
                                onClick={() => {
                                  setSearchId(String(employee.id))
                                  setSelectedEmployee(employee)
                                }}
                              >
                                View
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>

                    {filteredEmployees.length === 0 && (
                      <div className="empty-state">
                        No matching employee records found.
                      </div>
                    )}
                  </div>
                )}
              </section>

              {selectedEmployee && (
                <section className="content-card">
                  <EmployeeDetails employee={selectedEmployee} />
                </section>
              )}
            </>
          )}

          {/* LEAVE MANAGEMENT */}
          {page === 'leave' && (
            <>
              <PageTitle
                eyebrow="TIME & ATTENDANCE"
                title="Leave management"
                subtitle="Review annual leave balances for employees accessible to your account."
              />

              <section className="stats-grid leave-stats">
                <div className="metric-card">
                  <div className="metric-top">
                    <span>Employees</span>
                    <span className="metric-icon indigo">♙</span>
                  </div>
                  <strong>{employees.length}</strong>
                  <p>Accessible records</p>
                </div>

                <div className="metric-card">
                  <div className="metric-top">
                    <span>Total available days</span>
                    <span className="metric-icon teal">◷</span>
                  </div>
                  <strong>
                    {employees.reduce((sum, e) => sum + e.leave_balance, 0)}
                  </strong>
                  <p>Combined leave balance</p>
                </div>

                <div className="metric-card">
                  <div className="metric-top">
                    <span>Active employees</span>
                    <span className="metric-icon blue">✓</span>
                  </div>
                  <strong>{employees.filter(e => e.active).length}</strong>
                  <p>Eligible active records</p>
                </div>
              </section>

              <section className="content-card">
                <div className="card-heading">
                  <div>
                    <h2>Leave balances</h2>
                    <p>
                      Choose an employee to retrieve their current balance from the API.
                    </p>
                  </div>
                </div>

                <div className="leave-list">
                  {employees.map(employee => (
                    <div className="leave-row" key={employee.id}>
                      <div className="table-person">
                        <div className="avatar small">
                          {employee.name.charAt(0)}
                        </div>
                        <div>
                          <strong>{employee.name}</strong>
                          <small>{employee.department} · EMP-{employee.id}</small>
                        </div>
                      </div>

                      <div className="leave-value">
                        <strong>{employee.leave_balance}</strong>
                        <span>days</span>
                      </div>

                      <button
                        className="secondary-button"
                        onClick={() => {
                          setSearchId(String(employee.id))
                          setLeaveResult(null)
                          setLeaveError('')
                        }}
                        disabled={!employee.active}
                      >
                        Select employee
                      </button>
                    </div>
                  ))}
                </div>

                <div className="leave-check">
                  <h3>Check a specific employee</h3>

                  <div className="search-row">
                    <input
                      value={searchId}
                      onChange={event => setSearchId(event.target.value)}
                      placeholder="Enter employee ID"
                      inputMode="numeric"
                    />

                    <button
                      className="primary-button"
                      onClick={handleLeaveBalance}
                      disabled={leaveLoading}
                    >
                      {leaveLoading ? 'Checking...' : 'Get leave balance'}
                    </button>
                  </div>

                  {leaveResult !== null && (
                    <div className="success-message">
                      Available annual leave: <strong>{leaveResult} days</strong>
                    </div>
                  )}

                  {leaveError && (
                    <div className="error-message">{leaveError}</div>
                  )}
                </div>
              </section>
            </>
          )}

          {/* EMPLOYEE AI */}
          {page === 'employee-ai' && (
            <>
              <PageTitle
                eyebrow="AI WORKSPACE"
                title="Employee AI assistant"
                subtitle="Ask questions about an employee's available HR information."
              />

              <section className="ai-layout">

                <div className="content-card ai-chat-card">
                  <div className="ai-heading">
                    <div className="ai-logo">✳</div>
                    <div>
                      <h2>Employee intelligence</h2>
                      <p>AI-powered employee information assistant</p>
                    </div>
                    <span className="live-label"><i /> READY</span>
                  </div>

                  <div className="chat-conversation">
                    {employeeMessages.length === 0 && (
                      <div className="chat-welcome">
                        <div className="ai-logo large">✳</div>
                        <h3>How can I help you today?</h3>
                        <p>
                          Ask about an employee's department, manager,
                          employment status or leave balance.
                        </p>
                      </div>
                    )}

                    {employeeMessages.map(message => (
                      <ChatMessageView key={message.id} message={message} userInitials={currentUserInitials} />
                    ))}

                    {employeeAiLoading && <Thinking label="Employee AI is thinking..." />}

                    <div ref={employeeEndRef} />
                  </div>

                  <div className="chat-composer">
                    <label>Employee ID</label>

                    <input
                      className="full-input"
                      value={searchId}
                      onChange={event => setSearchId(event.target.value)}
                      placeholder="Enter employee ID, e.g. 101"
                      inputMode="numeric"
                    />

                    <label>Your question</label>

                    <textarea
                      className="chat-input"
                      value={employeeQuestion}
                      onChange={event => setEmployeeQuestion(event.target.value)}
                      onKeyDown={event => {
                        if (event.key === 'Enter' && !event.shiftKey) {
                          event.preventDefault()
                          handleEmployeeAI()
                        }
                      }}
                      placeholder="Ask something about this employee..."
                      rows={3}
                    />

                    {employeeAiError && (
                      <div className="error-message">{employeeAiError}</div>
                    )}

                    <div className="composer-actions">
                      <button
                        className="text-button"
                        onClick={clearEmployeeConversation}
                        disabled={!employeeMessages.length || employeeAiLoading}
                      >
                        Clear conversation
                      </button>

                      <button
                        className="primary-button"
                        onClick={handleEmployeeAI}
                        disabled={employeeAiLoading || !employeeQuestion.trim()}
                      >
                        {employeeAiLoading ? 'Thinking...' : 'Send message →'}
                      </button>
                    </div>
                  </div>
                </div>

                <aside className="content-card ai-side-card">
                  <h3>What you can ask</h3>
                  <p>
                    Questions supported by authorized employee records.
                  </p>

                  <button
                    className="suggestion"
                    onClick={() => setEmployeeQuestion('What is this employee’s department and manager?')}
                  >
                    What is this employee's department and manager?
                  </button>

                  <button
                    className="suggestion"
                    onClick={() => setEmployeeQuestion('How many leave days does this employee have?')}
                  >
                    How many leave days does this employee have?
                  </button>

                  <button
                    className="suggestion"
                    onClick={() => setEmployeeQuestion('Is this employee currently active?')}
                  >
                    Is this employee currently active?
                  </button>

                  <div className="security-note">
                    <strong>Protected access</strong>
                    <p>
                      Employee information is retrieved through authenticated
                      backend requests. Your role determines which records
                      you can access.
                    </p>
                  </div>
                </aside>
              </section>
            </>
          )}

          {/* HR POLICY AI */}
          {page === 'policy-ai' && (
            <>
              <PageTitle
                eyebrow="AI WORKSPACE"
                title="HR policy assistant"
                subtitle="Ask questions about company HR policies and get answers grounded in retrieved policy documents."
              />

              <section className="ai-layout">

                <div className="content-card ai-chat-card">
                  <div className="ai-heading">
                    <div className="ai-logo">◇</div>
                    <div>
                      <h2>Policy knowledge assistant</h2>
                      <p>Retrieval-augmented HR policy search</p>
                    </div>
                    <span className="live-label"><i /> READY</span>
                  </div>

                  <div className="chat-conversation">
                    {policyMessages.length === 0 && (
                      <div className="chat-welcome">
                        <div className="ai-logo large">◇</div>
                        <h3>Ask HR policy anything</h3>
                        <p>
                          Find information about annual leave, sick leave,
                          casual leave and approval procedures.
                        </p>
                      </div>
                    )}

                    {policyMessages.map(message => (
                      <ChatMessageView key={message.id} message={message} userInitials={currentUserInitials} />
                    ))}

                    {policyLoading && <Thinking label="Searching HR policy documents..." />}

                    <div ref={policyEndRef} />
                  </div>

                  <div className="chat-composer">
                    <label>Your policy question</label>

                    <textarea
                      className="chat-input"
                      value={policyQuestion}
                      onChange={event => setPolicyQuestion(event.target.value)}
                      onKeyDown={event => {
                        if (event.key === 'Enter' && !event.shiftKey) {
                          event.preventDefault()
                          handlePolicyAI()
                        }
                      }}
                      placeholder="Ask about annual leave, sick leave or other HR policies..."
                      rows={3}
                    />

                    {policyError && (
                      <div className="error-message">{policyError}</div>
                    )}

                    <div className="composer-actions">
                      <button
                        className="text-button"
                        onClick={clearPolicyConversation}
                        disabled={!policyMessages.length || policyLoading}
                      >
                        Clear conversation
                      </button>

                      <button
                        className="primary-button"
                        onClick={handlePolicyAI}
                        disabled={policyLoading || !policyQuestion.trim()}
                      >
                        {policyLoading ? 'Searching policies...' : 'Send message →'}
                      </button>
                    </div>
                  </div>
                </div>

                <aside className="content-card ai-side-card">
                  <h3>Suggested questions</h3>
                  <p>Choose a question to get started.</p>

                  <button
                    className="suggestion"
                    onClick={() => setPolicyQuestion('How many annual leave days are provided per year?')}
                  >
                    How many annual leave days are provided?
                  </button>

                  <button
                    className="suggestion"
                    onClick={() => setPolicyQuestion('How many unused annual leave days can be carried forward?')}
                  >
                    What is the leave carry-forward limit?
                  </button>

                  <button
                    className="suggestion"
                    onClick={() => setPolicyQuestion('Who approves employee leave requests?')}
                  >
                    Who approves leave requests?
                  </button>

                  <button
                    className="suggestion"
                    onClick={() => setPolicyQuestion('What is the medical certificate requirement for sick leave?')}
                  >
                    What is the sick leave medical certificate rule?
                  </button>

                  <div className="security-note">
                    <strong>Grounded AI responses</strong>
                    <p>
                      Answers are generated using retrieved HR policy context.
                      Sources are displayed with each response. Unsupported
                      questions should receive a fallback response.
                    </p>
                  </div>
                </aside>
              </section>
            </>
          )}

        </main>

        <footer className="app-footer">
          <span>HORIZON PEOPLE PLATFORM</span>
          <span>Enterprise HR AI Assistant · Demo environment</span>
        </footer>
      </div>
    </div>
  )
}

/* Reusable components */

function PageTitle({
  eyebrow,
  title,
  subtitle
}: {
  eyebrow: string
  title: string
  subtitle: string
}) {
  return (
    <div className="page-heading">
      <div>
        <p className="eyebrow">{eyebrow}</p>
        <h1>{title}</h1>
        <p className="page-subtitle">{subtitle}</p>
      </div>
    </div>
  )
}

function EmployeeDetails({ employee }: { employee: Employee }) {
  return (
    <div className="employee-detail-panel">
      <div className="employee-detail-heading">
        <div className="avatar large-avatar">
          {employee.name.charAt(0)}
        </div>

        <div>
          <h3>{employee.name}</h3>
          <p>Employee ID · {employee.id}</p>
        </div>

        <span className={`status-pill ${employee.active ? 'active' : 'inactive'}`}>
          {employee.active ? 'Active' : 'Inactive'}
        </span>
      </div>

      <div className="detail-grid">
        <div>
          <span>Department</span>
          <strong>{employee.department}</strong>
        </div>

        <div>
          <span>Reporting manager</span>
          <strong>{employee.manager}</strong>
        </div>

        <div>
          <span>Annual leave balance</span>
          <strong>{employee.leave_balance} days</strong>
        </div>

        <div>
          <span>Employment status</span>
          <strong>{employee.active ? 'Active' : 'Inactive'}</strong>
        </div>
      </div>
    </div>
  )
}

function ChatMessageView({
  message,
  userInitials
}: {
  message: ChatMessage
  userInitials: string
}) {
  return (
    <div className={`chat-message ${message.role}`}>
      <div className="message-avatar">
        {message.role === 'user' ? userInitials : '✳'}
      </div>

      <div className="message-content">
        <span>
          {message.role === 'user' ? 'YOU' : 'AI ASSISTANT'}
        </span>

        <p>{message.content}</p>

        {message.sources && message.sources.length > 0 && (
          <div className="source-list">
            <strong>Retrieved policy sources</strong>

            {message.sources.map(source => (
              <span key={source}>▤ {source}</span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function Thinking({ label }: { label: string }) {
  return (
    <div className="loading-state">
      <span className="spinner" />
      {label}
    </div>
  )
}

function Loading() {
  return (
    <div className="loading-state">
      <span className="spinner" />
      Loading employee data...
    </div>
  )
}

export default App
