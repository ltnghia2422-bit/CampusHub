import { AccountLayout } from '../ui/Campus';
import { useState, type FormEvent } from 'react';
import { Link, Navigate } from 'react-router-dom';

import { ApiError, apiFetch } from '../api/client';
import { useAuth } from './useAuth';

const input = 'w-full rounded-lg border border-slate-300 px-3 py-2';
const EMAIL = /^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$/;

type Values = { fullName: string; email: string; password: string; confirm: string };
type Errors = Partial<Record<keyof Values, string>>;

function validate(v: Values): Errors {
  const errors: Errors = {};
  if (!v.fullName.trim()) errors.fullName = 'Enter your full name.';
  if (!EMAIL.test(v.email.trim())) errors.email = 'Enter a valid email address.';
  if (v.password.length < 8 || v.password.length > 64) {
    errors.password = 'Password must have 8 to 64 characters.';
  } else if (!/\p{L}/u.test(v.password) || !/[0-9]/.test(v.password)) {
    errors.password = 'Password must contain at least one letter and one digit.';
  }
  if (v.confirm !== v.password) errors.confirm = 'Passwords do not match.';
  return errors;
}

// The API sends 422 details as [{ field: "body.fullName", message: "Value error, ..." }].
function serverErrors(err: ApiError): Errors {
  const raw: unknown = err.fields;
  const errors: Errors = {};
  if (!Array.isArray(raw)) return errors;
  for (const item of raw) {
    if (item && typeof item === 'object' && 'field' in item && 'message' in item) {
      const key = String(item.field).split('.').pop();
      const message = String(item.message).replace(/^Value error, /, '');
      if (key === 'fullName' || key === 'email' || key === 'password') errors[key] = message;
    }
  }
  return errors;
}

type FieldProps = {
  id: keyof Values;
  label: string;
  type?: string;
  autoComplete: string;
  value: string;
  error?: string;
  onChange: (value: string) => void;
};

function Field({ id, label, type = 'text', autoComplete, value, error, onChange }: FieldProps) {
  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-sm font-medium">
        {label}
      </label>
      <input
        id={id}
        type={type}
        autoComplete={autoComplete}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? id + '-error' : undefined}
        className={input}
      />
      {error && (
        <p id={id + '-error'} className="mt-1 text-sm text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}

export function RegisterPage() {
  const { user, loading } = useAuth();
  const [values, setValues] = useState<Values>({
    fullName: '',
    email: '',
    password: '',
    confirm: '',
  });
  const [errors, setErrors] = useState<Errors>({});
  const [formError, setFormError] = useState('');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);

  if (loading) return <p className="p-6">Loading…</p>;
  if (user) return <Navigate to="/" replace />;

  if (done) {
    return (
      <AccountLayout>
        <h1 className="text-2xl font-semibold">Account created</h1>
        <p role="status" className="mt-4">
          Your account is ready. You can now sign in.
        </p>
        <Link to="/login" className="mt-4 inline-block underline">
          Go to sign in
        </Link>
      </AccountLayout>
    );
  }

  const set = (key: keyof Values) => (value: string) =>
    setValues((current) => ({ ...current, [key]: value }));

  async function submit(e: FormEvent) {
    e.preventDefault();
    const found = validate(values);
    setErrors(found);
    setFormError('');
    if (Object.keys(found).length > 0) return;
    setBusy(true);
    try {
      await apiFetch('/api/auth/register', {
        method: 'POST',
        json: {
          email: values.email.trim(),
          fullName: values.fullName.trim(),
          password: values.password,
        },
      });
      setDone(true);
    } catch (err) {
      if (err instanceof ApiError && err.code === 'email_taken') {
        setErrors({ email: 'This email is already registered.' });
      } else if (err instanceof ApiError && err.status === 422) {
        const fromServer = serverErrors(err);
        setErrors(fromServer);
        if (Object.keys(fromServer).length === 0)
          setFormError('Please check the details you entered.');
      } else if (err instanceof ApiError && err.status === 0) {
        setFormError('Cannot reach the server. Check your connection and try again.');
      } else {
        setFormError('Could not create the account. Please try again.');
      }
      setBusy(false);
    }
  }

  return (
    <AccountLayout>
      <h1 className="text-2xl font-semibold">Create account</h1>
      <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
        <Field
          id="fullName"
          label="Full name"
          autoComplete="name"
          value={values.fullName}
          error={errors.fullName}
          onChange={set('fullName')}
        />
        <Field
          id="email"
          label="Email"
          type="email"
          autoComplete="email"
          value={values.email}
          error={errors.email}
          onChange={set('email')}
        />
        <div className="password-fields">
          <Field
            id="password"
            label="Password"
            type="password"
            autoComplete="new-password"
            value={values.password}
            error={errors.password}
            onChange={set('password')}
          />
          <Field
            id="confirm"
            label="Confirm password"
            type="password"
            autoComplete="new-password"
            value={values.confirm}
            error={errors.confirm}
            onChange={set('confirm')}
          />
        </div>
        <p className="text-sm text-slate-600">
          Password: 8 to 64 characters, with a letter and a digit.
        </p>
        {formError && (
          <p role="alert" className="text-sm text-red-700">
            {formError}
          </p>
        )}
        <button
          type="submit"
          disabled={busy}
          className="w-full rounded-lg bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
        >
          {busy ? 'Creating account…' : 'Create account'}
        </button>
      </form>
      <p className="mt-4 text-sm">
        Already have an account?{' '}
        <Link to="/login" className="underline">
          Sign in
        </Link>
      </p>
    </AccountLayout>
  );
}
