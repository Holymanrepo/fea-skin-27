import { useEffect, useId, useRef, type ButtonHTMLAttributes, type ReactNode } from "react";

type Variant = "primary" | "secondary" | "ghost" | "danger";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: "md" | "sm" | "icon";
}

const variants: Record<Variant, string> = {
  primary:
    "border border-btn-border bg-btn text-btn-text font-semibold shadow-sm hover:border-primary/85 hover:bg-btn-hover active:bg-btn-active disabled:border-line disabled:bg-bg-dark/60 disabled:text-text-faint",
  secondary:
    "border border-line-strong/40 bg-bg-dark/65 text-text hover:border-line-strong hover:bg-surface-raised active:bg-bg-dark disabled:border-line disabled:text-text-faint",
  ghost: "text-text-soft hover:bg-bg-dark/55 hover:text-text disabled:text-text-faint disabled:hover:bg-transparent",
  danger:
    "border border-negative/45 bg-bg-dark/75 text-negative hover:border-negative hover:bg-negative/20 hover:text-white active:bg-negative/30 disabled:border-line disabled:text-text-faint",
};

export function Button({ variant = "secondary", size = "md", className = "", type = "button", ...rest }: ButtonProps) {
  const sizing = { md: "h-11 px-5 text-[14.5px]", sm: "h-9 px-3.5 text-[13px]", icon: "h-9 w-9" }[size];
  return (
    <button
      type={type}
      className={`inline-flex shrink-0 items-center justify-center gap-2 whitespace-nowrap rounded-button font-medium transition-[background-color,border-color,color,filter] duration-150 ${sizing} ${variants[variant]} ${className}`}
      {...rest}
    />
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-card bg-surface p-5 ${className}`}>{children}</section>;
}

type Tone = "info" | "warning" | "error" | "success";

const toneIcon: Record<Tone, ReactNode> = {
  info: <InfoIcon />,
  warning: <WarningIcon />,
  error: <WarningIcon />,
  success: <CheckIcon />,
};

const toneText: Record<Tone, string> = {
  info: "text-text-soft",
  warning: "text-warning",
  error: "text-negative",
  success: "text-positive",
};

export function Notice({
  tone = "info",
  title,
  children,
  actions,
  className = "",
}: {
  tone?: Tone;
  title?: string;
  children?: ReactNode;
  actions?: ReactNode;
  className?: string;
}) {
  return (
    <div
      role={tone === "error" || tone === "warning" ? "alert" : "status"}
      className={`flex gap-3 rounded-button bg-surface-raised p-3 ${className}`}
    >
      <span className={`mt-0.5 shrink-0 ${toneText[tone]}`} aria-hidden>
        {toneIcon[tone]}
      </span>
      <div className="min-w-0 flex-1">
        {title && <p className="font-semibold text-text">{title}</p>}
        {children && <div className="text-[13px] text-text-soft">{children}</div>}
        {actions && <div className="mt-2.5 flex flex-wrap gap-2">{actions}</div>}
      </div>
    </div>
  );
}

export function Dialog({
  title,
  children,
  actions,
  onClose,
}: {
  title: string;
  children: ReactNode;
  actions: ReactNode;
  onClose: () => void;
}) {
  const panel = useRef<HTMLDivElement>(null);
  const titleId = useId();

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        onClose();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div
      className="fixed inset-0 z-40 flex items-center justify-center bg-bg-dark/85 p-6 backdrop-blur-[2px] [animation:fade_150ms_ease-out]"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div
        ref={panel}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        className="relative flex max-h-full w-full max-w-[500px] flex-col overflow-hidden rounded-card border border-line-strong/40 bg-surface-raised shadow-[0_24px_60px_rgba(0,0,0,0.55)] [animation:rise_180ms_ease-out]"
      >
        <span aria-hidden className="absolute inset-x-0 top-0 h-0.5 bg-primary/70" />
        <header className="border-b border-line px-6 pb-4 pt-5">
          <h2 id={titleId} className="text-[19px] font-semibold leading-snug text-text">
            {title}
          </h2>
        </header>
        <div className="scroll-area min-h-0 space-y-3 px-6 py-4 text-[13.5px] leading-relaxed text-text-soft">
          {children}
        </div>
        <footer className="flex justify-end gap-2 border-t border-line px-6 py-4">{actions}</footer>
      </div>
    </div>
  );
}

export function Row({
  title,
  status,
  detail,
  value,
  actions,
}: {
  title: string;
  status?: ReactNode;
  detail?: string;
  value?: string;
  actions: ReactNode;
}) {
  return (
    <div className="mt-3 flex flex-wrap items-center gap-3 border-t border-line pt-3 first-of-type:border-t-0 first-of-type:pt-0 sm:flex-nowrap sm:gap-4">
      <div className="min-w-0 flex-1">
        <p className="flex flex-wrap items-center gap-x-2 gap-y-1 font-medium text-text">
          {title}
          {status}
          {detail && <span className="text-[13px] font-normal text-text-faint">{detail}</span>}
        </p>
        {value && (
          <p className="selectable mt-0.5 truncate font-mono text-[12px] text-text-soft" title={value}>
            {value}
          </p>
        )}
      </div>
      <div className="flex shrink-0 items-center gap-2">{actions}</div>
    </div>
  );
}

export function Action({ title, body, button }: { title: ReactNode; body: string; button: ReactNode }) {
  return (
    <div className="mt-3 flex flex-wrap items-center gap-3 border-t border-line pt-3 sm:flex-nowrap sm:gap-4">
      <div className="min-w-0 flex-1">
        <p className="font-medium text-text">{title}</p>
        <p className="mt-0.5 text-[13px] text-text-soft">{body}</p>
      </div>
      {button}
    </div>
  );
}

export function OpenButton({ label, onClick }: { label: string; onClick: () => void }) {
  return (
    <Button size="icon" variant="ghost" aria-label={label} title={label} onClick={onClick}>
      <FolderIcon />
    </Button>
  );
}

export function Badge({ children, className, dot }: { children: string; className: string; dot?: boolean }) {
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[12px] font-medium ${className}`}>
      {dot && <span className="size-1.5 rounded-full bg-current" aria-hidden />}
      {children}
    </span>
  );
}

