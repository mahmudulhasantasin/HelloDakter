import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Activity, AlertTriangle, History, LogOut, Mic, PhoneCall, User } from 'lucide-react'
import { useAuth } from '../lib/auth'
import type { ReactNode } from 'react'

export function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const navClass = ({ isActive }: { isActive: boolean }) =>
    `inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition ${
      isActive
        ? 'bg-teal-50 text-teal-800 ring-1 ring-teal-200'
        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
    }`

  return (
    <div className="min-h-screen flex flex-col bg-[#f5f8f7]">
      {/* Persistent safety disclaimer bar */}
      <div className="bg-teal-900 text-teal-50 text-xs sm:text-sm">
        <div className="mx-auto max-w-7xl px-4 py-1.5 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-3.5 h-3.5 text-amber-300 shrink-0" />
            <span className="bangla">
              HelloDakter ডাক্তার নয় — প্রাথমিক স্বাস্থ্য তথ্য ও ট্রিজে সহায়ক। জরুরি অবস্থায় কল করুন{' '}
              <strong className="text-white">999</strong> বা <strong className="text-white">16263 (স্বাস্থ্য বাতায়ন)</strong>।
            </span>
          </div>
          <span className="text-teal-200 text-xs hidden sm:inline">Channels: Cellular · Web · WhatsApp</span>
        </div>
      </div>

      {/* Main header */}
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-slate-200">
        <div className="mx-auto max-w-7xl px-4 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5 shrink-0">
            <div className="w-9 h-9 rounded-xl bg-teal-700 text-white flex items-center justify-center shadow-sm">
              <PhoneCall className="w-4.5 h-4.5" />
            </div>
            <div className="leading-tight">
              <div className="font-bold text-slate-900 tracking-tight">HelloDakter</div>
              <div className="text-[11px] text-teal-700 font-medium bangla">স্বাস্থ্যবন্ধু AI</div>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            <NavLink to="/call" className={navClass}>
              <Mic className="w-4 h-4" />
              <span>AI Call</span>
            </NavLink>
            <NavLink to="/dashboard" className={navClass}>
              <Activity className="w-4 h-4" />
              <span>Dashboard</span>
            </NavLink>
            <NavLink to="/history" className={navClass}>
              <History className="w-4 h-4" />
              <span>History &amp; Safety</span>
            </NavLink>
            {user && (
              <NavLink to="/profile" className={navClass}>
                <User className="w-4 h-4" />
                <span>Profile</span>
              </NavLink>
            )}
          </nav>

          <div className="flex items-center gap-2">
            {user ? (
              <>
                <span className="hidden sm:inline text-xs font-medium text-slate-600 bg-slate-100 rounded-full px-3 py-1">
                  {user.full_name}
                </span>
                <button
                  onClick={() => {
                    logout()
                    navigate('/')
                  }}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  <LogOut className="w-4 h-4" />
                  <span className="hidden sm:inline">Logout</span>
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100"
                >
                  Sign In
                </Link>
                <Link
                  to="/call"
                  className="rounded-lg bg-teal-700 px-3.5 py-1.5 text-sm font-semibold text-white hover:bg-teal-800 shadow-sm"
                >
                  Start Call
                </Link>
              </>
            )}
          </div>
        </div>

        {/* Mobile nav */}
        <div className="md:hidden border-t border-slate-100 px-2 py-1.5 flex items-center justify-around bg-white">
          <NavLink to="/call" className={navClass}>
            <Mic className="w-4 h-4" />
            <span>Call</span>
          </NavLink>
          <NavLink to="/dashboard" className={navClass}>
            <Activity className="w-4 h-4" />
            <span>Ops</span>
          </NavLink>
          <NavLink to="/history" className={navClass}>
            <History className="w-4 h-4" />
            <span>Audit</span>
          </NavLink>
          {user && (
            <NavLink to="/profile" className={navClass}>
              <User className="w-4 h-4" />
              <span>Profile</span>
            </NavLink>
          )}
        </div>
      </header>

      <main className="flex-1 mx-auto w-full max-w-7xl px-4 py-6">{children}</main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 py-4 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-500">
          <span>HelloDakter (ShasthoBondhu AI) — Multilingual Triage Assistant for Bangladesh</span>
          <span>Not a replacement for a licensed physician · Emergency: 999 / 16263</span>
        </div>
      </footer>
    </div>
  )
}
