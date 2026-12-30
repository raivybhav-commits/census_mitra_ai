import React from "react";

interface PageHeaderProps {
  badge: string;
  badgeColor?: string;
  title: string;
  subtitle: string;
  icon: React.ReactNode;
  children?: React.ReactNode;
}

export function PageHeader({
  badge,
  badgeColor = "bg-[#2878E5]/10 text-[#2878E5]",
  title,
  subtitle,
  icon,
  children,
}: PageHeaderProps) {
  return (
    <section className="relative overflow-hidden border-b border-[#DCE8F7] bg-white">
      <div
        className="pointer-events-none absolute -top-24 -right-24 h-72 w-72 rounded-full opacity-25 blur-3xl"
        style={{ background: "radial-gradient(circle, #2878E5, #18B6A4, transparent)" }}
      />
      <div className="mx-auto max-w-7xl px-4 py-7 sm:px-6 sm:py-10 lg:px-8">
        <div className="flex flex-col gap-4 sm:gap-6 md:flex-row md:items-center md:justify-between">
          <div className="max-w-3xl min-w-0">
            <div className={`cm-badge mb-2.5 sm:mb-3 ${badgeColor}`}>
              {icon}
              <span>{badge}</span>
            </div>
            <h1 className="text-2xl font-extrabold tracking-tight text-[#142B4A] sm:text-4xl break-words">
              {title}
            </h1>
            <p className="cm-muted mt-2 sm:mt-3 text-sm sm:text-base leading-relaxed text-[#4D6684]">{subtitle}</p>
          </div>
          {children && <div className="shrink-0 w-full md:w-auto">{children}</div>}
        </div>
      </div>
    </section>
  );
}