export function Spinner({ className = "" }: { className?: string }) {
  return (
    <svg className={`animate-spin ${className}`} width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden>
      <circle cx="12" cy="12" r="9" stroke="currentColor" strokeOpacity="0.25" strokeWidth="3" />
      <path d="M21 12a9 9 0 0 0-9-9" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}

const icon = {
  width: 18,
  height: 18,
  viewBox: "0 0 18 18",
  fill: "currentColor",
  fillRule: "evenodd",
  clipRule: "evenodd",
  className: "shrink-0",
} as const;

export function CheckIcon() {
  return (
    <svg {...icon} aria-hidden>
      <path d="M9 1a8 8 0 1 0 0 16A8 8 0 0 0 9 1ZM5.17 9.83l2.81 2.82 4.88-5.55a.75.75 0 0 0-1.12-1l-3.82 4.35-1.69-1.68a.75.75 0 0 0-1.06 1.06Z" />
    </svg>
  );
}

export function WarningIcon() {
  return (
    <svg {...icon} aria-hidden>
      <path d="M8.2 3.4Q9 2 9.8 3.4l6.4 11.2Q17 16 15.4 16H2.6Q1 16 1.8 14.6L8.2 3.4ZM9 7a1 1 0 0 1 1 1v2a1 1 0 0 1-2 0V8a1 1 0 0 1 1-1ZM9 12.5a1 1 0 1 0 0 2 1 1 0 0 0 0-2Z" />
    </svg>
  );
}

export function InfoIcon() {
  return (
    <svg {...icon} aria-hidden>
      <path d="M9 1a8 8 0 1 0 0 16A8 8 0 0 0 9 1ZM9 4a1 1 0 1 0 0 2 1 1 0 0 0 0-2ZM9 8a1 1 0 0 1 1 1v3a1 1 0 0 1-2 0V9a1 1 0 0 1 1-1Z" />
    </svg>
  );
}

export function FolderIcon() {
  return (
    <svg {...icon} aria-hidden>
      <path d="M3.5 3A1.5 1.5 0 0 0 2 4.5v9A1.5 1.5 0 0 0 3.5 15h11a1.5 1.5 0 0 0 1.5-1.5v-7A1.5 1.5 0 0 0 14.5 5H9.4L8.1 3.5A1.5 1.5 0 0 0 7 3H3.5Z" />
    </svg>
  );
}
