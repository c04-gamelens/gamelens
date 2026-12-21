import {
  useId,
  type ButtonHTMLAttributes,
  type InputHTMLAttributes,
} from 'react';

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'ghost';
};

export function Button({ variant = 'primary', ...props }: ButtonProps) {
  return <button type="button" className={`btn btn--${variant}`} {...props} />;
}

type FieldProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  hideLabel?: boolean;
};

export function TextField({ label, hideLabel, ...props }: FieldProps) {
  const id = useId();
  return (
    <div className="field">
      <label htmlFor={id} className={hideLabel ? 'sr-only' : undefined}>
        {label}
      </label>
      <input id={id} {...props} />
    </div>
  );
}
