import { useEffect } from 'react';
import { AlertCircle, CheckCircle2, X } from 'lucide-react';
import { useStudio } from '../store/useStudio';

export default function Toast() {
  const error = useStudio((s) => s.errorMessage);
  const success = useStudio((s) => s.successMessage);
  const setError = useStudio((s) => s.setError);
  const setSuccess = useStudio((s) => s.setSuccess);

  useEffect(() => {
    if (!error && !success) return;
    const handle = setTimeout(() => {
      if (error) setError(null);
      if (success) setSuccess(null);
    }, 4500);
    return () => clearTimeout(handle);
  }, [error, success, setError, setSuccess]);

  if (!error && !success) return null;

  const isError = Boolean(error);
  const message = error ?? success ?? '';

  return (
    <div className="fixed top-5 right-5 z-50">
      <div
        role="status"
        className={`flex items-start gap-3 max-w-sm rounded-xl border px-4 py-3 shadow-card ${
          isError
            ? 'border-rose-500/40 bg-rose-500/10 text-rose-100'
            : 'border-emerald-500/40 bg-emerald-500/10 text-emerald-100'
        }`}
      >
        {isError ? (
          <AlertCircle size={18} className="text-rose-300 mt-0.5" />
        ) : (
          <CheckCircle2 size={18} className="text-emerald-300 mt-0.5" />
        )}
        <div className="text-sm font-medium leading-relaxed">{message}</div>
        <button
          type="button"
          aria-label="Dismiss"
          onClick={() => {
            if (isError) setError(null);
            else setSuccess(null);
          }}
          className="text-current/70 hover:text-white"
        >
          <X size={16} />
        </button>
      </div>
    </div>
  );
}
