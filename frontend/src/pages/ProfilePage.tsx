import { useState } from 'react'
import { CheckCircle2, UserCog } from 'lucide-react'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import type { LanguageType } from '../types'

export function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [fullName, setFullName] = useState(user?.full_name ?? '')
  const [preferredLanguage, setPreferredLanguage] = useState<LanguageType>(
    user?.profile?.preferred_language ?? 'bn',
  )
  const [district, setDistrict] = useState(user?.profile?.district ?? '')
  const [emergencyContact, setEmergencyContact] = useState('')
  const [dataConsent, setDataConsent] = useState(user?.profile?.data_consent ?? true)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setSaved(false)
    setError(null)
    try {
      await api.updateProfile({
        full_name: fullName,
        preferred_language: preferredLanguage,
        district,
        emergency_contact: emergencyContact.trim() ? emergencyContact.trim() : undefined,
        data_consent: dataConsent,
      })
      await refreshUser()
      setEmergencyContact('')
      setSaved(true)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save profile')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-xl mx-auto py-4 space-y-5">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-teal-50 text-teal-700 flex items-center justify-center">
          <UserCog className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Profile &amp; Privacy Settings</h1>
          <p className="text-sm text-slate-600">{user?.email}</p>
        </div>
      </div>

      <form onSubmit={handleSave} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        {error && <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-800">{error}</div>}
        {saved && (
          <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-sm text-emerald-800 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4" />
            Settings saved successfully.
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Full Name</label>
          <input
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
            className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
          />
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Preferred Language</label>
            <select
              value={preferredLanguage}
              onChange={(e) => setPreferredLanguage(e.target.value as LanguageType)}
              className="w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm bg-white"
            >
              <option value="bn">বাংলা (Standard Bangla)</option>
              <option value="ctg">চাটগাঁইয়া (Chittagonian)</option>
              <option value="en">English</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">District</label>
            <input
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Emergency Contact Phone (auto-masked)
          </label>
          <input
            value={emergencyContact}
            onChange={(e) => setEmergencyContact(e.target.value)}
            placeholder={user?.profile?.emergency_contact_masked || 'e.g. 017XXXXXXXX'}
            className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
          />
          {user?.profile?.emergency_contact_masked && (
            <p className="mt-1 text-xs text-slate-500">
              Saved (masked): <span className="font-mono">{user.profile.emergency_contact_masked}</span>
            </p>
          )}
        </div>

        <label className="flex items-start gap-2.5 text-sm text-slate-700 pt-1">
          <input
            type="checkbox"
            checked={dataConsent}
            onChange={(e) => setDataConsent(e.target.checked)}
            className="mt-1 rounded border-slate-300 text-teal-700"
          />
          <span>I consent to storing masked triage summaries for consultation follow-up and safety auditing.</span>
        </label>

        <button
          type="submit"
          disabled={saving}
          className="rounded-xl bg-teal-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60"
        >
          {saving ? 'Saving…' : 'Save Changes'}
        </button>
      </form>
    </div>
  )
}
