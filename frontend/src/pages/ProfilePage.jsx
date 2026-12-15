import React, { useState } from 'react';
import { Calendar, Lock, Mail, Save, Shield, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { authAPI, getApiErrorMessage } from '../services/api';

export default function ProfilePage() {
  const { user, updateLocalUser } = useAuth();
  const toast = useToast();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [saving, setSaving] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    const payload = { full_name: fullName.trim() };
    if (newPassword) {
      if (newPassword.length < 8) {
        toast.error('New password must be at least 8 characters.');
        return;
      }
      if (!currentPassword) {
        toast.error('Please enter your current password to change password.');
        return;
      }
      payload.current_password = currentPassword;
      payload.new_password = newPassword;
    }

    setSaving(true);
    try {
      const { data } = await authAPI.updateProfile(payload);
      updateLocalUser(data);
      setCurrentPassword('');
      setNewPassword('');
      toast.success('Profile updated successfully.');
    } catch (err) {
      toast.error(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="glass-card p-6 sm:p-8 flex flex-col sm:flex-row items-start sm:items-center gap-6">
        <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-600 to-cyan-400 flex items-center justify-center text-3xl font-extrabold text-white shadow-glow-blue shrink-0">
          {(user?.full_name || 'U').charAt(0).toUpperCase()}
        </div>
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2.5">
            <h2 className="text-xl font-bold text-white">{user?.full_name}</h2>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider bg-cyan-500/15 border border-cyan-500/30 text-cyan-300">
              {user?.role}
            </span>
          </div>
          <p className="text-sm text-slate-400 flex items-center gap-2">
            <Mail className="w-4 h-4 text-slate-500" /> {user?.email}
          </p>
          <p className="text-xs text-slate-500 flex items-center gap-2">
            <Calendar className="w-3.5 h-3.5" /> Member since{' '}
            {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'Recently'}
          </p>
        </div>
      </div>

      <form onSubmit={handleSave} className="glass-card p-6 sm:p-8 space-y-6">
        <div>
          <h3 className="text-base font-bold text-white flex items-center gap-2">
            <Shield className="w-5 h-5 text-cyan-400" /> Account &amp; Security Settings
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Update your display name or rotate your bcrypt-secured account password.
          </p>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
              Full Name
            </label>
            <div className="relative">
              <User className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="cyber-input pl-10"
                required
              />
            </div>
          </div>

          <div className="border-t border-slate-800 pt-5 space-y-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
              Change Password (Optional)
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-slate-400 mb-1.5">Current Password</label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="password"
                    value={currentPassword}
                    onChange={(e) => setCurrentPassword(e.target.value)}
                    placeholder="Current password"
                    className="cyber-input pl-10"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1.5">New Password</label>
                <div className="relative">
                  <Lock className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
                  <input
                    type="password"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    placeholder="Min 8 characters"
                    className="cyber-input pl-10"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={saving} className="btn-primary">
            <Save className="w-4 h-4" /> {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  );
}
